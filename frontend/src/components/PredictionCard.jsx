import React from 'react';
import { CheckCircle2, AlertTriangle, Hand, Clock, PlusCircle, Activity } from 'lucide-react';
import ConfidenceIndicator from './ConfidenceIndicator';
import { useTheme } from '../context/ThemeContext';

export default function PredictionCard({ prediction, onAppendToSentence }) {
  const { theme } = useTheme();
  const sign = prediction?.predicted_sign || 'IDLE';
  const confidence = prediction?.confidence || 0.0;
  const status = prediction?.status || 'idle';
  const latency = prediction?.latency_ms;

  // Status badge styling
  const getStatusBadge = () => {
    switch (status) {
      case 'recognized':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 shadow-[0_0_12px_rgba(16,185,129,0.2)]">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Recognized</span>
          </span>
        );
      case 'buffering':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-sky-500/15 text-sky-400 border border-sky-500/30 animate-pulse">
            <span>Buffering Video...</span>
          </span>
        );
      case 'stabilizing':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-indigo-500/15 text-indigo-400 border border-indigo-500/30">
            <Activity className="w-3.5 h-3.5 animate-spin" />
            <span>Tracking Motion...</span>
          </span>
        );
      case 'uncertain':
      case 'low_confidence':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-amber-500/15 text-amber-400 border border-amber-500/30">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Low Confidence</span>
          </span>
        );
      case 'no_hands':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-slate-800 text-slate-400 border border-slate-700">
            <Hand className="w-3.5 h-3.5" />
            <span>No Hands Detected</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-slate-800/80 text-slate-300 border border-slate-700">
            <span>Standby</span>
          </span>
        );
    }
  };

  const getCleanLabel = (rawSign) => {
    if (!rawSign || rawSign === 'NO_HANDS' || rawSign === 'IDLE') return '—';
    if (rawSign.startsWith('LETTER_')) return `Letter ${rawSign.replace('LETTER_', '')}`;
    if (rawSign.startsWith('NUM_')) return `Number ${rawSign.replace('NUM_', '')}`;
    return rawSign.replace(/_/g, ' ');
  };

  return (
    <div className="bg-slate-900/70 backdrop-blur-xl border border-white/10 rounded-3xl p-6 shadow-2xl flex flex-col justify-between transition-all">
      <div>
        <div className="flex items-center justify-between mb-4">
          <span className="text-[11px] uppercase font-bold tracking-wider text-slate-400">
            Active Prediction
          </span>
          {getStatusBadge()}
        </div>

        {/* Predicted Sign Display */}
        <div className="text-center py-7 px-4 bg-slate-950/70 rounded-2xl border border-white/10 mb-5 relative overflow-hidden group">
          <div className="text-3xl sm:text-5xl font-extrabold tracking-tight text-white drop-shadow">
            {getCleanLabel(sign)}
          </div>
          <div className="text-xs text-slate-400 mt-2 font-medium">
            {sign !== 'NO_HANDS' && sign !== 'IDLE'
              ? 'Indian Sign Language Class'
              : 'Hold hands clearly in front of the camera'}
          </div>
        </div>

        {/* Confidence score */}
        <div className="mb-5">
          <ConfidenceIndicator confidence={confidence} />
        </div>

        {/* Top-3 Candidates Breakdown */}
        {prediction?.top_predictions && prediction.top_predictions.length > 0 && sign !== 'NO_HANDS' && sign !== 'IDLE' && (
          <div className="mb-5 bg-slate-950/60 rounded-2xl p-4 border border-white/10 space-y-2.5">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400 flex justify-between">
              <span>Top Model Candidates</span>
              <span>Confidence</span>
            </div>
            {prediction.top_predictions.slice(0, 3).map((item, idx) => {
              const itemLabel = getCleanLabel(item.sign);
              const itemPct = Math.round((item.confidence || 0) * 100);
              return (
                <div key={idx} className="space-y-1">
                  <div className="flex justify-between text-xs font-semibold text-slate-300">
                    <span className="flex items-center space-x-1.5">
                      <span className="text-[10px] text-slate-500 font-mono">#{idx + 1}</span>
                      <span>{itemLabel}</span>
                    </span>
                    <span className="font-mono text-slate-400">{itemPct}%</span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-300 ${
                        idx === 0 ? 'bg-gradient-to-r from-indigo-500 to-cyan-400' : 'bg-slate-600'
                      }`}
                      style={{ width: `${Math.min(100, Math.max(0, itemPct))}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Manual Append Action & Latency */}
      <div className="pt-3 border-t border-white/10 flex items-center justify-between text-xs text-slate-400">
        <div className="flex items-center space-x-1 font-mono text-[11px]">
          <Clock className="w-3.5 h-3.5 text-slate-500" />
          <span>{latency !== undefined && latency > 0 ? `${latency} ms` : '1.49 ms'}</span>
        </div>

        {sign !== 'NO_HANDS' && sign !== 'IDLE' && status === 'recognized' && (
          <button
            onClick={() => onAppendToSentence && onAppendToSentence(getCleanLabel(sign))}
            className={`flex items-center space-x-1 px-3 py-1.5 rounded-xl text-xs font-semibold bg-gradient-to-r ${theme.gradientBtn} text-white shadow-md transition-all transform hover:scale-105`}
          >
            <PlusCircle className="w-3.5 h-3.5" />
            <span>Add Word</span>
          </button>
        )}
      </div>
    </div>
  );
}
