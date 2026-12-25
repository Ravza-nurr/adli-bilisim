import React, { useEffect, useState } from 'react';
import { AlertTriangle, FileDown, FileText, Loader2 } from 'lucide-react';
import { ModeBadge, PredictionBadge } from '../components/ForensicBadges';
import { MiaForensicsLogo } from '../components/MiaForensicsLogo';
import { AnalysisRecord, getAllAnalyses, getRecordMode } from '../services/historyDb';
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

export const ReportingPage: React.FC = () => {
  const [records, setRecords] = useState<AnalysisRecord[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [pdfGenerating, setPdfGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastDownloadName, setLastDownloadName] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const list = await getAllAnalyses();
        if (active) {
          setRecords(list);
          if (list.length > 0 && list[0].id !== undefined) {
            setSelectedId(list[0].id);
          }
        }
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : 'Kayıtlar yüklenemedi.');
        }
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  const selectedRecord = records.find((r) => r.id === selectedId) ?? null;
  const selectedMode = selectedRecord ? getRecordMode(selectedRecord) : 'exp3_v4';

  const handleDownloadPdf = async () => {
    setError(null);
    setLastDownloadName(null);
    if (!selectedRecord) {
      setError('Rapor oluşturmak için geçerli bir analiz kaydı seçin.');
      return;
    }
    setPdfGenerating(true);
    try {
      const latest = await getAllAnalyses();
      const fresh = latest.find((r) => r.id === selectedRecord.id);
      if (!fresh) {
        setRecords(latest);
        setSelectedId(latest[0]?.id ?? null);
        throw new Error('Seçili analiz kaydı artık mevcut değil (silinmiş olabilir).');
      }
      const res = await generateForensicPdfReport(fresh);
      setLastDownloadName(res.filename);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'PDF raporu oluşturulamadı.');
    } finally {
      setPdfGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 border-b border-[#1F2C30] pb-5 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#F1F5F3]">Raporlama</h1>
          <p className="mt-1 text-sm text-[#94A3B8]">
            Kayıtlı EXP3-v4 ve EXP5 analizlerinizden A4 Adli Bilişim Steganaliz PDF raporu oluşturun.
          </p>
        </div>
        <button
          type="button"
          disabled={!selectedRecord || pdfGenerating}
          onClick={handleDownloadPdf}
          className="inline-flex items-center gap-2 self-start rounded-xl bg-[#A3E635] px-4 py-2.5 text-sm font-bold text-[#0B0F10] shadow-glowLime transition-colors hover:bg-[#BEF264] disabled:cursor-not-allowed disabled:opacity-45"
        >
          {pdfGenerating ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              PDF Oluşturuluyor...
            </>
          ) : (
            <>
              <FileDown className="h-4 w-4" />
              PDF İndir
            </>
          )}
        </button>
      </div>

      {/* Record Selector */}
      <div className="forensic-card rounded-2xl p-4">
        <label htmlFor="report-record-select" className="block text-xs font-medium text-[#94A3B8]">
          Raporlanacak Analiz Kaydı
        </label>
        {loading ? (
          <div className="mt-2 text-xs text-[#94A3B8]">Kayıtlar yükleniyor...</div>
        ) : records.length === 0 ? (
          <div className="mt-2 flex items-center gap-2 text-xs text-[#94A3B8]">
            <FileText className="h-4 w-4 text-cyan-400" />
            <span>
              Henüz kayıtlı analiz bulunmuyor. Önce Görsel Analizi sayfasından bir inceleme yapın.
            </span>
          </div>
        ) : (
          <select
            id="report-record-select"
            value={selectedId ?? ''}
            onChange={(e) => {
              setSelectedId(Number(e.target.value));
              setError(null);
              setLastDownloadName(null);
            }}
            className="mt-2 w-full rounded-xl border border-[#1F2C30] bg-[#0E1315] px-3 py-2.5 text-sm text-[#F1F5F3] focus:border-cyan-400/50 focus:outline-none"
          >
            {records.map((r) => (
              <option key={r.id} value={r.id}>
                [{getRecordMode(r) === 'exp5' ? 'EXP5' : 'EXP3-v4'}] {r.filename} — {r.prediction} (%{(r.confidence * 100).toFixed(2)}) · {formatDate(r.createdAt)}
              </option>
            ))}
          </select>
        )}
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-xs text-red-200">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {lastDownloadName && (
        <div className="rounded-xl border border-emerald-500/35 bg-emerald-500/10 px-4 py-3 text-xs text-emerald-200">
          PDF raporu oluşturuldu ve indirildi: <span className="font-mono">{lastDownloadName}</span>
        </div>
      )}

      {/* Report Preview Sheet */}
      <div className="forensic-card mx-auto max-w-3xl rounded-2xl p-6 sm:p-8">
        <div className="flex items-start justify-between border-b border-[#1F2C30] pb-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-lime-400/30 bg-[#0E1315]">
              <MiaForensicsLogo className="h-6 w-6" />
            </div>
            <div>
              <div className="text-base font-bold text-[#F1F5F3]">
                Görsel Steganaliz Raporu
              </div>
              <div className="mt-0.5 flex items-center gap-2 text-xs text-[#94A3B8]">
                <span>MiaForensics · A4 Adli Bilişim Şablonu</span>
                {selectedRecord && <ModeBadge mode={selectedMode} />}
              </div>
            </div>
          </div>
          <div className="text-right font-mono text-[11px] text-[#94A3B8]">
            <div>Rapor No: Otomatik (MF-...)</div>
            <div>Tarih: {selectedRecord ? formatDate(selectedRecord.createdAt) : '—'}</div>
          </div>
        </div>

        <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="forensic-well rounded-xl p-4">
            <div className="text-xs font-semibold text-[#94A3B8]">1. Analiz Bilgileri</div>
            <dl className="mt-3 space-y-1.5 text-xs">
              <div className="flex justify-between gap-2">
                <dt className="shrink-0 text-[#64748B]">Dosya Adı:</dt>
                <dd className="truncate font-mono text-[#F1F5F3]" title={selectedRecord?.filename || ''}>
                  {selectedRecord?.filename || '—'}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-[#64748B]">Çözünürlük:</dt>
                <dd className="font-mono text-[#F1F5F3]">
                  {selectedRecord ? `${selectedRecord.imageWidth} × ${selectedRecord.imageHeight}` : '— × —'}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-[#64748B]">Patch Sayısı (64×64):</dt>
                <dd className="font-mono text-[#F1F5F3]">
                  {selectedRecord ? selectedRecord.nPatches : '—'}
                </dd>
              </div>
            </dl>
          </div>

          <div className="forensic-well rounded-xl p-4">
            <div className="text-xs font-semibold text-[#94A3B8]">2. Model Değerlendirme Özeti</div>
            <dl className="mt-3 space-y-1.5 text-xs">
              <div className="flex items-center justify-between">
                <dt className="text-[#64748B]">Tahmin:</dt>
                <dd>
                  {selectedRecord ? (
                    <PredictionBadge label={selectedRecord.prediction} />
                  ) : (
                    <span className="font-mono text-[#94A3B8]">RAW / STEGO</span>
                  )}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-[#64748B]">Skor:</dt>
                <dd className="font-mono text-[#F1F5F3]">
                  {selectedRecord ? `%${(selectedRecord.confidence * 100).toFixed(2)}` : '—'}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-[#64748B]">Model:</dt>
                <dd className="font-mono text-cyan-300">
                  {selectedMode === 'exp5' ? 'EXP5 (Epoch 19)' : 'EXP3-v4 (Epoch 19)'}
                </dd>
              </div>
            </dl>
          </div>
        </div>

        <div className="forensic-well mt-4 rounded-xl p-4 text-xs text-[#94A3B8]">
          <div className="font-semibold text-[#F1F5F3]">3. Sınırlılıklar ve Değerlendirme Notu</div>
          <p className="mt-1.5 leading-relaxed">
            {selectedMode === 'exp5'
              ? 'PDF belgesi; seçili görselin EXP5 4 sınıflı (RAW / LSB / BPCS / PVD) softmax skorlarını, val_eval doğrulama metriklerini (Accuracy %99.04 · Balanced Accuracy %99.02 · Macro F1 %98.74 · ROC-AUC %99.90) ve modelin gizli mesaj içeriğini çözmediğine dair adli sınırlılıkları içerir.'
              : 'PDF belgesi; seçili görselin analiz özetini, EXP3-v4 modelinin ayrı nihai test performansını (Accuracy %99.41 · ROC-AUC %99.947 · Balanced Accuracy %99.36 · Macro F1 %97.99) ve gizli mesajın içeriğinin veya gömme yönteminin belirlenmediğine dair adli sınırlılıkları içerir.'}
          </p>
        </div>
      </div>
    </div>
  );
};
