import React from 'react';
import { AlertCircle, CheckCircle2, Cpu, Layers } from 'lucide-react';

const TEST_METRICS = [
  { label: 'Accuracy', value: '%99.41', sub: '1.861 / 1.872 doğru' },
  { label: 'ROC-AUC', value: '%99.947', sub: '0.999470' },
  { label: 'Balanced Accuracy', value: '%99.36', sub: 'RAW %99.31 · STEGO %99.42' },
  { label: 'Macro F1', value: '%97.99', sub: 'Dengesiz sınıf (1:12) ort.' },
];

const EXP5_VAL_EVAL_METRICS = [
  { label: 'Accuracy (val_eval)', value: '%99.04', sub: '0.990385 (n = 1.248)' },
  { label: 'Balanced Accuracy', value: '%99.02', sub: '0.990234 (4 sınıf ort.)' },
  { label: 'Macro F1', value: '%98.74', sub: '0.987383 (RAW/LSB/BPCS/PVD)' },
  { label: 'OvR Macro ROC-AUC', value: '%99.90', sub: '0.999041' },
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

      {/* Explicit Final Test Badge */}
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

      {/* Architecture + Confusion Matrix */}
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

        {/* Confusion Matrix */}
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
      <div className="space-y-5 border-t border-[#1F2C30] pt-6">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-[#F1F5F3]">
            EXP5 – 4 Sınıflı Yöntem Sınıflandırması
          </h2>
          <p className="mt-1 text-sm text-[#94A3B8]">
            Exp5SRMStegNet mimarisi ve tarafsız doğrulama (<span className="font-mono text-cyan-300">val_eval</span>) sonuçları.
          </p>
        </div>

        <div className="flex items-start gap-2.5 rounded-xl border border-amber-500/35 bg-amber-500/10 px-4 py-3 text-xs text-amber-200">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
          <span>
            Aşağıdaki EXP5 metrikleri eğitim dışı bırakılan tarafsız <strong>val_eval doğrulama</strong> kümesine (<span className="font-mono">n = 1.248</span> görüntü: 96 RAW, 384 LSB, 384 BPCS, 384 PVD, Checkpoint Epoch 19) aittir. <strong>Nihai bağımsız test kümesi sonucu henüz bulunmamaktadır</strong> ve bu değerler tekil görseller için garanti değildir.
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4 lg:grid-cols-4">
          {EXP5_VAL_EVAL_METRICS.map((m) => (
            <div
              key={m.label}
              className="forensic-card rounded-2xl p-4 sm:p-5"
            >
              <div className="text-xs text-[#94A3B8]">{m.label}</div>
              <div className="mt-1.5 font-mono text-2xl font-bold text-cyan-300 sm:mt-2">{m.value}</div>
              <div className="mt-1 text-xs text-[#64748B]">{m.sub}</div>
            </div>
          ))}
        </div>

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
