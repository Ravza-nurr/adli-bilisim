import React, { useRef, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  FileDown,
  Image as ImageIcon,
  Layers,
  Loader2,
  RefreshCw,
  ScanSearch,
  ShieldAlert,
  ShieldCheck,
  Trash2,
  Upload,
} from 'lucide-react';
import { PredictionBadge } from '../components/ForensicBadges';
import {
  AnalyzeExp5Response,
  AnalyzeResponse,
  analyzeImage,
  analyzeImageExp5,
} from '../services/api';
import {
  AnalysisMode,
  AnalysisRecord,
  addAnalysisRecord,
} from '../services/historyDb';
import { generateForensicPdfReport } from '../services/pdfReport';

interface SelectedImageInfo {
  file: File;
  previewUrl: string;
  width: number;
  height: number;
}

const ACCEPTED_MIME = ['image/png', 'image/jpeg'];

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export const AnalyzePage: React.FC = () => {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const lastAnalyzedSignatureRef = useRef<string | null>(null);

  const [analysisMode, setAnalysisMode] = useState<AnalysisMode>('exp3_v4');
  const [selected, setSelected] = useState<SelectedImageInfo | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [fileError, setFileError] = useState<string | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [exp5Result, setExp5Result] = useState<AnalyzeExp5Response | null>(null);
  const [lastRecord, setLastRecord] = useState<AnalysisRecord | null>(null);
  const [savedToHistory, setSavedToHistory] = useState(false);
  const [pdfGenerating, setPdfGenerating] = useState(false);
  const [pdfError, setPdfError] = useState<string | null>(null);
  const [techOpen, setTechOpen] = useState(false);

  const fileSignature = (mode: AnalysisMode, f: File) =>
    `${mode}:${f.name}:${f.size}:${f.lastModified}`;

  const handleModeChange = (mode: AnalysisMode) => {
    if (isAnalyzing || mode === analysisMode) return;
    setAnalysisMode(mode);
    setApiError(null);
    setResult(null);
    setExp5Result(null);
    setLastRecord(null);
    setPdfError(null);
    setSavedToHistory(false);
    lastAnalyzedSignatureRef.current = null;
  };

  const handleFile = (file: File | undefined) => {
    if (isAnalyzing) return;
    setFileError(null);
    setApiError(null);
    setResult(null);
    setExp5Result(null);
    setLastRecord(null);
    setPdfError(null);
    setSavedToHistory(false);
    lastAnalyzedSignatureRef.current = null;
    if (!file) return;

    const extOk = /\.(png|jpe?g)$/i.test(file.name);
    if (!ACCEPTED_MIME.includes(file.type) && !extOk) {
      setFileError('Yalnızca PNG, JPG veya JPEG formatındaki görseller desteklenir.');
      return;
    }

    const url = URL.createObjectURL(file);
    const img = new window.Image();
    img.onload = () => {
      if (selected?.previewUrl) {
        URL.revokeObjectURL(selected.previewUrl);
      }
      setSelected({
        file,
        previewUrl: url,
        width: img.naturalWidth,
        height: img.naturalHeight,
      });
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      setFileError('Seçilen dosya geçerli bir görsel olarak okunamadı.');
    };
    img.src = url;
  };

  const clearFile = () => {
    if (isAnalyzing) return;
    if (selected?.previewUrl) {
      URL.revokeObjectURL(selected.previewUrl);
    }
    setSelected(null);
    setFileError(null);
    setApiError(null);
    setResult(null);
    setExp5Result(null);
    setLastRecord(null);
    setPdfError(null);
    setSavedToHistory(false);
    lastAnalyzedSignatureRef.current = null;
    if (inputRef.current) inputRef.current.value = '';
  };

  const isTooSmall = selected ? selected.width < 64 || selected.height < 64 : false;
  const currentSig = selected ? fileSignature(analysisMode, selected.file) : null;
  const hasActiveResult = analysisMode === 'exp3_v4' ? result !== null : exp5Result !== null;
  const alreadyAnalyzedSameFile = Boolean(
    currentSig && lastAnalyzedSignatureRef.current === currentSig && hasActiveResult
  );

  const runAnalysis = async () => {
    if (!selected || isTooSmall || isAnalyzing || alreadyAnalyzedSameFile) return;

    setIsAnalyzing(true);
    setApiError(null);
    setResult(null);
    setExp5Result(null);
    setLastRecord(null);
    setPdfError(null);
    setSavedToHistory(false);

    try {
      let recordData: AnalysisRecord;

      if (analysisMode === 'exp3_v4') {
        const res = await analyzeImage(selected.file);
        const confidence = res.prediction === 'RAW' ? res.prob_raw : res.prob_stego;
        recordData = {
          analysisMode: 'exp3_v4',
          createdAt: new Date().toISOString(),
          filename: res.filename || selected.file.name,
          fileSizeBytes: res.file_size_bytes || selected.file.size,
          imageWidth: res.image_width,
          imageHeight: res.image_height,
          prediction: res.prediction,
          probRaw: res.prob_raw,
          probStego: res.prob_stego,
          confidence,
          bagScore: res.bag_score,
          nPatches: res.n_patches,
          modelName: res.model_name,
          decisionThreshold: res.decision_threshold,
          pooling: res.pooling,
          lseTau: res.lse_tau,
          checkpointEpoch: res.checkpoint_epoch,
          imageModeOriginal: res.image_mode_original,
          imageFormat: res.image_format,
        };
        setResult(res);
      } else {
        const res5 = await analyzeImageExp5(selected.file);
        const maxLogit =
          res5.bag_logits && res5.bag_logits.length > 0 ? Math.max(...res5.bag_logits) : 0;
        recordData = {
          analysisMode: 'exp5',
          createdAt: new Date().toISOString(),
          filename: res5.filename || selected.file.name,
          fileSizeBytes: res5.file_size_bytes || selected.file.size,
          imageWidth: res5.image_width,
          imageHeight: res5.image_height,
          prediction: res5.prediction,
          probRaw: res5.prob_raw,
          probStego: Number((1 - res5.prob_raw).toFixed(6)),
          probLsb: res5.prob_lsb,
          probBpcs: res5.prob_bpcs,
          probPvd: res5.prob_pvd,
          confidence: res5.confidence,
          bagScore: maxLogit,
          bagLogits: res5.bag_logits,
          srmMode: res5.srm_mode,
          nPatches: res5.n_patches,
          modelName: res5.model_name,
          decisionThreshold: 0,
          pooling: res5.pooling,
          lseTau: res5.lse_tau,
          checkpointEpoch: res5.checkpoint_epoch,
          imageModeOriginal: res5.image_mode_original,
          imageFormat: res5.image_format,
        };
        setExp5Result(res5);
      }

      setLastRecord(recordData);
      lastAnalyzedSignatureRef.current = fileSignature(analysisMode, selected.file);

      try {
        const newId = await addAnalysisRecord(recordData);
        setLastRecord({ ...recordData, id: newId });
        setSavedToHistory(true);
      } catch {
        setSavedToHistory(false);
      }
    } catch (err) {
      setResult(null);
      setExp5Result(null);
      setApiError(
        err instanceof Error
          ? err.message
          : 'Analiz sırasında beklenmeyen bir hata oluştu.'
      );
    } finally {
      setIsAnalyzing(false);
    }
  };

  const confidencePct = result
    ? ((result.prediction === 'RAW' ? result.prob_raw : result.prob_stego) * 100).toFixed(2)
    : exp5Result
      ? (exp5Result.confidence * 100).toFixed(2)
      : null;

  return (
    <div className="space-y-6">
      {/* Header & Mode Selector */}
      <div className="flex flex-col justify-between gap-4 border-b border-[#1F2C30] pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#F1F5F3]">Görsel Analizi</h1>
          <p className="mt-1 text-sm text-[#94A3B8]">
            Piksel kalıntılarının korunması için görseller yeniden boyutlandırılmadan doğrudan 64×64 yamalar hâlinde analiz edilir.
          </p>
        </div>

        {/* Distinct Model Mode Selector Cards */}
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <button
            type="button"
            disabled={isAnalyzing}
            onClick={() => handleModeChange('exp3_v4')}
            className={`flex items-center justify-between rounded-xl border p-3.5 text-left transition-all ${
              analysisMode === 'exp3_v4'
                ? 'border-lime-400/50 bg-gradient-to-r from-lime-400/12 to-[#141B1E] shadow-glowLime'
                : 'border-[#1F2C30] bg-[#141B1E]/80 hover:border-[#2C3E44]'
            } disabled:opacity-50`}
          >
            <div className="flex items-center gap-3">
              <div
                className={`flex h-9 w-9 items-center justify-center rounded-lg border ${
                  analysisMode === 'exp3_v4'
                    ? 'border-lime-400/40 bg-lime-400/15 text-lime-300'
                    : 'border-[#1F2C30] bg-[#0E1315] text-[#64748B]'
                }`}
              >
                <ShieldCheck className="h-4 w-4" />
              </div>
              <div>
                <div className="text-xs font-bold text-[#F1F5F3]">İkili Tespit (EXP3-v4)</div>
                <div className="mt-0.5 font-mono text-[11px] text-lime-300">RAW / STEGO</div>
              </div>
            </div>
            <span
              className={`h-2.5 w-2.5 rounded-full ${
                analysisMode === 'exp3_v4'
                  ? 'bg-[#A3E635] shadow-[0_0_8px_#A3E635]'
                  : 'bg-[#1F2C30]'
              }`}
            />
          </button>

          <button
            type="button"
            disabled={isAnalyzing}
            onClick={() => handleModeChange('exp5')}
            className={`flex items-center justify-between rounded-xl border p-3.5 text-left transition-all ${
              analysisMode === 'exp5'
                ? 'border-cyan-400/50 bg-gradient-to-r from-cyan-400/12 to-[#141B1E] shadow-glowCyan'
                : 'border-[#1F2C30] bg-[#141B1E]/80 hover:border-[#2C3E44]'
            } disabled:opacity-50`}
          >
            <div className="flex items-center gap-3">
              <div
                className={`flex h-9 w-9 items-center justify-center rounded-lg border ${
                  analysisMode === 'exp5'
                    ? 'border-cyan-400/40 bg-cyan-400/15 text-cyan-300'
                    : 'border-[#1F2C30] bg-[#0E1315] text-[#64748B]'
                }`}
              >
                <Layers className="h-4 w-4" />
              </div>
              <div>
                <div className="text-xs font-bold text-[#F1F5F3]">Yöntem Sınıflandırma (EXP5)</div>
                <div className="mt-0.5 font-mono text-[11px] text-cyan-300">RAW / LSB / BPCS / PVD</div>
              </div>
            </div>
            <span
              className={`h-2.5 w-2.5 rounded-full ${
                analysisMode === 'exp5'
                  ? 'bg-cyan-400 shadow-[0_0_8px_#22D3EE]'
                  : 'bg-[#1F2C30]'
              }`}
            />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Upload & Preview Column */}
        <div className="space-y-4 lg:col-span-6">
          <div className="forensic-card rounded-2xl p-5">
            <input
              ref={inputRef}
              type="file"
              accept=".png,.jpg,.jpeg,image/png,image/jpeg"
              className="hidden"
              onChange={(e) => handleFile(e.target.files?.[0])}
            />

            {!selected ? (
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragActive(true);
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={(e) => {
                  e.preventDefault();
                  setDragActive(false);
                  handleFile(e.dataTransfer.files?.[0]);
                }}
                onClick={() => inputRef.current?.click()}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') inputRef.current?.click();
                }}
                className={`relative flex min-h-[290px] cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-6 text-center transition-all ${
                  dragActive
                    ? 'border-cyan-400 bg-cyan-400/10'
                    : 'border-[#25353A] bg-[#0E1315] hover:border-lime-400/50'
                }`}
              >
                {/* Corner Reticles */}
                <span className="pointer-events-none absolute left-3 top-3 h-3 w-3 border-l-2 border-t-2 border-cyan-400/40" />
                <span className="pointer-events-none absolute right-3 top-3 h-3 w-3 border-r-2 border-t-2 border-cyan-400/40" />
                <span className="pointer-events-none absolute bottom-3 left-3 h-3 w-3 border-b-2 border-l-2 border-cyan-400/40" />
                <span className="pointer-events-none absolute bottom-3 right-3 h-3 w-3 border-b-2 border-r-2 border-cyan-400/40" />

                <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-[#1F2C30] bg-[#141B1E] text-[#A3E635] shadow-glowLime">
                  <Upload className="h-6 w-6" />
                </div>
                <p className="mt-4 text-sm font-semibold text-[#F1F5F3]">
                  Adli İnceleme İçin Görsel Yükleyin
                </p>
                <p className="mt-1 max-w-xs text-xs text-[#94A3B8]">
                  Dosyayı sürükleyip bırakın veya seçin (PNG, JPG, JPEG · min. 64×64 px)
                </p>
                <span className="mt-4 rounded-full border border-[#1F2C30] bg-[#141B1E] px-3 py-1 font-mono text-[10px] text-cyan-300">
                  Kayıpsız stride64_edge yama çıkarımı
                </span>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="forensic-well relative flex items-center justify-center overflow-hidden rounded-xl p-4">
                  <img
                    src={selected.previewUrl}
                    alt="Yüklenen görsel ön izlemesi"
                    className="max-h-64 w-auto rounded-lg object-contain"
                  />
                </div>

                {/* File metadata */}
                <div className="forensic-well grid grid-cols-3 gap-3 rounded-xl p-3.5 text-xs">
                  <div className="min-w-0">
                    <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Dosya Adı</div>
                    <div className="mt-1 truncate font-mono text-[#F1F5F3]" title={selected.file.name}>
                      {selected.file.name}
                    </div>
                  </div>
                  <div>
                    <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Boyut</div>
                    <div className="mt-1 font-mono text-[#F1F5F3]">
                      {formatBytes(selected.file.size)}
                    </div>
                  </div>
                  <div>
                    <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Çözünürlük</div>
                    <div className="mt-1 font-mono text-cyan-300">
                      {selected.width}×{selected.height}
                    </div>
                  </div>
                </div>

                {isTooSmall && (
                  <div className="flex items-start gap-2 rounded-xl border border-amber-500/40 bg-amber-950/30 p-3 text-xs text-amber-200">
                    <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
                    <span>
                      Görsel boyutu 64×64 pikselin altında ({selected.width}×{selected.height}).{' '}
                      {analysisMode === 'exp3_v4' ? 'EXP3-v4' : 'EXP5'} modeli en az 64×64 piksel gerektirir.
                    </span>
                  </div>
                )}

                {isAnalyzing && (
                  <div className="space-y-2 rounded-xl border border-cyan-500/35 bg-[#0E1315] p-3.5">
                    <div className="flex items-center justify-between text-xs text-cyan-200">
                      <span className="inline-flex items-center gap-2">
                        <Loader2 className="h-3.5 w-3.5 animate-spin text-cyan-400" />
                        {analysisMode === 'exp3_v4'
                          ? 'EXP3-v4 yamaları analiz ediliyor...'
                          : 'EXP5 4 sınıflı yöntem analizi yapılıyor...'}
                      </span>
                      <span className="font-mono text-[11px] text-[#94A3B8]">Norm-LSE</span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#192326]">
                      <div className="h-full w-2/3 animate-pulse rounded-full bg-gradient-to-r from-[#A3E635] to-cyan-400" />
                    </div>
                  </div>
                )}

                <div className="flex flex-wrap items-center gap-2.5">
                  <button
                    type="button"
                    disabled={isTooSmall || isAnalyzing || alreadyAnalyzedSameFile}
                    onClick={runAnalysis}
                    className={`inline-flex flex-1 items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-bold text-[#0B0F10] transition-all disabled:cursor-not-allowed disabled:opacity-45 ${
                      analysisMode === 'exp5'
                        ? 'bg-cyan-400 shadow-glowCyan hover:bg-cyan-300'
                        : 'bg-[#A3E635] shadow-glowLime hover:bg-[#BEF264]'
                    }`}
                  >
                    {isAnalyzing ? (
                      <>
                        <Loader2 className="h-4 w-4 animate-spin" />
                        Analiz Ediliyor...
                      </>
                    ) : alreadyAnalyzedSameFile ? (
                      <>
                        <CheckCircle2 className="h-4 w-4" />
                        Analiz Tamamlandı
                      </>
                    ) : (
                      <>
                        <ScanSearch className="h-4 w-4" />
                        Analizi Başlat
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    disabled={isAnalyzing}
                    onClick={() => inputRef.current?.click()}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#1F2C30] bg-[#0E1315] px-3.5 py-2.5 text-xs font-medium text-[#F1F5F3] hover:border-cyan-400/40 disabled:opacity-45"
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Değiştir
                  </button>
                  <button
                    type="button"
                    disabled={isAnalyzing}
                    onClick={clearFile}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#1F2C30] bg-[#0E1315] px-3.5 py-2.5 text-xs font-medium text-[#94A3B8] hover:text-[#F1F5F3] disabled:opacity-45"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    Kaldır
                  </button>
                </div>
              </div>
            )}

            {fileError && (
              <div className="mt-3 rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-xs text-red-200">
                {fileError}
              </div>
            )}

            {apiError && (
              <div className="mt-3 flex items-start gap-2 rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-xs text-red-200">
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{apiError}</span>
              </div>
            )}
          </div>
        </div>

        {/* Result Panel Column (Forensic Report View) */}
        <div className="lg:col-span-6">
          <div className="forensic-card flex h-full flex-col justify-between rounded-2xl p-5">
            <div>
              <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3.5">
                <div>
                  <h2 className="text-sm font-bold text-[#F1F5F3]">Adli İnceleme Sonucu</h2>
                  <p className="text-[11px] text-[#64748B]">
                    {analysisMode === 'exp3_v4' ? 'EXP3-v4 İkili Steganaliz' : 'EXP5 4 Sınıflı Yöntem'}
                  </p>
                </div>
                {hasActiveResult ? (
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/35 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
                    <CheckCircle2 className="h-3 w-3" />
                    {savedToHistory ? 'Geçmişe kaydedildi' : 'Tamamlandı'}
                  </span>
                ) : (
                  <span className="rounded-full border border-[#1F2C30] bg-[#0E1315] px-2.5 py-0.5 text-[11px] text-[#94A3B8]">
                    {isAnalyzing ? 'İşleniyor...' : 'Analiz bekleniyor'}
                  </span>
                )}
              </div>

              {!hasActiveResult ? (
                <div className="forensic-well my-6 flex flex-col items-center rounded-xl border-dashed px-4 py-14 text-center">
                  <ImageIcon className="h-9 w-9 text-[#64748B]" />
                  <p className="mt-3 text-sm font-semibold text-[#F1F5F3]">
                    {isAnalyzing ? 'Model Çıkarımı Çalışıyor' : 'Gerçek Analiz Bekleniyor'}
                  </p>
                  <p className="mt-1 max-w-sm text-xs leading-relaxed text-[#94A3B8]">
                    {isAnalyzing
                      ? `Görsel stride64_edge yamalarına bölünüp ${analysisMode === 'exp3_v4' ? 'EXP3-v4' : 'EXP5'} modelinden geçiriliyor.`
                      : `Bir görsel seçip "Analizi Başlat" butonuna tıkladığınızda gerçek ${analysisMode === 'exp3_v4' ? 'EXP3-v4' : 'EXP5'} sonucu burada görüntülenecektir.`}
                  </p>
                </div>
              ) : analysisMode === 'exp5' && exp5Result ? (
                <div className="mt-4 space-y-4">
                  {/* EXP5 Verdict + Softmax Score */}
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                    <div className="forensic-well rounded-xl p-4">
                      <div className="flex items-center justify-between text-[11px] text-[#94A3B8]">
                        <span>EXP5 Yöntem Tahmini</span>
                        {exp5Result.prediction === 'RAW' ? (
                          <ShieldCheck className="h-4 w-4 text-emerald-400" />
                        ) : (
                          <ShieldAlert className="h-4 w-4 text-cyan-400" />
                        )}
                      </div>
                      <div className="mt-2">
                        <PredictionBadge label={exp5Result.prediction} size="md" />
                      </div>
                      <div className="mt-2 text-[11px] leading-relaxed text-[#94A3B8]">
                        {exp5Result.prediction === 'RAW'
                          ? 'Temiz görsel sınıfı öngörüldü'
                          : `${exp5Result.prediction} gömme izi ile uyumlu kalıntı (mesaj içeriğini çözmez)`}
                      </div>
                    </div>

                    <div className="forensic-well rounded-xl p-4">
                      <div className="text-[11px] text-[#94A3B8]">Model Skoru (Softmax Maks.)</div>
                      <div className="mt-1.5 font-mono text-2xl font-bold tabular-nums text-[#F1F5F3]">
                        %{confidencePct}
                      </div>
                      <div className="mt-1 font-mono text-[11px] text-cyan-300">
                        argmax(softmax) · {exp5Result.pooling}
                      </div>
                    </div>
                  </div>

                  {/* EXP5 Modern Horizontal Softmax Bars */}
                  <div className="forensic-well space-y-3 rounded-xl p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-[#F1F5F3]">
                        Modelin Softmax Skorları (4 Sınıf)
                      </span>
                      <span className="rounded border border-[#1F2C30] bg-[#141B1E] px-2 py-0.5 text-[10px] text-[#94A3B8]">
                        Kalibre edilmiş olasılık değildir
                      </span>
                    </div>
                    <div className="space-y-2.5">
                      {(
                        [
                          { label: 'RAW', val: exp5Result.prob_raw, bar: 'bg-emerald-400', txt: 'text-emerald-300' },
                          { label: 'LSB', val: exp5Result.prob_lsb, bar: 'bg-cyan-400', txt: 'text-cyan-300' },
                          { label: 'BPCS', val: exp5Result.prob_bpcs, bar: 'bg-amber-400', txt: 'text-amber-300' },
                          { label: 'PVD', val: exp5Result.prob_pvd, bar: 'bg-indigo-400', txt: 'text-indigo-300' },
                        ] as const
                      ).map((cls) => (
                        <div key={cls.label}>
                          <div className="mb-1 flex items-center justify-between text-xs">
                            <span className={`font-mono font-semibold ${cls.txt}`}>{cls.label}</span>
                            <span className="font-mono tabular-nums text-[#F1F5F3]">
                              %{(cls.val * 100).toFixed(2)}
                            </span>
                          </div>
                          <div className="h-2 w-full overflow-hidden rounded-full bg-[#192326]">
                            <div
                              className={`h-full rounded-full transition-all ${cls.bar}`}
                              style={{ width: `${Math.min(100, Math.max(0, cls.val * 100))}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Image & Patch Metadata */}
                  <div className="forensic-well grid grid-cols-3 gap-3 rounded-xl p-3.5 text-xs">
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Görsel Boyutu</div>
                      <div className="mt-1 font-mono text-[#F1F5F3]">
                        {exp5Result.image_width}×{exp5Result.image_height}
                      </div>
                    </div>
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Patch Sayısı</div>
                      <div className="mt-1 font-mono text-[#F1F5F3]">{exp5Result.n_patches}</div>
                    </div>
                    <div className="min-w-0">
                      <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Model</div>
                      <div className="mt-1 truncate font-mono text-cyan-300" title={exp5Result.model_name}>
                        {exp5Result.model_name}
                      </div>
                    </div>
                  </div>

                  {/* PDF Export Button (EXP5) */}
                  <div className="pt-1">
                    <button
                      type="button"
                      disabled={pdfGenerating || !lastRecord}
                      onClick={async () => {
                        if (!lastRecord) return;
                        setPdfGenerating(true);
                        setPdfError(null);
                        try {
                          await generateForensicPdfReport(lastRecord);
                        } catch (err) {
                          setPdfError(
                            err instanceof Error ? err.message : 'PDF raporu oluşturulamadı.'
                          );
                        } finally {
                          setPdfGenerating(false);
                        }
                      }}
                      className="inline-flex w-full items-center justify-center gap-2 rounded-xl border border-cyan-400/40 bg-[#0E1315] px-4 py-2.5 text-xs font-semibold text-cyan-300 transition-colors hover:bg-cyan-400/10 disabled:opacity-50"
                    >
                      {pdfGenerating ? (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin" />
                          PDF Raporu Oluşturuluyor...
                        </>
                      ) : (
                        <>
                          <FileDown className="h-4 w-4" />
                          PDF Raporu İndir (EXP5)
                        </>
                      )}
                    </button>
                    {pdfError && (
                      <div className="mt-2 rounded-xl border border-red-500/40 bg-red-950/30 p-2.5 text-xs text-red-200">
                        {pdfError}
                      </div>
                    )}
                  </div>
                </div>
              ) : result ? (
                <div className="mt-4 space-y-4">
                  {/* Main Verdict + Confidence */}
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                    <div className="forensic-well rounded-xl p-4">
                      <div className="flex items-center justify-between text-[11px] text-[#94A3B8]">
                        <span>Sınıflandırma Kararı</span>
                        {result.prediction === 'STEGO' ? (
                          <ShieldAlert className="h-4 w-4 text-[#A3E635]" />
                        ) : (
                          <ShieldCheck className="h-4 w-4 text-emerald-400" />
                        )}
                      </div>
                      <div className="mt-2">
                        <PredictionBadge label={result.prediction} size="md" />
                      </div>
                      <div className="mt-2 text-[11px] leading-relaxed text-[#94A3B8]">
                        {result.prediction === 'STEGO'
                          ? 'Gizli veri / steganografi izi tespit edildi'
                          : 'Temiz görsel (steganografi izi tespit edilmedi)'}
                      </div>
                    </div>

                    <div className="forensic-well rounded-xl p-4">
                      <div className="text-[11px] text-[#94A3B8]">Güven Skoru</div>
                      <div className="mt-1.5 font-mono text-2xl font-bold tabular-nums text-[#F1F5F3]">
                        %{confidencePct}
                      </div>
                      <div className="mt-1 font-mono text-[11px] text-lime-300">
                        Eşik: {result.decision_threshold.toFixed(2)} ({result.pooling})
                      </div>
                    </div>
                  </div>

                  {/* Probabilities */}
                  <div className="forensic-well grid grid-cols-1 gap-3 rounded-xl p-4 sm:grid-cols-2">
                    <div>
                      <div className="mb-1.5 flex justify-between text-xs">
                        <span className="font-mono text-emerald-300">RAW Olasılığı</span>
                        <span className="font-mono tabular-nums text-[#F1F5F3]">
                          %{(result.prob_raw * 100).toFixed(2)}
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-[#192326]">
                        <div
                          className="h-full rounded-full bg-emerald-400"
                          style={{ width: `${Math.min(100, Math.max(0, result.prob_raw * 100))}%` }}
                        />
                      </div>
                    </div>

                    <div>
                      <div className="mb-1.5 flex justify-between text-xs">
                        <span className="font-mono text-lime-300">STEGO Olasılığı</span>
                        <span className="font-mono tabular-nums text-[#F1F5F3]">
                          %{(result.prob_stego * 100).toFixed(2)}
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-[#192326]">
                        <div
                          className="h-full rounded-full bg-[#A3E635]"
                          style={{ width: `${Math.min(100, Math.max(0, result.prob_stego * 100))}%` }}
                        />
                      </div>
                    </div>
                  </div>

                  {/* Image & Patch Metadata */}
                  <div className="forensic-well grid grid-cols-3 gap-3 rounded-xl p-3.5 text-xs">
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Görsel Boyutu</div>
                      <div className="mt-1 font-mono text-[#F1F5F3]">
                        {result.image_width}×{result.image_height}
                      </div>
                    </div>
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Patch Sayısı</div>
                      <div className="mt-1 font-mono text-[#F1F5F3]">{result.n_patches}</div>
                    </div>
                    <div className="min-w-0">
                      <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Model</div>
                      <div className="mt-1 truncate font-mono text-lime-300" title={result.model_name}>
                        {result.model_name}
                      </div>
                    </div>
                  </div>

                  {/* PDF Export Button */}
                  <div className="pt-1">
                    <button
                      type="button"
                      disabled={pdfGenerating || !lastRecord}
                      onClick={async () => {
                        if (!lastRecord) return;
                        setPdfGenerating(true);
                        setPdfError(null);
                        try {
                          await generateForensicPdfReport(lastRecord);
                        } catch (err) {
                          setPdfError(
                            err instanceof Error ? err.message : 'PDF raporu oluşturulamadı.'
                          );
                        } finally {
                          setPdfGenerating(false);
                        }
                      }}
                      className="inline-flex w-full items-center justify-center gap-2 rounded-xl border border-lime-400/40 bg-[#0E1315] px-4 py-2.5 text-xs font-semibold text-lime-300 transition-colors hover:bg-lime-400/10 disabled:opacity-50"
                    >
                      {pdfGenerating ? (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin" />
                          PDF Raporu Oluşturuluyor...
                        </>
                      ) : (
                        <>
                          <FileDown className="h-4 w-4" />
                          PDF Raporu İndir
                        </>
                      )}
                    </button>
                    {pdfError && (
                      <div className="mt-2 rounded-xl border border-red-500/40 bg-red-950/30 p-2.5 text-xs text-red-200">
                        {pdfError}
                      </div>
                    )}
                  </div>
                </div>
              ) : null}
            </div>

            {/* Collapsible Technical Details */}
            <div className="mt-5 border-t border-[#1F2C30] pt-3.5">
              <button
                type="button"
                onClick={() => setTechOpen((v) => !v)}
                className="flex w-full items-center justify-between text-xs font-medium text-[#94A3B8] hover:text-[#F1F5F3]"
              >
                <span>Teknik Telemetri Detayları</span>
                {techOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </button>
              {techOpen && (
                <div className="forensic-well mt-3 space-y-1.5 rounded-xl p-3.5 font-mono text-[11px] text-[#94A3B8]">
                  {analysisMode === 'exp5' ? (
                    <>
                      <div>
                        Model: {exp5Result ? exp5Result.model_name : 'Exp5SRMStegNet (30×3 SRM, groups3, TLU T=3)'}
                      </div>
                      <div>Yama Çıkarımı: stride64_edge (64×64, resize yok)</div>
                      <div>
                        MIL Pooling: {exp5Result ? `${exp5Result.pooling} (tau=${exp5Result.lse_tau})` : 'Norm-LSE (tau=1.0)'} · Karar: argmax(softmax)
                      </div>
                      <div>
                        Bag Logits: {exp5Result ? `[${exp5Result.bag_logits.map((v) => v.toFixed(4)).join(', ')}]` : '—'}
                      </div>
                      <div>
                        Orijinal Mod / Format:{' '}
                        {exp5Result ? `${exp5Result.image_mode_original} / ${exp5Result.image_format}` : '—'}
                      </div>
                    </>
                  ) : (
                    <>
                      <div>Model: {result ? result.model_name : 'SRMStegNet (30×3 SRM, groups=3, TLU T=3)'}</div>
                      <div>Yama Çıkarımı: stride64_edge (64×64, resize yok)</div>
                      <div>
                        MIL Pooling: {result ? `${result.pooling} (tau=${result.lse_tau})` : 'Norm-LSE (tau=1.0)'} · Eşik:{' '}
                        {result ? result.decision_threshold.toFixed(2) : '0.50'}
                      </div>
                      <div>Bag Skoru: {result ? result.bag_score.toFixed(6) : '—'}</div>
                      <div>
                        Orijinal Mod / Format: {result ? `${result.image_mode_original} / ${result.image_format}` : '—'}
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
