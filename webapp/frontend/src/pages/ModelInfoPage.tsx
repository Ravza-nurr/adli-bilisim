import React from 'react';
import { CheckCircle2, Cpu, Layers } from 'lucide-react';
import { PredictionBadge } from '../components/ForensicBadges';
import { PredictionLabel } from '../services/historyDb';

const TEST_METRICS = [
  { label: 'Accuracy', value: '%99.41', sub: '1.861 / 1.872 doğru' },
  { label: 'ROC-AUC', value: '%99.947', sub: '0.999470' },
  { label: 'Balanced Accuracy', value: '%99.36', sub: 'RAW %99.31 · STEGO %99.42' },
  { label: 'Macro F1', value: '%97.99', sub: 'Dengesiz sınıf (1:12) ort.' },
];

const EXP5_VAL_EVAL_METRICS = [
  { label: 'Görüntü Sayısı', value: '1.248' },
  { label: 'Accuracy', value: '%99,04' },
  { label: 'Balanced Accuracy', value: '%99,02' },
  { label: 'Macro Precision', value: '%98,47' },
  { label: 'Macro Recall', value: '%99,02' },
  { label: 'Macro F1', value: '%98,74' },
  { label: 'Macro ROC-AUC', value: '%99,90' },
];

const EXP5_FINAL_TEST_METRICS = [
  { label: 'Görüntü Sayısı', value: '1.872' },
  { label: 'İşlenen Yama', value: '49.062' },
  { label: 'Accuracy', value: '%99,09', highlight: true },
  { label: 'Balanced Accuracy', value: '%99,13', highlight: true },
  { label: 'Macro Precision', value: '%97,44' },
  { label: 'Macro Recall', value: '%99,13' },
  { label: 'Macro F1', value: '%98,23', highlight: true },
  { label: 'Macro ROC-AUC', value: '%99,99', highlight: true },
  { label: 'Doğru Tahmin', value: '1.855' },
  { label: 'Yanlış Tahmin', value: '17' },
  { label: 'Değerlendirme Süresi', value: '489,77 sn' },
  { label: 'Checkpoint', value: 'Epoch 19' },
];

const EXP5_PER_CLASS_TEST: Array<{
  cls: PredictionLabel;
  precision: string;
  recall: string;
  f1: string;
  ratio: string;
}> = [
  { cls: 'RAW', precision: '0.8994', recall: '0.9931', f1: '0.9439', ratio: '143/144' },
  { cls: 'LSB', precision: '1.0000', recall: '0.9844', f1: '0.9921', ratio: '567/576' },
  { cls: 'BPCS', precision: '0.9982', recall: '0.9878', f1: '0.9930', ratio: '569/576' },
  { cls: 'PVD', precision: '1.0000', recall: '1.0000', f1: '1.0000', ratio: '576/576' },
];

const EXP5_CM_LABELS: PredictionLabel[] = ['RAW', 'LSB', 'BPCS', 'PVD'];
const EXP5_CM_MATRIX = [
  [143, 0, 1, 0],
  [9, 567, 0, 0],
  [7, 0, 569, 0],
  [0, 0, 0, 576],
];

export const ModelInfoPage: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="border-b border-[#1F2C30] pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-[#F1F5F3]">Model Bilgileri</h1>
        <p className="mt-1 text-sm text-[#94A3B8]">
          EXP3-v4 (SRMStegNet + MIL Norm-LSE) ve EXP5 (Exp5SRMStegNet) mimarileri ve doğrulama/test metrikleri.
        </p>
      </div>

      {/* Explicit Final Test Badge (EXP3-v4) */}
      <div className="flex items-center gap-2.5 rounded-xl border border-emerald-500/35 bg-emerald-500/10 px-4 py-3 text-xs text-emerald-200">
        <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
        <span>
          Aşağıdaki EXP3-v4 performans metrikleri, eğitim ve doğrulamadan tamamen izole edilmiş <strong>Nihai Test Değerlendirmesi</strong>ne (<span className="font-mono">n = 1.872</span> görüntü: 144 RAW + 1.728 STEGO, Checkpoint Epoch 19) aittir.
        </span>
      </div>

      {/* EXP3-v4 Metrics Grid */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4 lg:grid-cols-4">
        {TEST_METRICS.map((m) => (
          <div
            key={m.label}
            className="forensic-card rounded-2xl p-4 sm:p-5"
          >
            <div className="text-xs text-[#94A3B8]">{m.label}</div>
            <div className="mt-1.5 font-mono text-2xl font-bold text-[#A3E635] sm:mt-2">{m.value}</div>
            <div className="mt-1 text-xs text-[#64748B]">{m.sub}</div>
          </div>
        ))}
      </div>

      {/* EXP3-v4 Architecture + Confusion Matrix */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="forensic-card min-w-0 rounded-2xl p-5 xl:col-span-7">
          <div className="flex items-center gap-2 border-b border-[#1F2C30] pb-3">
            <Layers className="h-4 w-4 text-[#A3E635]" />
            <h2 className="text-sm font-bold text-[#F1F5F3]">Mimari ve Ön İşleme Özeti (EXP3-v4)</h2>
          </div>
          <dl className="mt-4 space-y-3 text-xs">
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">Model Ailesi</dt>
              <dd className="font-mono text-[#F1F5F3]">EXP3-v4 · SRMStegNet (Epoch 19)</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">Ön Filtre Katmanı</dt>
              <dd className="font-mono text-[#F1F5F3]">30×3 sabit 5×5 SRM (groups=3) + TLU (T=3.0)</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">Yama Çıkarımı</dt>
              <dd className="font-mono text-[#F1F5F3]">stride64_edge (64×64, resize/interpolasyon yok)</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">MIL Birleştirme</dt>
              <dd className="font-mono text-[#F1F5F3]">Norm-LSE (tau=1.0) · Karar Eşiği = 0.50</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 sm:flex-row">
              <dt className="text-[#94A3B8]">Kapsanan Yöntemler</dt>
              <dd className="font-mono text-[#F1F5F3]">LSB, PVD, BPCS (4 payload · 4 domain)</dd>
            </div>
          </dl>
        </div>

        {/* EXP3-v4 Confusion Matrix */}
        <div className="forensic-card min-w-0 rounded-2xl p-5 xl:col-span-5">
          <div className="flex items-center gap-2 border-b border-[#1F2C30] pb-3">
            <Cpu className="h-4 w-4 text-[#A3E635]" />
            <h2 className="text-sm font-bold text-[#F1F5F3]">
              Confusion Matrix (Nihai Test)
            </h2>
          </div>

          <div className="mt-4">
            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div />
              <div className="py-1 font-medium text-[#94A3B8]">Tahmin: RAW</div>
              <div className="py-1 font-medium text-[#94A3B8]">Tahmin: STEGO</div>

              <div className="flex items-center justify-end pr-2 font-medium text-[#94A3B8]">
                Gerçek: RAW
              </div>
              <div className="rounded-xl border border-emerald-500/35 bg-emerald-500/10 p-4">
                <div className="font-mono text-xl font-bold text-emerald-300">143</div>
                <div className="mt-0.5 text-[10px] text-[#94A3B8]">Doğru RAW (TN)</div>
              </div>
              <div className="forensic-well rounded-xl p-4">
                <div className="font-mono text-xl font-bold text-[#F1F5F3]">1</div>
                <div className="mt-0.5 text-[10px] text-[#94A3B8]">Yanlış STEGO (FP)</div>
              </div>

              <div className="flex items-center justify-end pr-2 font-medium text-[#94A3B8]">
                Gerçek: STEGO
              </div>
              <div className="forensic-well rounded-xl p-4">
                <div className="font-mono text-xl font-bold text-[#F1F5F3]">10</div>
                <div className="mt-0.5 text-[10px] text-[#94A3B8]">Yanlış RAW (FN)</div>
              </div>
              <div className="rounded-xl border border-lime-400/40 bg-lime-400/10 p-4">
                <div className="font-mono text-xl font-bold text-[#A3E635]">1.718</div>
                <div className="mt-0.5 text-[10px] text-[#94A3B8]">Doğru STEGO (TP)</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* EXP5 Section */}
      <div className="space-y-6 border-t border-[#1F2C30] pt-6">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#F1F5F3]">
            EXP5 – 4 Sınıflı Yöntem Sınıflandırması
          </h2>
          <p className="mt-1 text-sm text-[#94A3B8]">
            Exp5SRMStegNet mimarisi, tarafsız <span className="font-mono text-cyan-300">val_eval</span> doğrulama ve kilitli <span className="font-mono text-emerald-300">split=test</span> bağımsız nihai test sonuçları.
          </p>
        </div>

        {/* Clean Final Test Completed Info Banner */}
        <div className="flex items-start gap-2.5 rounded-xl border border-cyan-500/35 bg-cyan-500/10 px-4 py-3 text-xs text-cyan-100">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
          <span>
            EXP5 bağımsız nihai test değerlendirmesi (<span className="font-mono">split=test</span>, <span className="font-mono">n = 1.872</span> görüntü, <span className="font-mono">49.062</span> yama) tamamlanmıştır. Test kümesi daha önce eğitimde, doğrulamada veya checkpoint seçiminde kesinlikle kullanılmamıştır.
          </span>
        </div>

        {/* A) Validation (val_eval) & B) Bağımsız Nihai Test (split=test) */}
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
          {/* A) Validation (val_eval) */}
          <div className="forensic-card min-w-0 rounded-2xl p-5 xl:col-span-5">
            <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3">
              <div>
                <h3 className="text-sm font-bold text-[#F1F5F3]">A) Validation (val_eval)</h3>
                <p className="mt-0.5 text-[11px] text-[#64748B]">Eğitim dışı tarafsız doğrulama kümesi</p>
              </div>
              <span className="rounded-md border border-cyan-400/30 bg-cyan-400/10 px-2 py-0.5 font-mono text-[10px] text-cyan-300">
                n = 1.248
              </span>
            </div>
            <div className="mt-4 grid grid-cols-2 gap-2.5">
              {EXP5_VAL_EVAL_METRICS.map((m) => (
                <div key={m.label} className="forensic-well rounded-xl p-3">
                  <div className="text-[11px] text-[#94A3B8]">{m.label}</div>
                  <div className="mt-1 font-mono text-lg font-bold tabular-nums text-cyan-300">
                    {m.value}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* B) Bağımsız Nihai Test (split=test) */}
          <div className="forensic-card min-w-0 rounded-2xl border-emerald-500/30 p-5 xl:col-span-7">
            <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3">
              <div>
                <h3 className="text-sm font-bold text-[#F1F5F3]">B) Bağımsız Nihai Test (split=test)</h3>
                <p className="mt-0.5 text-[11px] text-[#64748B]">Kilitli test kümesi ilk ve nihai değerlendirmesi</p>
              </div>
              <span className="rounded-md border border-emerald-500/35 bg-emerald-500/10 px-2 py-0.5 font-mono text-[10px] text-emerald-300">
                n = 1.872
              </span>
            </div>
            <div className="mt-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-4">
              {EXP5_FINAL_TEST_METRICS.map((m) => (
                <div key={m.label} className="forensic-well rounded-xl p-3">
                  <div className="text-[11px] text-[#94A3B8]">{m.label}</div>
                  <div
                    className={`mt-1 font-mono text-base font-bold tabular-nums sm:text-lg ${
                      m.highlight ? 'text-emerald-300' : 'text-[#F1F5F3]'
                    }`}
                  >
                    {m.value}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* 2. Sınıf Bazlı Test Sonuçları & 3. 4x4 Confusion Matrix */}
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
          {/* Sınıf Bazlı Tablo */}
          <div className="forensic-card min-w-0 rounded-2xl p-5 xl:col-span-6">
            <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3">
              <div className="flex items-center gap-2">
                <Layers className="h-4 w-4 text-emerald-400" />
                <h3 className="text-sm font-bold text-[#F1F5F3]">Sınıf Bazlı Test Sonuçları</h3>
              </div>
              <span className="font-mono text-[11px] text-[#64748B]">split=test</span>
            </div>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-[#1F2C30] text-[11px] uppercase tracking-wider text-[#64748B]">
                    <th className="pb-2.5 font-semibold">Sınıf</th>
                    <th className="pb-2.5 font-semibold">Precision</th>
                    <th className="pb-2.5 font-semibold">Recall</th>
                    <th className="pb-2.5 font-semibold">F1</th>
                    <th className="pb-2.5 text-right font-semibold">Doğru / Toplam</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1C272B]">
                  {EXP5_PER_CLASS_TEST.map((row) => (
                    <tr key={row.cls} className="hover:bg-[#192326]/60">
                      <td className="py-3">
                        <PredictionBadge label={row.cls} />
                      </td>
                      <td className="py-3 font-mono tabular-nums text-[#F1F5F3]">{row.precision}</td>
                      <td className="py-3 font-mono tabular-nums text-[#F1F5F3]">{row.recall}</td>
                      <td className="py-3 font-mono tabular-nums font-semibold text-emerald-300">{row.f1}</td>
                      <td className="py-3 text-right font-mono tabular-nums text-[#94A3B8]">{row.ratio}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* 4x4 Confusion Matrix */}
          <div className="forensic-card min-w-0 rounded-2xl p-5 xl:col-span-6">
            <div className="flex items-center justify-between border-b border-[#1F2C30] pb-3">
              <div className="flex items-center gap-2">
                <Cpu className="h-4 w-4 text-cyan-400" />
                <h3 className="text-sm font-bold text-[#F1F5F3]">Confusion Matrix (EXP5 Nihai Test)</h3>
              </div>
              <span className="font-mono text-[11px] text-[#64748B]">RAW · LSB · BPCS · PVD</span>
            </div>

            <div className="mt-4 overflow-x-auto">
              <div className="grid min-w-[320px] grid-cols-5 gap-1.5 text-center text-xs">
                <div className="flex items-center justify-center text-[10px] font-medium text-[#64748B]">
                  Gerçek \ Tahmin
                </div>
                {EXP5_CM_LABELS.map((col) => (
                  <div key={col} className="py-1.5 font-mono text-[11px] font-semibold text-[#94A3B8]">
                    {col}
                  </div>
                ))}

                {EXP5_CM_MATRIX.map((rowVals, rIdx) => (
                  <React.Fragment key={EXP5_CM_LABELS[rIdx]}>
                    <div className="flex items-center justify-end pr-2 font-mono text-[11px] font-semibold text-[#94A3B8]">
                      {EXP5_CM_LABELS[rIdx]}
                    </div>
                    {rowVals.map((val, cIdx) => {
                      const isDiag = rIdx === cIdx;
                      const hasErr = !isDiag && val > 0;
                      return (
                        <div
                          key={`${rIdx}-${cIdx}`}
                          className={`flex flex-col items-center justify-center rounded-xl border py-3 ${
                            isDiag
                              ? 'border-emerald-500/40 bg-emerald-500/15 text-emerald-300'
                              : hasErr
                                ? 'border-amber-500/40 bg-amber-500/10 text-amber-300'
                                : 'border-[#1C272B] bg-[#0E1315] text-[#64748B]'
                          }`}
                        >
                          <span className="font-mono text-base font-bold tabular-nums">{val}</span>
                        </div>
                      );
                    })}
                  </React.Fragment>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* EXP5 Mimari Özeti */}
        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center gap-2 border-b border-[#1F2C30] pb-3">
            <Layers className="h-4 w-4 text-cyan-400" />
            <h3 className="text-sm font-bold text-[#F1F5F3]">EXP5 Mimari ve Çıkarım Özeti</h3>
          </div>
          <dl className="mt-4 space-y-3 text-xs">
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">Mimari</dt>
              <dd className="font-mono text-[#F1F5F3]">Exp5SRMStegNet (Epoch 19 · 338.882 param.)</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">SRM Ön Filtre</dt>
              <dd className="font-mono text-[#F1F5F3]">groups3 (30×3 sabit 5×5 SRM + TLU T=3.0)</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">Patch Çıkarımı</dt>
              <dd className="font-mono text-[#F1F5F3]">64×64 (stride64_edge, resize/interpolasyon yok)</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 border-b border-[#1C272B] pb-2.5 sm:flex-row">
              <dt className="text-[#94A3B8]">MIL Pooling</dt>
              <dd className="font-mono text-[#F1F5F3]">Norm-LSE (tau=1.0) · Softmax 4 sınıf skoru</dd>
            </div>
            <div className="flex flex-col justify-between gap-1 sm:flex-row">
              <dt className="text-[#94A3B8]">Sınıflar</dt>
              <dd className="font-mono text-cyan-300">RAW, LSB, BPCS, PVD</dd>
            </div>
          </dl>
        </div>
      </div>
    </div>
  );
};
