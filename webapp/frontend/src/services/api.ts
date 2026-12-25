export interface Exp5HealthInfo {
  model_loaded: boolean;
  model_name: string;
  checkpoint_epoch: number | null;
  checkpoint_path: string | null;
  device: string | null;
  error: string | null;
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  model_name: string;
  checkpoint_epoch: number | null;
  checkpoint_path: string | null;
  device: string | null;
  error: string | null;
  exp5?: Exp5HealthInfo;
}

export type Exp5ClassName = 'RAW' | 'LSB' | 'BPCS' | 'PVD';

export interface AnalyzeExp5Response {
  prediction: Exp5ClassName;
  confidence: number;
  probs: {
    RAW: number;
    LSB: number;
    BPCS: number;
    PVD: number;
  };
  prob_raw: number;
  prob_lsb: number;
  prob_bpcs: number;
  prob_pvd: number;
  bag_logits: number[];
  n_patches: number;
  image_width: number;
  image_height: number;
  model_name: string;
  srm_mode: string;
  pooling: string;
  lse_tau: number;
  checkpoint_epoch: number;
  image_mode_original: string;
  image_format: string;
  class_names: Exp5ClassName[];
  filename: string;
  file_size_bytes: number;
}

export interface AnalyzeResponse {
  prediction: 'RAW' | 'STEGO';
  prob_raw: number;
  prob_stego: number;
  bag_score: number;
  n_patches: number;
  image_width: number;
  image_height: number;
  model_name: string;
  decision_threshold: number;
  pooling: string;
  lse_tau: number;
  checkpoint_epoch: number;
  image_mode_original: string;
  image_format: string;
  filename: string;
  file_size_bytes: number;
}

export class ApiError extends Error {
  status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

const DEFAULT_API_BASE_URL =
  typeof window !== 'undefined' && window.location.hostname
    ? `http://${window.location.hostname}:8000`
    : 'http://127.0.0.1:8000';

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
).replace(/\/+$/, '');

export async function fetchHealth(): Promise<HealthResponse> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/health`, { method: 'GET' });
  } catch {
    throw new ApiError(
      `Backend sunucusuna (${API_BASE_URL}) erişilemiyor. Sunucunun çalıştığından emin olun.`
    );
  }

  if (!response.ok) {
    throw new ApiError(`Sağlık kontrolü başarısız (HTTP ${response.status}).`, response.status);
  }

  return (await response.json()) as HealthResponse;
}

export async function analyzeImage(
  file: File,
  signal?: AbortSignal
): Promise<AnalyzeResponse> {
  const formData = new FormData();
  formData.append('file', file);

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      body: formData,
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new ApiError('Analiz isteği iptal edildi.');
    }
    throw new ApiError(
      `Backend sunucusuna (${API_BASE_URL}) bağlanılamadı. FastAPI sunucusunun açık olduğunu ve CORS ayarlarını kontrol edin.`
    );
  }

  let payload: unknown = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    const detail =
      payload && typeof payload === 'object' && 'detail' in payload
        ? String((payload as { detail: unknown }).detail)
        : `Sunucu hatası (HTTP ${response.status}).`;
    throw new ApiError(detail, response.status);
  }

  return payload as AnalyzeResponse;
}

export async function analyzeImageExp5(
  file: File,
  signal?: AbortSignal
): Promise<AnalyzeExp5Response> {
  const formData = new FormData();
  formData.append('file', file);

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/analyze/exp5`, {
      method: 'POST',
      body: formData,
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new ApiError('Analiz isteği iptal edildi.');
    }
    throw new ApiError(
      `Backend sunucusuna (${API_BASE_URL}) bağlanılamadı. FastAPI sunucusunun açık olduğunu ve CORS ayarlarını kontrol edin.`
    );
  }

  let payload: unknown = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    const detail =
      payload && typeof payload === 'object' && 'detail' in payload
        ? String((payload as { detail: unknown }).detail)
        : `Sunucu hatası (HTTP ${response.status}).`;
    throw new ApiError(detail, response.status);
  }

  return payload as AnalyzeExp5Response;
}
