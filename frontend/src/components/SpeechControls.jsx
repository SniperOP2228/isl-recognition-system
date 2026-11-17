import React from 'react';
import { Volume2, VolumeX, Pause, Play, RotateCcw, Settings2 } from 'lucide-react';

export default function SpeechControls({
  speechHook,
  textToSpeak = '',
}) {
  const {
    isSupported,
    speaking,
    paused,
    voices,
    selectedVoice,
    setSelectedVoice,
    rate,
    setRate,
    speak,
    pause,
    resume,
    stop,
    repeat,
  } = speechHook;

  if (!isSupported) {
    return (
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-4 text-xs text-amber-400">
        Web Speech API is not supported in this browser. Please use a modern Chromium, Firefox, or Safari browser for voice output.
      </div>
    );
  }

  return (
    <div className="bg-slate-800/80 backdrop-blur border border-slate-700/80 rounded-2xl p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4">
        <span className="text-xs uppercase font-bold tracking-wider text-slate-400">
          Speech Conversion Engine
        </span>
        {speaking && (
          <span className="flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 animate-pulse">
            <Volume2 className="w-3.5 h-3.5" />
            <span>Speaking...</span>
          </span>
        )}
      </div>

      {/* Primary Voice Action Buttons */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mb-4">
        <button
          onClick={() => speak(textToSpeak)}
          disabled={!textToSpeak.trim()}
          className="flex items-center justify-center space-x-2 py-2.5 px-3 bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white font-semibold rounded-xl text-sm shadow-md shadow-sky-600/30 transition-all disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <Volume2 className="w-4 h-4" />
          <span>Speak</span>
        </button>

        {speaking && !paused ? (
          <button
            onClick={pause}
            className="flex items-center justify-center space-x-2 py-2.5 px-3 bg-slate-700 hover:bg-slate-600 text-white font-medium rounded-xl text-sm transition-all"
          >
            <Pause className="w-4 h-4" />
            <span>Pause</span>
          </button>
        ) : (
          <button
            onClick={resume}
            disabled={!paused}
            className="flex items-center justify-center space-x-2 py-2.5 px-3 bg-slate-700 hover:bg-slate-600 text-white font-medium rounded-xl text-sm transition-all disabled:opacity-40"
          >
            <Play className="w-4 h-4" />
            <span>Resume</span>
          </button>
        )}

        <button
          onClick={stop}
          disabled={!speaking}
          className="flex items-center justify-center space-x-2 py-2.5 px-3 bg-slate-700 hover:bg-slate-600 text-white font-medium rounded-xl text-sm transition-all disabled:opacity-40"
        >
          <VolumeX className="w-4 h-4" />
          <span>Stop</span>
        </button>

        <button
          onClick={repeat}
          disabled={!textToSpeak.trim()}
          className="flex items-center justify-center space-x-2 py-2.5 px-3 bg-slate-700 hover:bg-slate-600 text-white font-medium rounded-xl text-sm transition-all disabled:opacity-40"
        >
          <RotateCcw className="w-4 h-4" />
          <span>Repeat</span>
        </button>
      </div>

      {/* Voice Tuning Controls */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-3 border-t border-slate-700/60 text-xs">
        <div>
          <label className="text-slate-400 block mb-1 font-medium">Select Voice:</label>
          <select
            value={selectedVoice?.name || ''}
            onChange={(e) => {
              const v = voices.find((item) => item.name === e.target.value);
              if (v) setSelectedVoice(v);
            }}
            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
          >
            {voices.map((v, i) => (
              <option key={i} value={v.name}>
                {v.name} ({v.lang})
              </option>
            ))}
          </select>
        </div>

        <div>
          <div className="flex justify-between items-center mb-1">
            <span className="text-slate-400 font-medium">Speed Rate:</span>
            <span className="text-sky-400 font-mono font-semibold">{rate}x</span>
          </div>
          <input
            type="range"
            min="0.5"
            max="1.8"
            step="0.1"
            value={rate}
            onChange={(e) => setRate(parseFloat(e.target.value))}
            className="w-full h-1.5 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-sky-500"
          />
        </div>
      </div>
    </div>
  );
}
