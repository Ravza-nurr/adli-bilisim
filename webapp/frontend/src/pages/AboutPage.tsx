import React from 'react';
import { Cpu, ShieldCheck } from 'lucide-react';
import { MiaPawIcon } from '../components/MiaPawIcon';

export const AboutPage: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="border-b border-[#1F2C30] pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-[#F1F5F3]">Hakkında</h1>
        <p className="mt-1 text-sm text-[#94A3B8]">
          Adli Bilişim Steganaliz Web Uygulaması ve çift motorlu sistem mimarisi hakkında bilgiler.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center gap-2 text-sm font-bold text-[#F1F5F3]">
            <ShieldCheck className="h-4 w-4 text-emerald-400" />
            <h2>Projenin Amacı</h2>
          </div>
          <p className="mt-3 text-xs leading-relaxed text-[#94A3B8]">
            MiaForensics, dijital görüntülerde LSB, PVD ve BPCS gibi steganografik yöntemlerle gizlenmiş veri izlerini tespit etmek ve sınıflandırmak için geliştirilmiş Adli Bilişim steganaliz platformudur. Çoklu Örneklemeli Öğrenme (MIL) ve sabit 30×3 SRM yüksek geçirgen filtreler sayesinde görüntüleri yeniden boyutlandırmadan piksel düzeyindeki kalıntıları inceler.
          </p>
        </div>

        <div className="forensic-card rounded-2xl p-5">
          <div className="flex items-center gap-2 text-sm font-bold text-[#F1F5F3]">
            <Cpu className="h-4 w-4 text-cyan-400" />
            <h2>Kullanılan Teknolojiler</h2>
          </div>
          <ul className="mt-3 space-y-2 text-xs text-[#94A3B8]">
            <li>
              <span className="font-semibold text-[#F1F5F3]">Model &amp; Çıkarım:</span> PyTorch · SRMStegNet (EXP3-v4) · Exp5SRMStegNet (EXP5) · Norm-LSE MIL
            </li>
            <li>
              <span className="font-semibold text-[#F1F5F3]">Backend API:</span> Python · FastAPI · Uvicorn · Pillow
            </li>
            <li>
              <span className="font-semibold text-[#F1F5F3]">Frontend Arayüz:</span> React · TypeScript · Vite · Tailwind CSS · React Router
            </li>
            <li>
              <span className="font-semibold text-[#F1F5F3]">Yerel Depolama &amp; Raporlama:</span> IndexedDB yerel analiz geçmişi ve jsPDF A4 adli raporlama
            </li>
          </ul>
        </div>
      </div>

      {/* Mia's Paw Detail */}
      <div className="forensic-card flex items-center gap-4 rounded-2xl p-5">
        <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border border-lime-400/30 bg-[#0E1315] text-[#A3E635] shadow-glowLime">
          <MiaPawIcon className="h-6 w-6" />
        </div>
        <div>
          <h2 className="text-sm font-bold text-[#F1F5F3]">Mia&apos;nın Pati İzi Detayı</h2>
          <p className="mt-1 text-xs leading-relaxed text-[#94A3B8]">
            Uygulama logosunda ve panel köşesinde yer alan zarif pati izi motifi, projenin imza sembolü olan Mia&apos;ya ait sade bir tasarım dokunuşudur.
          </p>
        </div>
      </div>
    </div>
  );
};
