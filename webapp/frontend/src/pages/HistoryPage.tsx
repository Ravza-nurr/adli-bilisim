import React, { useEffect, useMemo, useState } from 'react';
import { Eye, FileDown, History, Loader2, Search, Trash2, X } from 'lucide-react';
import { ModeBadge, PredictionBadge } from '../components/ForensicBadges';
import {
  AnalysisMode,
  AnalysisRecord,
  PredictionLabel,
  deleteAnalysisRecord,
  getAllAnalyses,
  getRecordMode,
} from '../services/historyDb';
import { generateForensicPdfReport } from '../services/pdfReport';

function formatDate(iso: string): string {
  try {
    return new Date(iso).toLocaleString('tr-TR', {
      dateStyle: 'short',
      timeStyle: 'short',
    });
  } catch {
    return iso;
  }
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export const HistoryPage: React.FC = () => {
  const [records, setRecords] = useState<AnalysisRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [modeFilter, setModeFilter] = useState<'ALL' | AnalysisMode>('ALL');
  const [filter, setFilter] = useState<'ALL' | PredictionLabel>('ALL');
  const [selectedRecord, setSelectedRecord] = useState<AnalysisRecord | null>(null);
  const [pdfGeneratingId, setPdfGeneratingId] = useState<number | null>(null);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const rows = await getAllAnalyses();
        if (active) setRecords(rows);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : 'Geçmiş yüklenemedi.');
        }
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return records.filter((r) => {
      if (modeFilter !== 'ALL' && getRecordMode(r) !== modeFilter) return false;
      if (filter !== 'ALL' && r.prediction !== filter) return false;
      if (q && !r.filename.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [records, query, modeFilter, filter]);

  const handleDelete = async (id: number | undefined) => {
    if (id === undefined) return;
    try {
      await deleteAnalysisRecord(id);
      setRecords((prev) => prev.filter((r) => r.id !== id));
      if (selectedRecord?.id === id) {
        setSelectedRecord(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Kayıt silinemedi.');
    }
  };

  const handleExportPdf = async (rec: AnalysisRecord) => {
    setError(null);
    setPdfGeneratingId(rec.id ?? -1);
    try {
      await generateForensicPdfReport(rec);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'PDF raporu oluşturulamadı.');
    } finally {
      setPdfGeneratingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="border-b border-[#1F2C30] pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-[#F1F5F3]">Analiz Geçmişi</h1>
        <p className="mt-1 text-sm text-[#94A3B8]">
          IndexedDB üzerinde saklanan yerel inceleme kayıtları ({records.length} kayıt).
        </p>
      </div>

      {/* Search & Filter Bar */}
      <div className="forensic-card flex flex-col gap-3 rounded-2xl p-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#64748B]" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Dosya adına göre ara..."
              className="w-full rounded-xl border border-[#1F2C30] bg-[#0E1315] py-2 pl-9 pr-3 text-sm text-[#F1F5F3] placeholder-[#64748B] focus:border-cyan-400/50 focus:outline-none"
            />
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            {(['ALL', 'exp3_v4', 'exp5'] as const).map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setModeFilter(m)}
                className={`rounded-lg border px-3 py-2 text-xs font-medium transition-colors ${
                  modeFilter === m
                    ? 'border-cyan-400/50 bg-cyan-400/10 text-cyan-300'
                    : 'border-[#1F2C30] bg-[#0E1315] text-[#94A3B8] hover:text-[#F1F5F3]'
                }`}
              >
                {m === 'ALL' ? 'Tüm Modlar' : m === 'exp3_v4' ? 'EXP3-v4' : 'EXP5'}
              </button>
            ))}
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {(['ALL', 'RAW', 'STEGO', 'LSB', 'BPCS', 'PVD'] as const).map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setFilter(item)}
              className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors ${
                filter === item
                  ? 'border-lime-400/50 bg-lime-400/10 text-lime-300'
                  : 'border-[#1F2C30] bg-[#0E1315] text-[#94A3B8] hover:text-[#F1F5F3]'
              }`}
            >
              {item === 'ALL' ? 'Tüm Sınıflar' : item}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-xs text-red-200">
          {error}
        </div>
      )}

      {/* Table or Empty State */}
      <div className="forensic-card overflow-hidden rounded-2xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-[#1F2C30] bg-[#0E1315] text-[11px] uppercase tracking-wider text-[#64748B]">
              <tr>
                <th className="px-4 py-3 font-semibold">Tarih / Saat</th>
                <th className="px-4 py-3 font-semibold">Dosya Adı</th>
                <th className="px-4 py-3 font-semibold">Mod</th>
                <th className="px-4 py-3 font-semibold">Çözünürlük</th>
                <th className="px-4 py-3 font-semibold">Patch</th>
                <th className="px-4 py-3 font-semibold">Karar</th>
                <th className="px-4 py-3 font-semibold">Skor</th>
                <th className="px-4 py-3 text-right font-semibold">İşlemler</th>
              </tr>
            </thead>
            {!loading && filtered.length > 0 && (
              <tbody className="divide-y divide-[#1C272B]">
                {filtered.map((rec) => (
                  <tr key={rec.id} className="text-[#F1F5F3] transition-colors hover:bg-[#192326]/60">
                    <td className="whitespace-nowrap px-4 py-3 text-[#94A3B8]">
                      {formatDate(rec.createdAt)}
                    </td>
                    <td className="max-w-[220px] truncate px-4 py-3 font-mono text-[11px]" title={rec.filename}>
                      {rec.filename}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3">
                      <ModeBadge mode={getRecordMode(rec)} />
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 font-mono text-[#94A3B8]">
                      {rec.imageWidth}×{rec.imageHeight}
                    </td>
                    <td className="px-4 py-3 font-mono text-[#94A3B8]">{rec.nPatches}</td>
                    <td className="px-4 py-3">
                      <PredictionBadge label={rec.prediction} />
                    </td>
                    <td className="px-4 py-3 font-mono tabular-nums">
                      %{(rec.confidence * 100).toFixed(2)}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => handleExportPdf(rec)}
                          disabled={pdfGeneratingId !== null}
                          className="rounded-lg border border-[#1F2C30] bg-[#0E1315] p-1.5 text-[#A3E635] hover:border-lime-400/50 disabled:cursor-not-allowed disabled:opacity-40"
                          title="PDF Raporu İndir"
                          aria-label={`${rec.filename} PDF indir`}
                        >
                          {pdfGeneratingId === rec.id ? (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <FileDown className="h-3.5 w-3.5" />
                          )}
                        </button>
                        <button
                          type="button"
                          onClick={() => setSelectedRecord(rec)}
                          className="rounded-lg border border-[#1F2C30] bg-[#0E1315] p-1.5 text-cyan-300 hover:border-cyan-400/50"
                          title="Detayları görüntüle"
                          aria-label={`${rec.filename} detayları`}
                        >
                          <Eye className="h-3.5 w-3.5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDelete(rec.id)}
                          className="rounded-lg border border-[#1F2C30] bg-[#0E1315] p-1.5 text-[#94A3B8] hover:border-red-500/50 hover:text-red-300"
                          title="Kaydı sil"
                          aria-label={`${rec.filename} kaydını sil`}
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            )}
          </table>
        </div>

        {!loading && filtered.length === 0 && (
          <div className="flex flex-col items-center justify-center px-6 py-16 text-center">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-[#1F2C30] bg-[#0E1315] text-[#64748B]">
              <History className="h-5 w-5" />
            </div>
            <h2 className="mt-4 text-sm font-semibold text-[#F1F5F3]">
              {records.length === 0 ? 'Kayıtlı Analiz Bulunmuyor' : 'Filtreyle Eşleşen Kayıt Yok'}
            </h2>
            <p className="mt-1 max-w-md text-xs text-[#94A3B8]">
              {records.length === 0
                ? 'Görsel Analizi sayfasından gerçekleştirdiğiniz her başarılı inceleme otomatik olarak tarayıcıdaki IndexedDB geçmişine kaydedilecektir.'
                : 'Arama metnini veya mod/sınıf filtresini değiştirerek tekrar deneyebilirsiniz.'}
            </p>
          </div>
        )}
      </div>

      {/* Record Detail Panel */}
      {selectedRecord && (
        <div className="forensic-card rounded-2xl border-cyan-500/35 p-5">
          <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3.5">
            <div>
              <h3 className="text-sm font-bold text-[#F1F5F3]">
                Analiz Detayı: <span className="font-mono text-cyan-300">{selectedRecord.filename}</span>
              </h3>
              <p className="mt-0.5 text-[11px] text-[#94A3B8]">{formatDate(selectedRecord.createdAt)}</p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => handleExportPdf(selectedRecord)}
                disabled={pdfGeneratingId !== null}
                title="PDF İndir"
                className="inline-flex items-center gap-1.5 rounded-xl border border-lime-400/40 bg-[#0E1315] px-3 py-1.5 text-xs font-semibold text-lime-300 hover:bg-lime-400/10 disabled:cursor-not-allowed disabled:opacity-40"
              >
                {pdfGeneratingId === selectedRecord.id ? (
                  <>
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    Oluşturuluyor...
                  </>
                ) : (
                  <>
                    <FileDown className="h-3.5 w-3.5" />
                    PDF İndir
                  </>
                )}
              </button>
              <button
                type="button"
                onClick={() => setSelectedRecord(null)}
                className="rounded-lg p-1.5 text-[#94A3B8] hover:bg-[#192326] hover:text-[#F1F5F3]"
                aria-label="Detayı kapat"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
            <div className="forensic-well rounded-xl p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Karar</div>
              <div className="mt-1.5">
                <PredictionBadge label={selectedRecord.prediction} />
              </div>
            </div>
            <div className="forensic-well rounded-xl p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Güven / Skor</div>
              <div className="mt-1.5 font-mono text-sm font-semibold text-[#F1F5F3]">
                %{(selectedRecord.confidence * 100).toFixed(2)}
              </div>
            </div>
            <div className="forensic-well rounded-xl p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">
                {getRecordMode(selectedRecord) === 'exp5' ? 'Softmax Skorları' : 'RAW / STEGO Olasılığı'}
              </div>
              <div className="mt-1.5 font-mono text-[#F1F5F3]">
                {getRecordMode(selectedRecord) === 'exp5' ? (
                  <>
                    RAW {(selectedRecord.probRaw * 100).toFixed(1)}% · LSB{' '}
                    {((selectedRecord.probLsb ?? 0) * 100).toFixed(1)}% · BPCS{' '}
                    {((selectedRecord.probBpcs ?? 0) * 100).toFixed(1)}% · PVD{' '}
                    {((selectedRecord.probPvd ?? 0) * 100).toFixed(1)}%
                  </>
                ) : (
                  <>
                    {(selectedRecord.probRaw * 100).toFixed(2)}% / {(selectedRecord.probStego * 100).toFixed(2)}%
                  </>
                )}
              </div>
            </div>
            <div className="forensic-well rounded-xl p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Bag Skoru / Patch</div>
              <div className="mt-1.5 font-mono text-[#F1F5F3]">
                {selectedRecord.bagScore.toFixed(4)} ({selectedRecord.nPatches})
              </div>
            </div>
            <div className="forensic-well rounded-xl p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Çözünürlük</div>
              <div className="mt-1.5 font-mono text-[#F1F5F3]">
                {selectedRecord.imageWidth}×{selectedRecord.imageHeight}
              </div>
            </div>
            <div className="forensic-well rounded-xl p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Dosya Boyutu</div>
              <div className="mt-1.5 font-mono text-[#F1F5F3]">
                {formatBytes(selectedRecord.fileSizeBytes)}
              </div>
            </div>
            <div className="forensic-well rounded-xl p-3 sm:col-span-2">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Model</div>
              <div className="mt-1.5 truncate font-mono text-cyan-300" title={selectedRecord.modelName}>
                {selectedRecord.modelName}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
