import React, { useState, useCallback, useRef } from 'react';
import WebcamCapture from '../components/WebcamCapture';
import PredictionCard from '../components/PredictionCard';
import TextOutput from '../components/TextOutput';
import SpeechControls from '../components/SpeechControls';
import { useWebcam } from '../hooks/useWebcam';
import { useWebSocket } from '../hooks/useWebSocket';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';

export default function LiveRecognition({ onRecordHistory }) {
  const webcamHook = useWebcam();
  const speechHook = useSpeechSynthesis();

  const [tokens, setTokens] = useState([]);
  const [currentPrediction, setCurrentPrediction] = useState(null);
  const [landmarks, setLandmarks] = useState(null);
  const [fps, setFps] = useState(28);

  const lastTokenTimeRef = useRef(0);
  const lastInsertedSignRef = useRef('');

  // Handle incoming prediction from WebSocket or HTTP inference
  const handlePredictionReceived = useCallback(
    (data) => {
      setCurrentPrediction(data);
      if (data.latency_ms) {
        setFps(Math.round(1000.0 / Math.max(16.0, data.latency_ms)));
      }

      // Sentence construction logic:
      // Debounce and prevent duplicate consecutive insertions
      const now = Date.now();
      const sign = data.predicted_sign;
      const confidence = data.confidence || 0;
      const status = data.status;

      if (
        status === 'recognized' &&
        confidence >= 0.70 &&
        sign !== 'UNKNOWN' &&
        sign !== 'NO_HANDS'
      ) {
        const cleanSign = sign.startsWith('LETTER_')
          ? sign.replace('LETTER_', '')
          : sign.startsWith('NUM_')
          ? sign.replace('NUM_', '')
          : sign;

        // Prevent repeated sign within 1.5 seconds
        if (
          cleanSign !== lastInsertedSignRef.current ||
          now - lastTokenTimeRef.current > 1500
        ) {
          setTokens((prev) => [...prev, cleanSign]);
          lastTokenTimeRef.current = now;
          lastInsertedSignRef.current = cleanSign;

          if (onRecordHistory) {
            onRecordHistory({
              id: Date.now(),
              predicted_sign: sign,
              confidence,
              timestamp: now / 1000,
            });
          }
        }
      }
    },
    [onRecordHistory]
  );

  const wsHook = useWebSocket(handlePredictionReceived, false);

  // Manual actions
  const handleRemoveLastToken = () => {
    setTokens((prev) => prev.slice(0, -1));
  };

  const handleClearAll = () => {
    setTokens([]);
    lastInsertedSignRef.current = '';
  };

  const handleAddManualToken = (word) => {
    if (word) {
      setTokens((prev) => [...prev, word]);
    }
  };

  const sentenceString = tokens.join(' ');

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      {/* Page Title & Status */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-800">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Live ISL Recognition Studio
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Sign naturally in front of your camera. Landmarks are detected and classified in real time.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          {wsHook.connectionStatus === 'connected' ? (
            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
              WebSocket Connected
            </span>
          ) : (
            <button
              onClick={wsHook.connect}
              className="px-3 py-1 rounded-full text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-sky-400 border border-slate-700 transition-colors"
            >
              Connect WebSocket
            </button>
          )}
        </div>
      </div>

      {/* Main Studio Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Webcam & Visualizer (7 Cols) */}
        <div className="lg:col-span-7 space-y-6">
          <WebcamCapture
            webcamHook={webcamHook}
            landmarks={landmarks}
            fps={fps}
            latencyMs={currentPrediction?.latency_ms || 0}
            wsStatus={wsHook.connectionStatus}
          />

          {/* Constructed Sentence Display */}
          <TextOutput
            tokens={tokens}
            sentence={sentenceString}
            onRemoveLastToken={handleRemoveLastToken}
            onClearAll={handleClearAll}
            onAddManualToken={handleAddManualToken}
          />
        </div>

        {/* Right Column: Prediction, Confidence & Speech (5 Cols) */}
        <div className="lg:col-span-5 space-y-6">
          <PredictionCard
            prediction={currentPrediction}
            onAppendToSentence={(sign) => handleAddManualToken(sign)}
          />

          <SpeechControls
            speechHook={speechHook}
            textToSpeak={sentenceString}
          />
        </div>
      </div>
    </div>
  );
}
