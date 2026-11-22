import React from 'react';
import { Activity, ShieldCheck, Heart } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export default function Footer() {
  const { theme } = useTheme();

  return (
    <footer className="mt-20 border-t border-white/10 bg-slate-950/70 backdrop-blur-xl py-8 text-xs text-slate-400">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-center sm:text-left">
        <div className="flex items-center space-x-3">
          <div className={`w-8 h-8 rounded-xl bg-gradient-to-tr ${theme.gradientBtn} flex items-center justify-center text-white shadow-md`}>
            <Activity className="w-4 h-4" />
          </div>
          <div>
            <span className="font-bold text-slate-200 block text-sm">
              Real-Time Indian Sign Language & Speech Platform
            </span>
            <p className="text-[11px] text-slate-400">
              Computer Vision & Deep Temporal Sequence Classification
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-center gap-2 text-[11px] text-slate-400">
          <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-white/5">54 ISL Classes</span>
          <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-white/5">PyTorch BiLSTM</span>
          <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-white/5">MediaPipe Holistic</span>
          <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-white/5">FastAPI Async Engine</span>
        </div>
      </div>
    </footer>
  );
}
