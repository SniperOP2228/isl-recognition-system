import React from 'react';
import { Camera, Volume2, ShieldCheck, Cpu, ArrowRight, BookOpen, Layers } from 'lucide-react';

export default function Home({ onStartLive, onNavigate }) {
  const features = [
    {
      icon: Camera,
      title: 'Real-Time Landmark Extraction',
      description: 'MediaPipe Holistic tracks 126 hand coordinates and 99 upper body pose points simultaneously at 30 FPS.',
    },
    {
      icon: Cpu,
      title: 'Deep Sequence Modeling',
      description: 'PyTorch Bidirectional LSTM model classifies temporal gesture dynamics with confidence scoring and unknown gesture filtering.',
    },
    {
      icon: Volume2,
      title: 'Text-to-Speech Conversion',
      description: 'Instant auditory translation with pause, resume, and voice pitch/rate customization via the Web Speech API.',
    },
    {
      icon: ShieldCheck,
      title: 'Signer Independence',
      description: 'Evaluated against the INCLUDE-50 dataset with strict signer-independent validation splits to guarantee generalization.',
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-16">
      {/* Hero Section */}
      <div className="text-center space-y-6 max-w-3xl mx-auto pt-6">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-sky-500/10 text-sky-400 border border-sky-500/20 text-xs font-semibold">
          <span>AI for Accessibility & Inclusion</span>
        </div>
        <h1 className="text-4xl sm:text-5xl font-extrabold text-white tracking-tight leading-tight">
          Real-Time <span className="bg-gradient-to-r from-sky-400 to-indigo-500 bg-clip-text text-transparent">Indian Sign Language</span> Recognition & Speech System
        </h1>
        <p className="text-base sm:text-lg text-slate-400 leading-relaxed">
          Bridging communication between the Deaf community and the non-signing world. Detects ISL gestures live through standard webcams, translates sign sequences into sentences, and speaks them aloud.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
          <button
            onClick={onStartLive}
            className="flex items-center space-x-2 px-6 py-3.5 bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white font-semibold rounded-xl text-sm shadow-xl shadow-sky-600/30 transition-all transform hover:-translate-y-0.5"
          >
            <Camera className="w-4 h-4" />
            <span>Launch Live Recognition</span>
            <ArrowRight className="w-4 h-4 ml-1" />
          </button>
          <button
            onClick={() => onNavigate('about')}
            className="flex items-center space-x-2 px-6 py-3.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold rounded-xl text-sm border border-slate-700 transition-all"
          >
            <BookOpen className="w-4 h-4" />
            <span>Project Architecture</span>
          </button>
        </div>
      </div>

      {/* Feature Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {features.map((feat, idx) => {
          const Icon = feat.icon;
          return (
            <div
              key={idx}
              className="bg-slate-800/60 border border-slate-700/60 rounded-2xl p-6 hover:border-slate-600 transition-all shadow-lg flex flex-col justify-between"
            >
              <div>
                <div className="w-12 h-12 rounded-xl bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400 mb-4">
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="text-base font-bold text-white mb-2">{feat.title}</h3>
                <p className="text-xs text-slate-400 leading-relaxed">{feat.description}</p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Interactive Workflow Graphic */}
      <div className="bg-slate-800/40 border border-slate-700/50 rounded-3xl p-8 text-center space-y-6">
        <h2 className="text-2xl font-bold text-white">End-to-End Processing Pipeline</h2>
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3 text-xs">
          <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-700/50">
            <div className="font-bold text-sky-400 mb-1">1. Video Input</div>
            <div className="text-slate-400">Webcam 640×480 capture at 30 FPS</div>
          </div>
          <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-700/50">
            <div className="font-bold text-sky-400 mb-1">2. Landmark Extraction</div>
            <div className="text-slate-400">MediaPipe Holistic 225 3D keypoints</div>
          </div>
          <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-700/50">
            <div className="font-bold text-sky-400 mb-1">3. Normalization</div>
            <div className="text-slate-400">Wrist anchor & scale invariance</div>
          </div>
          <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-700/50">
            <div className="font-bold text-sky-400 mb-1">4. DL Inference</div>
            <div className="text-slate-400">PyTorch BiLSTM Sequence Classifier</div>
          </div>
          <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-700/50">
            <div className="font-bold text-sky-400 mb-1">5. Speech Output</div>
            <div className="text-slate-400">Web Speech API audio synthesizer</div>
          </div>
        </div>
      </div>
    </div>
  );
}
