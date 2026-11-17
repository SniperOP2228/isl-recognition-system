import React, { useState } from 'react';
import { Delete, Trash2, Edit3, Plus, Sparkles } from 'lucide-react';

export default function TextOutput({
  tokens = [],
  sentence = '',
  onRemoveLastToken,
  onClearAll,
  onAddManualToken,
}) {
  const [manualWord, setManualWord] = useState('');

  const handleManualSubmit = (e) => {
    e.preventDefault();
    if (manualWord.trim()) {
      onAddManualToken(manualWord.trim().toUpperCase());
      setManualWord('');
    }
  };

  return (
    <div className="bg-slate-800/80 backdrop-blur border border-slate-700/80 rounded-2xl p-5 shadow-xl">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-4 h-4 text-sky-400" />
          <span className="text-xs uppercase font-bold tracking-wider text-slate-400">
            Constructed Sentence
          </span>
        </div>

        {/* Action Controls */}
        <div className="flex items-center space-x-2">
          <button
            onClick={onRemoveLastToken}
            disabled={tokens.length === 0}
            title="Delete last word"
            className="flex items-center space-x-1 px-2.5 py-1 text-xs font-medium rounded-lg bg-slate-700/70 hover:bg-slate-700 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            <Delete className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Delete Word</span>
          </button>
          <button
            onClick={onClearAll}
            disabled={tokens.length === 0}
            title="Clear all"
            className="flex items-center space-x-1 px-2.5 py-1 text-xs font-medium rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/20 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Clear</span>
          </button>
        </div>
      </div>

      {/* Main Sentence Text Area */}
      <div className="min-h-[72px] p-4 bg-slate-900/80 rounded-xl border border-slate-700/50 mb-4 flex items-center">
        {sentence ? (
          <p className="text-xl sm:text-2xl font-medium text-slate-100 tracking-wide select-all">
            {sentence}
          </p>
        ) : (
          <p className="text-sm text-slate-500 italic">
            Recognized signs will accumulate here into a coherent statement...
          </p>
        )}
      </div>

      {/* Recognized Token Chips */}
      {tokens.length > 0 && (
        <div className="mb-4">
          <span className="text-xs text-slate-400 block mb-1.5 font-medium">Sign Sequence:</span>
          <div className="flex flex-wrap gap-1.5">
            {tokens.map((token, idx) => (
              <span
                key={idx}
                className="px-2.5 py-1 rounded-md text-xs font-semibold bg-sky-500/15 text-sky-300 border border-sky-500/30 flex items-center space-x-1"
              >
                <span>{token}</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Manual Word Correction Form */}
      <form onSubmit={handleManualSubmit} className="flex items-center space-x-2 pt-2 border-t border-slate-700/60">
        <div className="relative flex-1">
          <input
            type="text"
            value={manualWord}
            onChange={(e) => setManualWord(e.target.value)}
            placeholder="Type word or punctuation (?, .)..."
            className="w-full bg-slate-900/70 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-sky-500"
          />
        </div>
        <button
          type="submit"
          className="flex items-center space-x-1 px-3 py-1.5 bg-slate-700 hover:bg-slate-600 text-white text-xs font-medium rounded-lg transition-colors"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Insert</span>
        </button>
      </form>
    </div>
  );
}
