import React from 'react';

export default function Footer() {
  return (
    <footer className="mt-16 border-t border-slate-800 bg-slate-950 py-8 text-center text-xs text-slate-500">
      <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div>
          <span className="font-semibold text-slate-400">
            Real-Time Indian Sign Language Recognition & Speech Conversion System
          </span>
          <p className="mt-1">
            Academic Final Year Engineering Capstone | Computer Vision & Deep Learning
          </p>
        </div>
        <div className="flex items-center space-x-4 text-slate-400">
          <span>INCLUDE-50 Dataset</span>
          <span>•</span>
          <span>FastAPI + PyTorch BiLSTM</span>
          <span>•</span>
          <span>MediaPipe Holistic</span>
        </div>
      </div>
    </footer>
  );
}
