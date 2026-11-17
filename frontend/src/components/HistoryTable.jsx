import React from 'react';
import { History, Trash2, Volume2, Download } from 'lucide-react';

export default function HistoryTable({
  history = [],
  onClearHistory,
  onSpeakItem,
}) {
  const exportCSV = () => {
    if (history.length === 0) return;
    const header = 'ID,Sign,Confidence,Timestamp\n';
    const rows = history
      .map(
        (item) =>
          `${item.id},"${item.predicted_sign}",${item.confidence},"${new Date(
            item.timestamp * 1000
          ).toISOString()}"`
      )
      .join('\n');
    const blob = new Blob([header + rows], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `isl_recognition_history_${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-slate-800/80 backdrop-blur border border-slate-700/80 rounded-2xl p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <History className="w-4 h-4 text-sky-400" />
          <span className="text-xs uppercase font-bold tracking-wider text-slate-400">
            Session Recognition Logs ({history.length})
          </span>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={exportCSV}
            disabled={history.length === 0}
            className="flex items-center space-x-1 px-3 py-1 bg-slate-700 hover:bg-slate-600 text-slate-200 text-xs font-medium rounded-lg transition-colors disabled:opacity-40"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </button>
          <button
            onClick={onClearHistory}
            disabled={history.length === 0}
            className="flex items-center space-x-1 px-3 py-1 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/20 text-xs font-medium rounded-lg transition-colors disabled:opacity-40"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear Logs</span>
          </button>
        </div>
      </div>

      {history.length === 0 ? (
        <div className="text-center py-10 text-slate-500 text-xs">
          No sign gestures recorded in current session yet.
        </div>
      ) : (
        <div className="overflow-x-auto max-h-72">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/60 text-slate-400 uppercase font-semibold border-b border-slate-700/60 sticky top-0">
              <tr>
                <th className="py-2.5 px-3">#</th>
                <th className="py-2.5 px-3">Sign</th>
                <th className="py-2.5 px-3">Confidence</th>
                <th className="py-2.5 px-3">Timestamp</th>
                <th className="py-2.5 px-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/40 font-mono">
              {history.map((item, idx) => (
                <tr key={item.id || idx} className="hover:bg-slate-700/30 transition-colors">
                  <td className="py-2 px-3 text-slate-400">{idx + 1}</td>
                  <td className="py-2 px-3 font-semibold text-white font-sans">
                    {item.predicted_sign}
                  </td>
                  <td className="py-2 px-3">
                    <span
                      className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                        item.confidence >= 0.8
                          ? 'bg-emerald-500/10 text-emerald-400'
                          : 'bg-amber-500/10 text-amber-400'
                      }`}
                    >
                      {Math.round(item.confidence * 100)}%
                    </span>
                  </td>
                  <td className="py-2 px-3 text-slate-400">
                    {new Date(item.timestamp * 1000).toLocaleTimeString()}
                  </td>
                  <td className="py-2 px-3 text-right">
                    <button
                      onClick={() => onSpeakItem && onSpeakItem(item.predicted_sign)}
                      title="Speak sign"
                      className="p-1 hover:bg-slate-700 rounded text-sky-400 hover:text-sky-300 transition-colors"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
