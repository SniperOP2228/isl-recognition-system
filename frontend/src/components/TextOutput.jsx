import React, { useState } from 'react';
import { Delete, Trash2, Edit3, Plus, Sparkles, Copy, Check } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export default function TextOutput({
  tokens = [],
  sentence = '',
  onRemoveLastToken,
  onClearAll,
  onAddManualToken,
}) {
  const { theme } = useTheme();
  const [manualWord, setManualWord] = useState('');
  const [copied, setCopied] = useState(false);

  const handleManualSubmit = (e) => {
    e.preventDefault();
    if (manualWord.trim()) {
      onAddManualToken(manualWord.trim().toUpperCase());
      setManualWord('');
    }
  };

  const handleCopy = () => {
    if (sentence) {
      navigator.clipboard.writeText(sentence);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="bg-slate-900/70 backdrop-blur-xl border border-white/10 rounded-3xl p-6 shadow-2xl space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-4 h-4 text-indigo-400" />
          <span className="text-[11px] uppercase font-bold tracking-wider text-slate-400">
            Constructed Sentence
          </span>
        </div>

        {/* Action Controls */}
        <div className="flex items-center space-x-2">
          <button
            onClick={handleCopy}
            disabled={!sentence}
            title="Copy sentence to clipboard"
            className="flex items-center space-x-1 px-3 py-1.5 text-xs font-semibold rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed border border-white/5 transition-all"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
            <span className="hidden sm:inline">{copied ? 'Copied' : 'Copy'}</span>
          </button>
          <button
            onClick={onRemoveLastToken}
            disabled={tokens.length === 0}
            title="Delete last word"
            className="flex items-center space-x-1 px-3 py-1.5 text-xs font-semibold rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed border border-white/5 transition-all"
          >
            <Delete className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Undo Word</span>
          </button>
          <button
            onClick={onClearAll}
            disabled={tokens.length === 0}
            title="Clear all"
            className="flex items-center space-x-1 px-3 py-1.5 text-xs font-semibold rounded-xl bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/25 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Clear</span>
          </button>
        </div>
      </div>

      {/* Main Sentence Text Area */}
      <div className="min-h-[80px] p-5 bg-slate-950/70 rounded-2xl border border-white/10 flex items-center shadow-inner">
        {sentence ? (
          <p className="text-xl sm:text-2xl font-semibold text-white tracking-wide select-all leading-relaxed">
            {sentence}
          </p>
        ) : (
          <div className="flex items-center space-x-2 text-slate-500 text-sm italic">
            <span className="w-2 h-4 bg-indigo-500/60 animate-pulse rounded-sm" />
            <span>Recognized gestures will assemble here continuously...</span>
          </div>
        )}
      </div>

      {/* Recognized Token Chips */}
      {tokens.length > 0 && (
        <div className="space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block">
            Gesture Sequence ({tokens.length})
          </span>
          <div className="flex flex-wrap gap-2">
            {tokens.map((token, idx) => (
              <span
                key={idx}
                className={`px-3 py-1 rounded-xl text-xs font-bold border ${theme.badge} shadow-sm flex items-center space-x-1.5`}
              >
                <span>{token}</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Manual Word / Punctuation Insertion Form */}
      <form onSubmit={handleManualSubmit} className="pt-2 flex items-center space-x-2">
        <input
          type="text"
          value={manualWord}
          onChange={(e) => setManualWord(e.target.value)}
          placeholder="Type a word or letter to insert manually..."
          className="flex-1 px-4 py-2 bg-slate-950/80 border border-white/10 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors"
        />
        <button
          type="submit"
          disabled={!manualWord.trim()}
          className={`flex items-center space-x-1 px-4 py-2 bg-gradient-to-r ${theme.gradientBtn} text-white font-semibold rounded-xl text-xs shadow-md transition-all disabled:opacity-40 disabled:cursor-not-allowed`}
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Insert</span>
        </button>
      </form>
    </div>
  );
}
