import React from 'react';

export default function ConfidenceIndicator({ confidence = 0 }) {
  const percent = Math.round(confidence * 100);

  // Dynamic color coding
  let barColor = 'bg-rose-500';
  let textColor = 'text-rose-400';
  if (percent >= 80) {
    barColor = 'bg-emerald-500';
    textColor = 'text-emerald-400';
  } else if (percent >= 60) {
    barColor = 'bg-amber-500';
    textColor = 'text-amber-400';
  }

  return (
    <div className="w-full">
      <div className="flex justify-between items-center mb-1 text-xs">
        <span className="text-slate-400">Confidence Score</span>
        <span className={`font-mono font-bold ${textColor}`}>{percent}%</span>
      </div>
      <div className="w-full h-2.5 bg-slate-800 rounded-full overflow-hidden border border-slate-700/60">
        <div
          className={`h-full transition-all duration-300 ease-out rounded-full ${barColor}`}
          style={{ width: `${Math.min(100, Math.max(0, percent))}%` }}
        />
      </div>
    </div>
  );
}
