import React, { useState } from 'react';
import { Volume2, VolumeX, Pause, Play, RotateCcw, Settings2, Sliders } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export default function SpeechControls({
  speechHook,
  textToSpeak = '',
}) {
  const { theme } = useTheme();
  const [showSettings, setShowSettings] = useState(false);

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
      <div className="bg-slate-900/70 border border-amber-500/30 rounded-3xl p-5 text-xs text-amber-400">
        Web Speech API is not supported in this browser. Please use a modern Chromium, Firefox, or Safari browser for speech output.
      </div>
    );
  }

  return (
    <div className="bg-slate-900/70 backdrop-blur-xl border border-white/10 rounded-3xl p-6 shadow-2xl space-y-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Volume2 className="w-4 h-4 text-indigo-400" />
          <span className="text-[11px] uppercase font-bold tracking-wider text-slate-400">
            Speech Synthesis Engine
          </span>
        </div>
        {speaking && (
          <span className="flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 animate-pulse">
            <Volume2 className="w-3.5 h-3.5" />
            <span>Speaking...</span>
          </span>
        )}
      </div>

      {/* Primary Voice Action Buttons */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        <button
          onClick={() => speak(textToSpeak)}
          disabled={!textToSpeak.trim()}
          className={`flex items-center justify-center space-x-2 py-3 px-3 bg-gradient-to-r ${theme.gradientBtn} text-white font-semibold rounded-2xl text-xs shadow-lg transition-all disabled:opacity-40 disabled:cursor-not-allowed transform hover:-translate-y-0.5 active:translate-y-0`}
        >
          <Volume2 className="w-4 h-4" />
          <span>Vocalize</span>
        </button>

        {speaking && !paused ? (
          <button
            onClick={pause}
            className="flex items-center justify-center space-x-2 py-3 px-3 bg-slate-800 hover:bg-slate-700 text-white font-semibold rounded-2xl text-xs border border-white/5 transition-all"
          >
            <Pause className="w-4 h-4" />
            <span>Pause</span>
          </button>
        ) : (
          <button
            onClick={resume}
            disabled={!paused}
            className="flex items-center justify-center space-x-2 py-3 px-3 bg-slate-800 hover:bg-slate-700 text-white font-semibold rounded-2xl text-xs border border-white/5 transition-all disabled:opacity-40"
          >
            <Play className="w-4 h-4" />
            <span>Resume</span>
          </button>
        )}

        <button
          onClick={stop}
          disabled={!speaking}
          className="flex items-center justify-center space-x-2 py-3 px-3 bg-slate-800 hover:bg-slate-700 text-rose-400 font-semibold rounded-2xl text-xs border border-white/5 transition-all disabled:opacity-40"
        >
          <VolumeX className="w-4 h-4" />
          <span>Stop</span>
        </button>

        <button
          onClick={repeat}
          disabled={!textToSpeak.trim()}
          className="flex items-center justify-center space-x-2 py-3 px-3 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold rounded-2xl text-xs border border-white/5 transition-all disabled:opacity-40"
        >
          <RotateCcw className="w-4 h-4" />
          <span>Repeat</span>
        </button>
      </div>

      {/* Voice Settings Collapsible / Controls */}
      <div className="pt-3 border-t border-white/10 space-y-3">
        <div className="flex items-center justify-between text-xs font-semibold text-slate-300">
          <div className="flex items-center space-x-1.5 text-slate-400">
            <Sliders className="w-3.5 h-3.5" />
            <span>Speech Rate & Voice Modulation</span>
          </div>
          <span className="font-mono text-indigo-400">{rate}x Speed</span>
        </div>

        {/* Speed Slider */}
        <input
          type="range"
          min="0.5"
          max="2.0"
          step="0.1"
          value={rate}
          onChange={(e) => setRate(parseFloat(e.target.value))}
          className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
        />

        {/* Voice Selection */}
        {voices.length > 0 && (
          <div className="pt-1">
            <label className="block text-[11px] text-slate-400 mb-1 font-medium">Selected Speech Voice:</label>
            <select
              value={selectedVoice?.name || ''}
              onChange={(e) => {
                const voice = voices.find((v) => v.name === e.target.value);
                if (voice) setSelectedVoice(voice);
              }}
              className="w-full px-3 py-2 bg-slate-950/80 border border-white/10 rounded-xl text-xs text-slate-300 focus:outline-none focus:border-indigo-500"
            >
              {voices.map((v, i) => (
                <option key={i} value={v.name}>
                  {v.name} ({v.lang})
                </option>
              ))}
            </select>
          </div>
        )}
      </div>
    </div>
  );
}
