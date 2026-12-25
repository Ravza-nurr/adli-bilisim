import React, { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  ArrowRight,
  Cpu,
  Database,
  Layers,
  ScanSearch,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react';
import { ModeBadge, PredictionBadge } from '../components/ForensicBadges';
import { MiaPawIcon } from '../components/MiaPawIcon';
import { HealthResponse, fetchHealth } from '../services/api';
import { AnalysisRecord, getAllAnalyses, getRecordMode } from '../services/historyDb';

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

export const DashboardPage: React.FC = () => {
  const [records, setRecords] = useState<AnalysisRecord[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const list = await getAllAnalyses();
        if (active) setRecords(list);
      } catch {
        if (active) setRecords([]);
      }
    })();

    (async () => {
      try {
        const h = await fetchHealth();
        if (active) {
          setHealth(h);
          setHealthError(null);
        }
      } catch (err) {
        if (active) {
          setHealth(null);
          setHealthError(err instanceof Error ? err.message : 'Backend erişilemiyor.');
        }
      }
    })();

    return () => {
      active = false;
    };
  }, []);

  const stats = useMemo(() => {
    const total = records.length;
    const exp3Records = records.filter((r) => getRecordMode(r) === 'exp3_v4');
    const exp5Records = records.filter((r) => getRecordMode(r) === 'exp5');

    const rawCount = exp3Records.filter((r) => r.prediction === 'RAW').length;
    const stegoCount = exp3Records.filter((r) => r.prediction === 'STEGO').length;
    const exp3Total = exp3Records.length;
    const rawPct = exp3Total > 0 ? (rawCount / exp3Total) * 100 : 0;
    const stegoPct = exp3Total > 0 ? (stegoCount / exp3Total) * 100 : 0;

    const exp5Total = exp5Records.length;
    const exp5Counts = {
      RAW: exp5Records.filter((r) => r.prediction === 'RAW').length,
      LSB: exp5Records.filter((r) => r.prediction === 'LSB').length,
      BPCS: exp5Records.filter((r) => r.prediction === 'BPCS').length,
      PVD: exp5Records.filter((r) => r.prediction === 'PVD').length,
    };

    return {
      total,
      exp3Total,
      rawCount,
      stegoCount,
      rawPct,
      stegoPct,
      exp5Total,
      exp5Counts,
    };
  }, [records]);

  const recentRecords = records.slice(0, 6);

  return (
    <div className="space-y-6">
      {/* Forensic Command Hero */}
      <div className="forensic-card relative overflow-hidden rounded-2xl p-6 sm:p-7">
        <div className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-cyan-400/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-16 left-1/3 h-44 w-44 rounded-full bg-lime-400/10 blur-3xl" />

        <div className="relative flex flex-col justify-between gap-5 lg:flex-row lg:items-center">
          <div className="max-w-2xl">
            <div className="inline-flex items-center gap-2 rounded-full border border-cyan-400/30 bg-cyan-400/10 px-3 py-1 text-[11px] font-medium text-cyan-300">
              <Activity className="h-3.5 w-3.5" />
              <span>Adli Bilişim AI Steganaliz Platformu</span>
            </div>
            <h1 className="mt-3 text-2xl font-bold tracking-tight text-[#F1F5F3] sm:text-3xl">
              Piksel Düzeyinde Steganografi İnceleme Konsolu
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-[#94A3B8]">
              Görselleri yeniden boyutlandırmadan 64×64 yamalar üzerinden <span className="font-mono text-lime-300">EXP3-v4</span> ile ikili gizli veri tespiti ve <span className="font-mono text-cyan-300">EXP5</span> ile yöntem sınıflandırması gerçekleştirin.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 self-start lg:self-center">
            <Link
              to="/analyze"
              className="inline-flex items-center gap-2 rounded-xl bg-[#A3E635] px-5 py-3 text-sm font-bold text-[#0B0F10] shadow-glowLime transition-all hover:bg-[#BEF264]"
            >
              <ScanSearch className="h-4 w-4" />
              Yeni Analiz Başlat
            </Link>
            <Link
              to="/model"
              className="inline-flex items-center gap-2 rounded-xl border border-[#1F2C30] bg-[#0E1315] px-4 py-3 text-xs font-semibold text-[#F1F5F3] transition-colors hover:border-cyan-400/40 hover:text-cyan-300"
            >
              <Cpu className="h-4 w-4 text-cyan-400" />
              Model Mimarisi
            </Link>
          </div>
        </div>
      </div>

      {/* Dual Engine Status Cards */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {/* EXP3-v4 Engine Card */}
        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-lime-400/30 bg-lime-400/10 text-lime-300">
                <ShieldCheck className="h-5 w-5" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-sm font-bold text-[#F1F5F3]">EXP3-v4 · İkili Tespit Motoru</h2>
                  <span className="rounded border border-lime-400/30 bg-lime-400/10 px-1.5 py-0.5 font-mono text-[10px] text-lime-300">
                    RAW / STEGO
                  </span>
                </div>
                <p className="mt-0.5 font-mono text-[11px] text-[#94A3B8]">
                  SRMStegNet (groups=3) · Norm-LSE · Eşik 0.50
                </p>
              </div>
            </div>

            {health?.model_loaded ? (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/35 bg-emerald-500/10 px-2.5 py-1 text-[11px] font-medium text-emerald-300">
                <span className="h-2 w-2 rounded-full bg-emerald-400 shadow-[0_0_8px_#34D399]" />
                Hazır
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/35 bg-amber-500/10 px-2.5 py-1 text-[11px] font-medium text-amber-300">
                <span className="h-2 w-2 rounded-full bg-amber-400" />
                {health ? 'Yüklenmedi' : 'Çevrimdışı'}
              </span>
            )}
          </div>

          <div className="forensic-well mt-4 grid grid-cols-3 gap-2 rounded-xl p-3 text-xs">
            <div>
              <div className="text-[10px] text-[#64748B]">Checkpoint</div>
              <div className="mt-0.5 font-mono text-[#F1F5F3]">
                {health?.model_loaded ? `Epoch ${health.checkpoint_epoch ?? 19}` : '—'}
              </div>
            </div>
            <div>
              <div className="text-[10px] text-[#64748B]">Donanım</div>
              <div className="mt-0.5 font-mono text-[#F1F5F3]">
                {health?.device ? health.device.toUpperCase() : '—'}
              </div>
            </div>
            <div>
              <div className="text-[10px] text-[#64748B]">Test ROC-AUC</div>
              <div className="mt-0.5 font-mono text-lime-300">%99.947</div>
            </div>
          </div>
          {!health?.model_loaded && (
            <div className="mt-2 truncate text-[11px] text-amber-300/80" title={health?.error || healthError || ''}>
              {health?.error || healthError || 'FastAPI sunucusu bekleniyor'}
            </div>
          )}
        </div>

        {/* EXP5 Engine Card */}
        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-400/30 bg-cyan-400/10 text-cyan-300">
                <Layers className="h-5 w-5" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-sm font-bold text-[#F1F5F3]">EXP5 · Yöntem Sınıflandırma</h2>
                  <span className="rounded border border-cyan-400/30 bg-cyan-400/10 px-1.5 py-0.5 font-mono text-[10px] text-cyan-300">
                    4 Sınıf
                  </span>
                </div>
                <p className="mt-0.5 font-mono text-[11px] text-[#94A3B8]">
                  Exp5SRMStegNet · RAW / LSB / BPCS / PVD
                </p>
              </div>
            </div>

            {health?.exp5?.model_loaded ? (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/35 bg-emerald-500/10 px-2.5 py-1 text-[11px] font-medium text-emerald-300">
                <span className="h-2 w-2 rounded-full bg-emerald-400 shadow-[0_0_8px_#34D399]" />
                Hazır
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/35 bg-amber-500/10 px-2.5 py-1 text-[11px] font-medium text-amber-300">
                <span className="h-2 w-2 rounded-full bg-amber-400" />
                {health ? 'Yüklenmedi' : 'Çevrimdışı'}
              </span>
            )}
          </div>

          <div className="forensic-well mt-4 grid grid-cols-3 gap-2 rounded-xl p-3 text-xs">
            <div>
              <div className="text-[10px] text-[#64748B]">Checkpoint</div>
              <div className="mt-0.5 font-mono text-[#F1F5F3]">
                {health?.exp5?.model_loaded ? `Epoch ${health.exp5.checkpoint_epoch ?? 19}` : '—'}
              </div>
            </div>
            <div>
              <div className="text-[10px] text-[#64748B]">Donanım</div>
              <div className="mt-0.5 font-mono text-[#F1F5F3]">
                {health?.exp5?.device ? health.exp5.device.toUpperCase() : '—'}
              </div>
            </div>
            <div>
              <div className="text-[10px] text-[#64748B]">val_eval MF1</div>
              <div className="mt-0.5 font-mono text-cyan-300">%98.74</div>
            </div>
          </div>
          {!health?.exp5?.model_loaded && (
            <div className="mt-2 truncate text-[11px] text-amber-300/80" title={health?.exp5?.error || healthError || ''}>
              {health?.exp5?.error || healthError || 'FastAPI sunucusu bekleniyor'}
            </div>
          )}
        </div>
      </div>

      {/* KPI Strip */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-[#94A3B8]">
            <span>Toplam İnceleme</span>
            <Database className="h-4 w-4 text-cyan-400" />
          </div>
          <div className="mt-3 font-mono text-3xl font-bold tabular-nums text-[#F1F5F3]">
            {stats.total}
          </div>
          <div className="mt-1.5 text-xs text-[#64748B]">
            {stats.total === 0
              ? 'Henüz yerel kayıt yok'
              : `EXP3-v4: ${stats.exp3Total} · EXP5: ${stats.exp5Total}`}
          </div>
        </div>

        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-[#94A3B8]">
            <span>EXP3-v4 Temiz (RAW)</span>
            <ShieldCheck className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-3 font-mono text-3xl font-bold tabular-nums text-emerald-300">
            {stats.rawCount}
          </div>
          <div className="mt-1.5 text-xs text-[#64748B]">
            {stats.exp3Total === 0 ? 'EXP3-v4 kaydı yok' : `Oran: %${stats.rawPct.toFixed(1)}`}
          </div>
        </div>

        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-[#94A3B8]">
            <span>EXP3-v4 Şüpheli (STEGO)</span>
            <ShieldAlert className="h-4 w-4 text-[#A3E635]" />
          </div>
          <div className="mt-3 font-mono text-3xl font-bold tabular-nums text-[#A3E635]">
            {stats.stegoCount}
          </div>
          <div className="mt-1.5 text-xs text-[#64748B]">
            {stats.exp3Total === 0 ? 'EXP3-v4 kaydı yok' : `Oran: %${stats.stegoPct.toFixed(1)}`}
          </div>
        </div>

        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-[#94A3B8]">
            <span>EXP5 Yöntem Analizi</span>
            <Layers className="h-4 w-4 text-cyan-400" />
          </div>
          <div className="mt-3 font-mono text-3xl font-bold tabular-nums text-cyan-300">
            {stats.exp5Total}
          </div>
          <div className="mt-1.5 font-mono text-[11px] text-[#64748B]">
            R:{stats.exp5Counts.RAW} · L:{stats.exp5Counts.LSB} · B:{stats.exp5Counts.BPCS} · P:{stats.exp5Counts.PVD}
          </div>
        </div>
      </div>

      {/* Distribution & Recent Analyses */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="forensic-card rounded-2xl p-5 lg:col-span-5">
          <h2 className="text-sm font-bold text-[#F1F5F3]">Sınıf Dağılımı &amp; Telemetri</h2>
          <p className="mt-0.5 text-xs text-[#64748B]">
            Mod bazlı yerel inceleme dağılımları
          </p>

          <div className="mt-5 space-y-5">
            {/* EXP3-v4 Stacked Bar */}
            <div className="forensic-well rounded-xl p-3.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-[#F1F5F3]">EXP3-v4 Dağılımı</span>
                <span className="font-mono text-[11px] text-[#94A3B8]">n = {stats.exp3Total}</span>
              </div>
              <div className="mt-2.5 flex h-2.5 w-full overflow-hidden rounded-full bg-[#192326]">
                {stats.exp3Total > 0 && (
                  <>
                    <div
                      className="h-full bg-emerald-400 transition-all"
                      style={{ width: `${stats.rawPct}%` }}
                    />
                    <div
                      className="h-full bg-[#A3E635] transition-all"
                      style={{ width: `${stats.stegoPct}%` }}
                    />
                  </>
                )}
              </div>
              <div className="mt-2.5 flex items-center justify-between text-[11px]">
                <span className="inline-flex items-center gap-1.5 text-emerald-300">
                  <span className="h-2 w-2 rounded-full bg-emerald-400" />
                  RAW: {stats.rawCount} (%{stats.rawPct.toFixed(1)})
                </span>
                <span className="inline-flex items-center gap-1.5 text-lime-300">
                  <span className="h-2 w-2 rounded-full bg-[#A3E635]" />
                  STEGO: {stats.stegoCount} (%{stats.stegoPct.toFixed(1)})
                </span>
              </div>
            </div>

            {/* EXP5 4-Class Stacked Bar */}
            <div className="forensic-well rounded-xl p-3.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-[#F1F5F3]">EXP5 Yöntem Dağılımı</span>
                <span className="font-mono text-[11px] text-[#94A3B8]">n = {stats.exp5Total}</span>
              </div>
              <div className="mt-2.5 flex h-2.5 w-full overflow-hidden rounded-full bg-[#192326]">
                {stats.exp5Total > 0 && (
                  <>
                    <div
                      className="h-full bg-emerald-400"
                      style={{ width: `${(stats.exp5Counts.RAW / stats.exp5Total) * 100}%` }}
                    />
                    <div
                      className="h-full bg-cyan-400"
                      style={{ width: `${(stats.exp5Counts.LSB / stats.exp5Total) * 100}%` }}
                    />
                    <div
                      className="h-full bg-amber-400"
                      style={{ width: `${(stats.exp5Counts.BPCS / stats.exp5Total) * 100}%` }}
                    />
                    <div
                      className="h-full bg-indigo-400"
                      style={{ width: `${(stats.exp5Counts.PVD / stats.exp5Total) * 100}%` }}
                    />
                  </>
                )}
              </div>
              <div className="mt-3 grid grid-cols-2 gap-2 text-[11px]">
                {(
                  [
                    { k: 'RAW', dot: 'bg-emerald-400', txt: 'text-emerald-300' },
                    { k: 'LSB', dot: 'bg-cyan-400', txt: 'text-cyan-300' },
                    { k: 'BPCS', dot: 'bg-amber-400', txt: 'text-amber-300' },
                    { k: 'PVD', dot: 'bg-indigo-400', txt: 'text-indigo-300' },
                  ] as const
                ).map((item) => {
                  const cnt = stats.exp5Counts[item.k];
                  const pct = stats.exp5Total > 0 ? (cnt / stats.exp5Total) * 100 : 0;
                  return (
                    <div
                      key={item.k}
                      className="flex items-center justify-between rounded-lg border border-[#1C272B] bg-[#141B1E] px-2.5 py-1.5"
                    >
                      <span className={`inline-flex items-center gap-1.5 font-mono ${item.txt}`}>
                        <span className={`h-1.5 w-1.5 rounded-full ${item.dot}`} />
                        {item.k}
                      </span>
                      <span className="font-mono text-[#F1F5F3]">
                        {cnt} <span className="text-[#64748B]">(%{pct.toFixed(0)})</span>
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* Recent Analyses */}
        <div className="forensic-card rounded-2xl p-5 lg:col-span-7">
          <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3.5">
            <div>
              <h2 className="text-sm font-bold text-[#F1F5F3]">Son İncelemeler</h2>
              <p className="mt-0.5 text-xs text-[#64748B]">IndexedDB yerel analiz akışı</p>
            </div>
            <Link
              to="/history"
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#1F2C30] bg-[#0E1315] px-3 py-1.5 text-xs font-medium text-[#A3E635] transition-colors hover:border-lime-400/40"
            >
              Tüm Geçmiş <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          {recentRecords.length === 0 ? (
            <div className="forensic-well mt-4 flex flex-col items-center justify-center rounded-xl border-dashed px-4 py-12 text-center">
              <ScanSearch className="h-8 w-8 text-[#64748B]" />
              <p className="mt-3 text-xs font-semibold text-[#F1F5F3]">Henüz kayıtlı analiz bulunmuyor</p>
              <p className="mt-1 max-w-sm text-xs text-[#94A3B8]">
                &ldquo;Yeni Analiz Başlat&rdquo; butonunu kullanarak EXP3-v4 veya EXP5 incelemesi başlatabilirsiniz.
              </p>
            </div>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-[#1F2C30] text-[11px] uppercase tracking-wider text-[#64748B]">
                    <th className="pb-2.5 font-semibold">Dosya</th>
                    <th className="pb-2.5 font-semibold">Mod</th>
                    <th className="pb-2.5 font-semibold">Boyut</th>
                    <th className="pb-2.5 font-semibold">Karar</th>
                    <th className="pb-2.5 font-semibold">Skor</th>
                    <th className="pb-2.5 text-right font-semibold">Tarih</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1C272B]">
                  {recentRecords.map((row) => (
                    <tr key={row.id} className="text-[#F1F5F3] transition-colors hover:bg-[#192326]/60">
                      <td className="max-w-[160px] truncate py-3 font-mono text-[11px]" title={row.filename}>
                        {row.filename}
                      </td>
                      <td className="py-3">
                        <ModeBadge mode={getRecordMode(row)} />
                      </td>
                      <td className="py-3 font-mono text-[#94A3B8]">
                        {row.imageWidth}×{row.imageHeight}
                      </td>
                      <td className="py-3">
                        <PredictionBadge label={row.prediction} />
                      </td>
                      <td className="py-3 font-mono tabular-nums text-[#F1F5F3]">
                        %{(row.confidence * 100).toFixed(2)}
                      </td>
                      <td className="py-3 text-right text-[#94A3B8]">{formatDate(row.createdAt)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Bottom-right decorative Mia paw */}
      <div className="flex justify-end pt-1">
        <div
          className="inline-flex items-center gap-2 rounded-full border border-[#1F2C30] bg-[#0F1416] px-3.5 py-1.5 text-emerald-400/80"
          title="Mia'nın pati izi"
        >
          <MiaPawIcon className="h-4 w-4" />
          <span className="text-[11px] text-[#94A3B8]">Mia&apos;nın izi</span>
        </div>
      </div>
    </div>
  );
};
