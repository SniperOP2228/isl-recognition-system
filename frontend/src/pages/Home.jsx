import React from 'react';
import { Camera, Volume2, ShieldCheck, Cpu, ArrowRight, BookOpen, Layers, Zap, Sparkles, CheckCircle2 } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export default function Home({ onStartLive, onNavigate }) {
  const { theme } = useTheme();

  const stats = [
    { label: 'Recognition Accuracy', value: '93.3%', sub: 'Signer-independent test' },
    { label: 'Active Vocabulary', value: '54 Classes', sub: 'Words, A–Z, 0–10' },
    { label: 'Inference Latency', value: '1.49 ms', sub: 'PyTorch BiLSTM on CPU' },
    { label: 'Vision Stream', value: '30 FPS', sub: 'MediaPipe 225 Keypoints' },
  ];

  const features = [
    {
      icon: Camera,
      title: 'Full 3D Keypoint Extraction',
      description: 'MediaPipe Holistic extracts 126 hand coordinates (21 joints per hand in 3D) and upper-body skeletal landmarks simultaneously with zero latency.',
    },
    {
      icon: Cpu,
      title: 'Deep Bidirectional Sequence Modeling',
      description: 'Temporal BiLSTM network trained on authentic ISL gestures with spatial normalization, pose attenuation, and rolling window probability smoothing.',
    },
    {
      icon: Volume2,
      title: 'Dynamic Speech Synthesis',
      description: 'Instant auditory translation with auto-speak, pause, resume, pitch/speed modulation, and one-click sentence clear via Web Speech API.',
    },
    {
      icon: ShieldCheck,
      title: 'True Signer Independence',
      description: 'Rigorous 80/20 train-test splits on authentic ISL datasets guaranteeing generalization to new individuals and diverse webcam perspectives.',
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-16">
      {/* Hero Section */}
      <div className="text-center space-y-6 max-w-4xl mx-auto pt-4 sm:pt-8">
        <div className={`inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full text-xs font-semibold border ${theme.badge} shadow-sm backdrop-blur-md`}>
          <Sparkles className="w-3.5 h-3.5" />
          <span>AI for Accessibility & Linguistic Inclusion</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold text-white tracking-tight leading-tight sm:leading-none">
          Real-Time{' '}
          <span className={`bg-gradient-to-r ${theme.gradientText} bg-clip-text text-transparent drop-shadow-sm`}>
            Indian Sign Language
          </span>{' '}
          Recognition & Speech
        </h1>

        <p className="text-base sm:text-lg text-slate-300 max-w-2xl mx-auto leading-relaxed font-normal">
          Bridging the communication barrier for the Deaf community. Detects Indian Sign Language directly through standard webcams, forms full sentences in real time, and vocalizes them aloud.
        </p>

        {/* Action Buttons */}
        <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
          <button
            onClick={onStartLive}
            className={`flex items-center space-x-2.5 px-7 py-3.5 bg-gradient-to-r ${theme.gradientBtn} text-white font-semibold rounded-2xl text-sm ${theme.btnShadow} transition-all transform hover:-translate-y-0.5 active:translate-y-0`}
          >
            <Camera className="w-4 h-4" />
            <span>Launch Live Studio</span>
            <ArrowRight className="w-4 h-4 ml-0.5" />
          </button>
          <button
            onClick={() => onNavigate('about')}
            className="flex items-center space-x-2 px-6 py-3.5 bg-slate-900/80 hover:bg-slate-800 text-slate-200 font-semibold rounded-2xl text-sm border border-white/10 hover:border-white/20 transition-all backdrop-blur-md"
          >
            <BookOpen className="w-4 h-4 text-slate-400" />
            <span>Architecture & Docs</span>
          </button>
        </div>

        {/* Live System Stat Cards */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-6">
          {stats.map((s, idx) => (
            <div
              key={idx}
              className="bg-slate-900/50 backdrop-blur-md border border-white/10 rounded-2xl p-4 text-center hover:border-white/20 transition-all"
            >
              <div className={`text-2xl sm:text-3xl font-extrabold bg-gradient-to-r ${theme.gradientText} bg-clip-text text-transparent`}>
                {s.value}
              </div>
              <div className="text-xs font-semibold text-white mt-1">{s.label}</div>
              <div className="text-[10px] text-slate-400 mt-0.5">{s.sub}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Feature Grid */}
      <div className="space-y-4">
        <div className="text-center">
          <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Core Engineering Capabilities</h2>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Full-stack deep learning architecture built from the ground up for real-time edge performance</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          {features.map((feat, idx) => {
            const Icon = feat.icon;
            return (
              <div
                key={idx}
                className={`bg-slate-900/60 backdrop-blur-xl border border-white/10 rounded-3xl p-6 transition-all duration-300 shadow-xl flex flex-col justify-between group ${theme.cardBorderHover} hover:-translate-y-1`}
              >
                <div>
                  <div className={`w-12 h-12 rounded-2xl bg-gradient-to-tr ${theme.gradientBtn} flex items-center justify-center text-white mb-5 shadow-lg group-hover:scale-110 transition-transform duration-300`}>
                    <Icon className="w-6 h-6" />
                  </div>
                  <h3 className="text-base font-bold text-white mb-2 tracking-tight">{feat.title}</h3>
                  <p className="text-xs text-slate-400 leading-relaxed font-normal">{feat.description}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Interactive Workflow Graphic */}
      <div className="bg-slate-900/60 backdrop-blur-xl border border-white/10 rounded-3xl p-6 sm:p-8 space-y-6">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-2 border-b border-white/10 pb-4">
          <div>
            <h2 className="text-xl font-bold text-white">End-to-End Processing Pipeline</h2>
            <p className="text-xs text-slate-400 mt-0.5">Sub-5ms end-to-end latency from webcam sensor to synthesized audio</p>
          </div>
          <span className={`px-3 py-1 text-xs font-semibold rounded-full border ${theme.badge}`}>
            Real-Time Pipeline
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3 text-xs">
          <div className="bg-slate-950/70 p-4 rounded-2xl border border-white/10 space-y-1">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Step 1</div>
            <div className="font-bold text-white text-sm">Webcam Stream</div>
            <div className="text-slate-400 text-[11px]">480×360 video captured at 30 FPS</div>
          </div>
          <div className="bg-slate-950/70 p-4 rounded-2xl border border-white/10 space-y-1">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Step 2</div>
            <div className="font-bold text-white text-sm">MediaPipe Tasks</div>
            <div className="text-slate-400 text-[11px]">225 anatomical 3D coordinates</div>
          </div>
          <div className="bg-slate-950/70 p-4 rounded-2xl border border-white/10 space-y-1">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Step 3</div>
            <div className="font-bold text-white text-sm">Normalization</div>
            <div className="text-slate-400 text-[11px]">Wrist anchor & scale invariance</div>
          </div>
          <div className="bg-slate-950/70 p-4 rounded-2xl border border-white/10 space-y-1">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Step 4</div>
            <div className="font-bold text-white text-sm">BiLSTM Inference</div>
            <div className="text-slate-400 text-[11px]">54-class probability distribution</div>
          </div>
          <div className="bg-slate-950/70 p-4 rounded-2xl border border-white/10 space-y-1">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Step 5</div>
            <div className="font-bold text-white text-sm">Speech Conversion</div>
            <div className="text-slate-400 text-[11px]">Continuous sentence TTS vocalization</div>
          </div>
        </div>
      </div>
    </div>
  );
}
