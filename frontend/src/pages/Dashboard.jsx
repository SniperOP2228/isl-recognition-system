import React from 'react';
import { Activity, Clock, CheckCircle, Database, Layers, TrendingUp } from 'lucide-react';

export default function Dashboard({ history = [], supportedClasses = [] }) {
  const totalRecognitions = history.length;
  const avgConfidence =
    totalRecognitions > 0
      ? Math.round(
          (history.reduce((acc, item) => acc + (item.confidence || 0), 0) /
            totalRecognitions) *
            100
        )
      : 0;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          System Analytics & Performance Dashboard
        </h1>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Real-time metrics, deep learning inference latency, and vocabulary coverage.
        </p>
      </div>

      {/* Top Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-slate-800/70 border border-slate-700/60 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-semibold uppercase">Total Gestures</span>
            <Activity className="w-4 h-4 text-sky-400" />
          </div>
          <div className="text-3xl font-extrabold text-white">{totalRecognitions}</div>
          <div className="text-xs text-slate-400 mt-1">Recorded in current session</div>
        </div>

        <div className="bg-slate-800/70 border border-slate-700/60 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-semibold uppercase">Avg Confidence</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-3xl font-extrabold text-white">{avgConfidence}%</div>
          <div className="text-xs text-slate-400 mt-1">Classification threshold: 70%</div>
        </div>

        <div className="bg-slate-800/70 border border-slate-700/60 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-semibold uppercase">Inference Latency</span>
            <Clock className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-3xl font-extrabold text-white">~16 ms</div>
          <div className="text-xs text-slate-400 mt-1">CPU-optimized BiLSTM execution</div>
        </div>

        <div className="bg-slate-800/70 border border-slate-700/60 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400 font-semibold uppercase">Vocabulary Size</span>
            <Database className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-3xl font-extrabold text-white">
            {supportedClasses.length > 0 ? supportedClasses.length : 54} Signs
          </div>
          <div className="text-xs text-slate-400 mt-1">Alphabets (A-Z), Numbers (0-10) & ISL Words</div>
        </div>
      </div>

      {/* Model Specifications & Architecture */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-slate-800/70 border border-slate-700/60 rounded-2xl p-6 shadow-lg">
          <h3 className="text-base font-bold text-white mb-4 flex items-center space-x-2">
            <Layers className="w-5 h-5 text-sky-400" />
            <span>Neural Network Specifications</span>
          </h3>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between py-2 border-b border-slate-700/60">
              <span className="text-slate-400">Architecture</span>
              <span className="font-semibold text-white">Bidirectional LSTM (2 Layers)</span>
            </div>
            <div className="flex justify-between py-2 border-b border-slate-700/60">
              <span className="text-slate-400">Input Feature Dimensions</span>
              <span className="font-semibold text-white">225 (126 Hands + 99 Upper Body Pose)</span>
            </div>
            <div className="flex justify-between py-2 border-b border-slate-700/60">
              <span className="text-slate-400">Temporal Window</span>
              <span className="font-semibold text-white">30 Frames (~1.0 sec @ 30 FPS)</span>
            </div>
            <div className="flex justify-between py-2 border-b border-slate-700/60">
              <span className="text-slate-400">Hidden Units</span>
              <span className="font-semibold text-white">128 units (Bidirectional: 256)</span>
            </div>
            <div className="flex justify-between py-2 border-b border-slate-700/60">
              <span className="text-slate-400">Dropout</span>
              <span className="font-semibold text-white">0.3</span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-slate-400">Execution Hardware</span>
              <span className="font-semibold text-emerald-400">CPU-Only (Zero CUDA/GPU dependency)</span>
            </div>
          </div>
        </div>

        {/* Supported Vocabulary Card */}
        <div className="bg-slate-800/70 border border-slate-700/60 rounded-2xl p-6 shadow-lg">
          <h3 className="text-base font-bold text-white mb-4 flex items-center space-x-2">
            <CheckCircle className="w-5 h-5 text-emerald-400" />
            <span>Active ISL Vocabulary</span>
          </h3>
          <p className="text-xs text-slate-400 mb-3">
            Core Indian Sign Language words configured for real-time temporal recognition:
          </p>
          <div className="flex flex-wrap gap-2 max-h-56 overflow-y-auto pr-1">
            {(supportedClasses.length > 0
              ? supportedClasses
              : [
                  'HELLO',
                  'THANK_YOU',
                  'PLEASE',
                  'YES',
                  'NO',
                  'GOOD_MORNING',
                  'HELP',
                  'NAME',
                  'WHAT',
                  'HOW',
                  'WELCOME',
                  'FRIEND',
                  'FAMILY',
                  'WHERE',
                  'WHEN',
                  'HAPPY',
                  'SORRY',
                  'TIME',
                  'FOOD',
                  'WATER',
                ]
            ).map((cname, idx) => (
              <span
                key={idx}
                className="px-2.5 py-1 bg-slate-900 border border-slate-700/80 rounded-lg text-xs font-semibold text-slate-300"
              >
                {cname}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
