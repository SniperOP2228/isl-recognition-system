import React from 'react';

export default function ConfidenceIndicator({ confidence = 0 }) {
  const percent = Math.round(confidence * 100);

  // Dynamic color coding with gradients
  let barGradient = 'from-rose-500 to-red-600';
  let textColor = 'text-rose-400';
  let glowColor = 'shadow-[0_0_10px_rgba(244,63,94,0.3)]';

  if (percent >= 80) {
    barGradient = 'from-emerald-400 to-teal-500';
    textColor = 'text-emerald-400';
    glowColor = 'shadow-[0_0_10px_rgba(16,185,129,0.3)]';
  } else if (percent >= 60) {
    barGradient = 'from-amber-400 to-orange-500';
    textColor = 'text-amber-400';
    glowColor = 'shadow-[0_0_10px_rgba(245,158,11,0.3)]';
  }

  return (
    <div className="w-full space-y-1.5">
      <div className="flex justify-between items-center text-xs">
        <span className="text-slate-400 font-medium">Confidence Score</span>
        <span className={`font-mono font-extrabold ${textColor}`}>{percent}%</span>
      </div>
      <div className="w-full h-2 bg-slate-950/80 rounded-full overflow-hidden border border-white/10 p-0.5">
        <div
          className={`h-full transition-all duration-300 ease-out rounded-full bg-gradient-to-r ${barGradient} ${glowColor}`}
          style={{ width: `${Math.min(100, Math.max(0, percent))}%` }}
        />
      </div>
    </div>
  );
}
