import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  ScanSearch,
  History,
  FileText,
  Cpu,
  Info,
  X,
  Shield,
} from 'lucide-react';
import { MiaForensicsLogo } from './MiaForensicsLogo';

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/analyze', label: 'Görsel Analizi', icon: ScanSearch },
  { to: '/history', label: 'Analiz Geçmişi', icon: History },
  { to: '/reporting', label: 'Raporlama', icon: FileText },
  { to: '/model', label: 'Model Bilgileri', icon: Cpu },
  { to: '/about', label: 'Hakkında', icon: Info },
];

export const Sidebar: React.FC<SidebarProps> = ({ open, onClose }) => {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/70 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 shrink-0 flex-col border-r border-[#1E292D] bg-[#0F1416]/95 backdrop-blur-md transition-transform duration-200 lg:static lg:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div className="flex items-center justify-between border-b border-[#1E292D] px-5 py-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-lime-400/30 bg-gradient-to-br from-[#192326] to-[#0E1315] shadow-glowLime">
              <MiaForensicsLogo className="h-6 w-6" />
            </div>
            <div>
              <div className="flex items-center gap-1.5 text-sm font-bold tracking-wide text-[#F1F5F3]">
                <span>MiaForensics</span>
              </div>
              <div className="flex items-center gap-1 text-[10px] font-medium uppercase tracking-wider text-cyan-400/80">
                <Shield className="h-2.5 w-2.5" />
                <span>AI Steganaliz</span>
              </div>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-[#94A3B8] hover:bg-[#192326] hover:text-[#F1F5F3] lg:hidden"
            aria-label="Menüyü kapat"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation */}
        <div className="px-4 pt-5 pb-2 text-[10px] font-semibold uppercase tracking-widest text-[#64748B]">
          İnceleme Konsolu
        </div>
        <nav className="flex-1 space-y-1 px-3">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={onClose}
              className={({ isActive }) =>
                `group relative flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all ${
                  isActive
                    ? 'border border-lime-400/30 bg-gradient-to-r from-lime-400/12 via-emerald-500/5 to-transparent text-[#F1F5F3] shadow-[inset_2px_0_0_#A3E635]'
                    : 'border border-transparent text-[#94A3B8] hover:border-[#1F2C30] hover:bg-[#141B1E] hover:text-[#F1F5F3]'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <Icon
                    className={`h-4 w-4 shrink-0 transition-colors ${
                      isActive ? 'text-[#A3E635]' : 'text-[#64748B] group-hover:text-cyan-400'
                    }`}
                  />
                  <span>{label}</span>
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* Dual Engine Footer */}
        <div className="border-t border-[#1E292D] p-4">
          <div className="forensic-well rounded-xl p-3">
            <div className="text-[10px] font-semibold uppercase tracking-wider text-[#64748B]">
              Aktif Çıkarım Motorları
            </div>
            <div className="mt-2 space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-mono text-[#94A3B8]">EXP3-v4</span>
                <span className="rounded border border-lime-400/30 bg-lime-400/10 px-1.5 py-0.5 font-mono text-[10px] text-lime-300">
                  RAW / STEGO
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="font-mono text-[#94A3B8]">EXP5</span>
                <span className="rounded border border-cyan-400/30 bg-cyan-400/10 px-1.5 py-0.5 font-mono text-[10px] text-cyan-300">
                  4-Class MIL
                </span>
              </div>
            </div>
            <div className="mt-2 border-t border-[#1C272B] pt-2 font-mono text-[10px] text-[#64748B]">
              SRM 30×3 · Norm-LSE · 64×64
            </div>
          </div>
        </div>
      </aside>
    </>
  );
};
