import React from 'react';
import { AnalysisMode, PredictionLabel } from '../services/historyDb';

const PREDICTION_STYLES: Record<PredictionLabel, string> = {
  RAW: 'border-emerald-500/35 bg-emerald-500/10 text-emerald-300',
  STEGO: 'border-lime-400/40 bg-lime-400/10 text-lime-300',
  LSB: 'border-cyan-400/40 bg-cyan-400/10 text-cyan-300',
  BPCS: 'border-amber-400/40 bg-amber-400/10 text-amber-300',
  PVD: 'border-indigo-400/40 bg-indigo-400/10 text-indigo-300',
};

const PREDICTION_DOTS: Record<PredictionLabel, string> = {
  RAW: 'bg-emerald-400',
  STEGO: 'bg-lime-400',
  LSB: 'bg-cyan-400',
  BPCS: 'bg-amber-400',
  PVD: 'bg-indigo-400',
};

export const PredictionBadge: React.FC<{ label: PredictionLabel; size?: 'sm' | 'md' }> = ({
  label,
  size = 'sm',
}) => (
  <span
    className={`inline-flex items-center gap-1.5 rounded-md border font-mono font-semibold ${
      size === 'md' ? 'px-2.5 py-1 text-xs' : 'px-2 py-0.5 text-[11px]'
    } ${PREDICTION_STYLES[label]}`}
  >
    <span className={`h-1.5 w-1.5 rounded-full ${PREDICTION_DOTS[label]}`} />
    {label}
  </span>
);

export const ModeBadge: React.FC<{ mode: AnalysisMode }> = ({ mode }) => (
  <span
    className={`inline-flex items-center rounded-md border px-2 py-0.5 font-mono text-[10px] font-medium ${
      mode === 'exp5'
        ? 'border-cyan-500/30 bg-cyan-500/10 text-cyan-300'
        : 'border-lime-400/30 bg-lime-400/10 text-lime-300'
    }`}
  >
    {mode === 'exp5' ? 'EXP5 · 4-Cls' : 'EXP3-v4 · 2-Cls'}
  </span>
);
