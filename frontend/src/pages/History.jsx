import React from 'react';
import HistoryTable from '../components/HistoryTable';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

export default function HistoryPage({ history = [], onClearHistory }) {
  const speechHook = useSpeechSynthesis();

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          Recognition History & Audit Logs
        </h1>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Review, export, and listen to past gesture predictions and assembled sentences.
        </p>
      </div>

      <HistoryTable
        history={history}
        onClearHistory={onClearHistory}
        onSpeakItem={(sign) => speechHook.speak(sign)}
      />
    </div>
  );
}
