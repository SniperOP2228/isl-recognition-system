import React from 'react';
import { BookOpen, AlertCircle, CheckCircle2, Users, FileText, Code2 } from 'lucide-react';

export default function About() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-12">
      {/* Title */}
      <div>
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-sky-500/10 text-sky-400 border border-sky-500/20 text-xs font-semibold mb-3">
          <span>Final Year Engineering Capstone | Academic Submission</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
          About the Project
        </h1>
        <p className="text-sm text-slate-400 mt-2 leading-relaxed">
          Title: <strong className="text-white">Real-Time Indian Sign Language Recognition and Speech Conversion System</strong>
        </p>
      </div>

      {/* Problem Statement & Proposed System */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-xs sm:text-sm">
        <div className="bg-slate-800/60 border border-slate-700/60 rounded-2xl p-6 shadow-lg">
          <h3 className="text-base font-bold text-white mb-2 flex items-center space-x-2">
            <AlertCircle className="w-5 h-5 text-rose-400" />
            <span>Problem Statement</span>
          </h3>
          <p className="text-slate-300 leading-relaxed">
            Over 18 million Deaf and hard-of-hearing individuals across India use Indian Sign Language (ISL) as their primary mode of communication. A severe shortage of certified ISL interpreters creates significant accessibility barriers in healthcare, education, legal settings, and everyday civic interactions.
          </p>
        </div>

        <div className="bg-slate-800/60 border border-slate-700/60 rounded-2xl p-6 shadow-lg">
          <h3 className="text-base font-bold text-white mb-2 flex items-center space-x-2">
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            <span>Proposed Solution</span>
          </h3>
          <p className="text-slate-300 leading-relaxed">
            An end-to-end edge-friendly AI system using commodity webcams, MediaPipe Holistic 3D landmark extraction, scale-invariant spatial normalization, and a PyTorch Bidirectional LSTM neural network. Real-time predictions are debounced and transformed into speech via browser speech synthesis.
          </p>
        </div>
      </div>

      {/* Dataset & Methodology */}
      <div className="bg-slate-800/60 border border-slate-700/60 rounded-2xl p-6 shadow-lg space-y-4 text-xs sm:text-sm">
        <h3 className="text-base font-bold text-white flex items-center space-x-2">
          <BookOpen className="w-5 h-5 text-sky-400" />
          <span>Dataset & Signer Independence</span>
        </h3>
        <p className="text-slate-300 leading-relaxed">
          The project utilizes the <strong>INCLUDE / INCLUDE-50</strong> benchmark dataset collected by St. Joseph's College of Engineering and RKMVERI. Unlike simplistic gesture demos, this system enforces <strong>signer-independent train, validation, and test splits</strong>. Videos from the same signer are never leaked across training and evaluation sets.
        </p>
      </div>

      {/* System Limitations & Ethical Notes */}
      <div className="bg-amber-500/10 border border-amber-500/20 rounded-2xl p-6 text-xs text-amber-200 space-y-2">
        <h4 className="font-bold text-sm text-amber-300 flex items-center space-x-2">
          <AlertCircle className="w-4 h-4" />
          <span>Scope & Academic Integrity Declaration</span>
        </h4>
        <p>
          1. <strong>Isolated Sign Classification:</strong> This system implements robust temporal sequence classification of isolated signs with sentence accumulation. It does not falsely claim full continuous ISL grammar translation.
        </p>
        <p>
          2. <strong>Environmental Constraints:</strong> Signers should ensure adequate ambient lighting and unblocked camera view of both hands and upper chest for optimal landmark tracking.
        </p>
        <p>
          3. <strong>Zero Data Fabrication:</strong> In compliance with academic standards, all metrics, training loss graphs, and evaluation reports are derived from actual PyTorch execution.
        </p>
      </div>
    </div>
  );
}
