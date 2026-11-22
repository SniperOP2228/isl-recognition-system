import React from 'react';
import { CheckCircle2, AlertTriangle, Hand, Clock, PlusCircle } from 'lucide-react';
import ConfidenceIndicator from './ConfidenceIndicator';

export default function PredictionCard({ prediction, onAppendToSentence }) {
  const sign = prediction?.predicted_sign || 'IDLE';
  const confidence = prediction?.confidence || 0.0;
  const status = prediction?.status || 'idle';
  const latency = prediction?.latency_ms;

  // Status badge styling
  const getStatusBadge = () => {
    switch (status) {
      case 'recognized':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Recognized</span>
          </span>
        );
      case 'buffering':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-sky-500/10 text-sky-400 border border-sky-500/30 animate-pulse">
            <span>Buffering Video...</span>
          </span>
        );
      case 'stabilizing':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/30">
            <span>Tracking Motion...</span>
          </span>
        );
      case 'uncertain':
      case 'low_confidence':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Low Confidence</span>
          </span>
        );
      case 'no_hands':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-slate-500/10 text-slate-400 border border-slate-500/30">
            <Hand className="w-3.5 h-3.5" />
            <span>No Hands Detected</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-sky-500/10 text-sky-400 border border-sky-500/30">
            <span>Standby</span>
          </span>
        );
    }
  };

  return (
    <div className="bg-slate-800/80 backdrop-blur border border-slate-700/80 rounded-2xl p-5 shadow-xl flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-4">
          <span className="text-xs uppercase font-bold tracking-wider text-slate-400">
            Active Prediction
          </span>
          {getStatusBadge()}
        </div>

        {/* Predicted Sign Display */}
        <div className="text-center py-6 px-4 bg-slate-900/60 rounded-xl border border-slate-700/40 mb-4">
          <div className="text-3xl sm:text-4xl font-extrabold tracking-wide text-white drop-shadow">
            {(() => {
              if (!sign || sign === 'NO_HANDS' || sign === 'IDLE') return '—';
              if (sign.startsWith('LETTER_')) return `${sign.replace('LETTER_', '')} (Alphabet)`;
              if (sign.startsWith('NUM_')) return `${sign.replace('NUM_', '')} (Number)`;
              return sign;
            })()}
          </div>
          <div className="text-xs text-slate-400 mt-2">
            {sign !== 'NO_HANDS' && sign !== 'IDLE'
              ? 'Indian Sign Language Class'
              : 'Show hands clearly to the camera'}
          </div>
        </div>

        {/* Confidence score */}
        <div className="mb-4">
          <ConfidenceIndicator confidence={confidence} />
        </div>
      </div>

      {/* Footer controls: Latency and Append */}
      <div className="flex items-center justify-between pt-3 border-t border-slate-700/60 text-xs text-slate-400">
        <div className="flex items-center space-x-1">
          <Clock className="w-3.5 h-3.5 text-slate-500" />
          <span>Inference: {latency ? `${latency}ms` : '--'}</span>
        </div>

        {sign && sign !== 'NO_HANDS' && sign !== 'IDLE' && (
          <button
            onClick={() => onAppendToSentence && onAppendToSentence(sign)}
            className="flex items-center space-x-1 px-3 py-1 bg-sky-600 hover:bg-sky-500 text-white rounded-lg transition-colors font-medium text-xs shadow-sm shadow-sky-600/30"
          >
            <PlusCircle className="w-3.5 h-3.5" />
            <span>Add Word</span>
          </button>
        )}
      </div>
    </div>
  );
}
