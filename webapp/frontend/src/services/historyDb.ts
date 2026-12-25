export type AnalysisMode = 'exp3_v4' | 'exp5';
export type PredictionLabel = 'RAW' | 'STEGO' | 'LSB' | 'BPCS' | 'PVD';

export interface AnalysisRecord {
  id?: number;
  analysisMode?: AnalysisMode;
  createdAt: string;
  filename: string;
  fileSizeBytes: number;
  imageWidth: number;
  imageHeight: number;
  prediction: PredictionLabel;
  probRaw: number;
  probStego: number;
  probLsb?: number;
  probBpcs?: number;
  probPvd?: number;
  confidence: number;
  bagScore: number;
  bagLogits?: number[];
  srmMode?: string;
  nPatches: number;
  modelName: string;
  decisionThreshold: number;
  pooling: string;
  lseTau: number;
  checkpointEpoch: number;
  imageModeOriginal: string;
  imageFormat: string;
}

export function getRecordMode(record: Pick<AnalysisRecord, 'analysisMode' | 'prediction'>): AnalysisMode {
  if (record.analysisMode === 'exp5' || record.analysisMode === 'exp3_v4') {
    return record.analysisMode;
  }
  if (record.prediction === 'LSB' || record.prediction === 'BPCS' || record.prediction === 'PVD') {
    return 'exp5';
  }
  return 'exp3_v4';
}

const DB_NAME = 'miaforensics_db';
const DB_VERSION = 1;
const STORE_NAME = 'analyses';

function openDatabase(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') {
      reject(new Error('Tarayıcı IndexedDB depolamasını desteklemiyor.'));
      return;
    }
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        const store = db.createObjectStore(STORE_NAME, {
          keyPath: 'id',
          autoIncrement: true,
        });
        store.createIndex('createdAt', 'createdAt', { unique: false });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error ?? new Error('IndexedDB açılamadı.'));
  });
}

export async function addAnalysisRecord(
  record: Omit<AnalysisRecord, 'id'>
): Promise<number> {
  const db = await openDatabase();
  try {
    return await new Promise<number>((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, 'readwrite');
      const store = tx.objectStore(STORE_NAME);
      const req = store.add(record);
      req.onsuccess = () => resolve(Number(req.result));
      req.onerror = () => reject(req.error ?? new Error('Analiz kaydı eklenemedi.'));
    });
  } finally {
    db.close();
  }
}

export async function getAllAnalyses(): Promise<AnalysisRecord[]> {
  const db = await openDatabase();
  try {
    return await new Promise<AnalysisRecord[]>((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, 'readonly');
      const store = tx.objectStore(STORE_NAME);
      const req = store.getAll();
      req.onsuccess = () => {
        const list = (req.result as AnalysisRecord[]) ?? [];
        list.sort(
          (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
        );
        resolve(list);
      };
      req.onerror = () => reject(req.error ?? new Error('Analiz geçmişi okunamadı.'));
    });
  } finally {
    db.close();
  }
}

export async function deleteAnalysisRecord(id: number): Promise<void> {
  const db = await openDatabase();
  try {
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, 'readwrite');
      const store = tx.objectStore(STORE_NAME);
      const req = store.delete(id);
      req.onsuccess = () => resolve();
      req.onerror = () => reject(req.error ?? new Error('Kayıt silinemedi.'));
    });
  } finally {
    db.close();
  }
}
