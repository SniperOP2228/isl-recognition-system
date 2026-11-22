import React, { useState, useEffect, useCallback, useRef } from 'react';
import { 
  Sparkles, 
  Volume2, 
  VolumeX, 
  Play, 
  RefreshCw, 
  Hand, 
  Layers, 
  CheckCircle2, 
  Radio,
  BookOpen
} from 'lucide-react';
import WebcamCapture from '../components/WebcamCapture';
import PredictionCard from '../components/PredictionCard';
import TextOutput from '../components/TextOutput';
import SpeechControls from '../components/SpeechControls';
import ISLGuideModal from '../components/ISLGuideModal';
import { useWebcam } from '../hooks/useWebcam';
import { useWebSocket } from '../hooks/useWebSocket';
import { useSpeechSynthesis } from '../hooks/useSpeechSynthesis';
import { fetchAvailableSamples, fetchSampleSequence, predictSequence } from '../services/api';

const POPULAR_TEST_SIGNS = [
  { label: 'HELLO', sign: 'HELLO' },
  { label: 'THANK YOU', sign: 'THANK_YOU' },
  { label: 'Letter A', sign: 'LETTER_A' },
  { label: 'Letter B', sign: 'LETTER_B' },
  { label: 'Number 5', sign: 'NUM_5' },
  { label: 'YES', sign: 'YES' },
  { label: 'PLEASE', sign: 'PLEASE' },
  { label: 'GOOD MORNING', sign: 'GOOD_MORNING' },
];

export default function LiveRecognition({ onRecordHistory }) {
  const webcamHook = useWebcam();
  const speechHook = useSpeechSynthesis();

  const [tokens, setTokens] = useState([]);
  const [currentPrediction, setCurrentPrediction] = useState(null);
  const [landmarks, setLandmarks] = useState(null);
  const [fps, setFps] = useState(25);
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [bufferCount, setBufferCount] = useState(0);
  const [handState, setHandState] = useState('No Hands');

  // Quick Sign Simulator state
  const [availableSamples, setAvailableSamples] = useState([]);
  const [selectedSample, setSelectedSample] = useState('HELLO');
  const [isTestingSample, setIsTestingSample] = useState(false);
  const [isGuideOpen, setIsGuideOpen] = useState(false);

  const lastTokenTimeRef = useRef(0);
  const lastInsertedSignRef = useRef('');
  const captureCanvasRef = useRef(null);
  const isSendingFrameRef = useRef(false);

  // Load available authentic test samples on mount
  useEffect(() => {
    let mounted = true;
    fetchAvailableSamples().then((data) => {
      if (mounted && data.samples && data.samples.length > 0) {
        setAvailableSamples(data.samples);
        if (data.samples.includes('HELLO')) {
          setSelectedSample('HELLO');
        } else {
          setSelectedSample(data.samples[0]);
        }
      }
    });
    return () => {
      mounted = false;
    };
  }, []);

  // Handle incoming prediction from WebSocket or HTTP inference
  const handlePredictionReceived = useCallback(
    (data) => {
      if (!data) return;

      // Update landmarks if included in response
      if (data.landmarks) {
        setLandmarks(data.landmarks);

        const hasLeft = Boolean(data.landmarks.left_hand && data.landmarks.left_hand.length > 0);
        const hasRight = Boolean(data.landmarks.right_hand && data.landmarks.right_hand.length > 0);
        if (hasLeft && hasRight) setHandState('Both Hands Detected');
        else if (hasLeft) setHandState('Left Hand Detected');
        else if (hasRight) setHandState('Right Hand Detected');
        else setHandState('No Hands Detected');
      }

      // Update buffer count if provided
      if (data.buffer_len !== undefined) {
        setBufferCount(data.buffer_len);
      } else if (data.status === 'recognized' || data.status === 'stabilizing') {
        setBufferCount(30);
      }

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
        (status === 'recognized' || data.emitted === true) &&
        confidence >= 0.70 &&
        sign !== 'UNKNOWN' &&
        sign !== 'NO_HANDS' &&
        sign !== 'BUFFERING' &&
        sign !== 'STANDBY'
      ) {
        const cleanSign = sign.startsWith('LETTER_')
          ? sign.replace('LETTER_', '')
          : sign.startsWith('NUM_')
          ? sign.replace('NUM_', '')
          : sign.replace('_', ' ');

        // Prevent repeated sign within 1.5 seconds
        if (
          cleanSign !== lastInsertedSignRef.current ||
          now - lastTokenTimeRef.current > 1500
        ) {
          setTokens((prev) => [...prev, cleanSign]);
          lastTokenTimeRef.current = now;
          lastInsertedSignRef.current = cleanSign;

          // Auto-Speak recognized word if enabled
          if (autoSpeak && speechHook?.speak) {
            speechHook.speak(cleanSign);
          }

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
    [autoSpeak, speechHook, onRecordHistory]
  );

  // Initialize WebSocket with autoConnect = true
  const wsHook = useWebSocket(handlePredictionReceived, true);

  // Real-time camera frame capture and streaming loop
  useEffect(() => {
    if (webcamHook.status !== 'active') return;

    if (!captureCanvasRef.current) {
      captureCanvasRef.current = document.createElement('canvas');
      captureCanvasRef.current.width = 320;
      captureCanvasRef.current.height = 240;
    }

    const canvas = captureCanvasRef.current;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    let animationFrameId = null;
    let lastCaptureTime = 0;
    const CAPTURE_INTERVAL_MS = 66; // ~15 FPS transmission

    const captureLoop = (timestamp) => {
      const video = webcamHook.videoRef.current;

      if (
        video &&
        video.readyState >= 2 &&
        !video.paused &&
        wsHook.connectionStatus === 'connected' &&
        !isSendingFrameRef.current
      ) {
        if (timestamp - lastCaptureTime >= CAPTURE_INTERVAL_MS) {
          lastCaptureTime = timestamp;
          try {
            // Draw video frame mirrored to match the screen's mirror perspective
            ctx.save();
            ctx.translate(320, 0);
            ctx.scale(-1, 1);
            ctx.drawImage(video, 0, 0, 320, 240);
            ctx.restore();
            const dataUrl = canvas.toDataURL('image/jpeg', 0.6);
            wsHook.sendImage(dataUrl);
          } catch (e) {
            console.error('[WebcamCapture] Frame extraction error:', e);
          }
        }
      }

      animationFrameId = requestAnimationFrame(captureLoop);
    };

    animationFrameId = requestAnimationFrame(captureLoop);

    return () => {
      if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
      }
    };
  }, [webcamHook.status, webcamHook.videoRef, wsHook.connectionStatus, wsHook.sendImage]);

  // Execute 1-Click Simulation of an authentic dataset sample sign
  const handleSimulateSample = async (sampleName) => {
    const target = sampleName || selectedSample;
    if (!target) return;

    setIsTestingSample(true);
    try {
      const sampleData = await fetchSampleSequence(target);
      if (sampleData && sampleData.sequence) {
        const predResult = await predictSequence(sampleData.sequence);
        if (predResult) {
          handlePredictionReceived(predResult);
        }
      }
    } catch (err) {
      console.error('[Simulator] Error running sample inference:', err);
    } finally {
      setIsTestingSample(false);
    }
  };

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
      {/* Studio Header & Real-Time Status Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center space-x-2">
            <span>Live ISL Recognition Studio</span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-sky-500/10 text-sky-400 border border-sky-500/20 font-normal">
              54 Classes (A–Z, 0–10, Words)
            </span>
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Sign naturally in front of your camera. MediaPipe Holistic extracts 225 landmarks and PyTorch BiLSTM classifies gestures in real time.
          </p>
        </div>

        {/* Global Connection, Guide & Auto-Speak Badges */}
        <div className="flex items-center space-x-2.5">
          <button
            onClick={() => setIsGuideOpen(true)}
            className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-amber-500/10 hover:bg-amber-500/20 text-amber-300 border border-amber-500/30 transition-all shadow-sm"
            title="View exact ISL signing positions for all 54 classes"
          >
            <BookOpen className="w-3.5 h-3.5 text-amber-400" />
            <span>📖 ISL Gesture Guide</span>
          </button>

          <button
            onClick={() => setAutoSpeak(!autoSpeak)}
            className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all ${
              autoSpeak
                ? 'bg-indigo-500/10 text-indigo-400 border-indigo-500/30 shadow-sm'
                : 'bg-slate-800/80 text-slate-400 border-slate-700'
            }`}
            title="Auto-speak words as soon as they are recognized"
          >
            {autoSpeak ? <Volume2 className="w-3.5 h-3.5" /> : <VolumeX className="w-3.5 h-3.5" />}
            <span>Auto-Speak: {autoSpeak ? 'ON' : 'OFF'}</span>
          </button>

          {wsHook.connectionStatus === 'connected' ? (
            <span className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>Engine Online</span>
            </span>
          ) : (
            <button
              onClick={wsHook.connect}
              className="px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-sky-400 border border-slate-700 transition-colors flex items-center space-x-1.5"
            >
              <Radio className="w-3.5 h-3.5" />
              <span>Connect Engine</span>
            </button>
          )}
        </div>
      </div>

      {/* Diagnostics / Stream Health Banner */}
      <div className="bg-slate-900/60 border border-slate-800/80 rounded-xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-1.5">
            <span className="text-slate-400">Camera:</span>
            <span className={webcamHook.status === 'active' ? 'text-emerald-400 font-medium' : 'text-slate-500'}>
              {webcamHook.status === 'active' ? 'Active (Streaming)' : 'Inactive'}
            </span>
          </div>

          <div className="flex items-center space-x-1.5">
            <Hand className="w-3.5 h-3.5 text-sky-400" />
            <span className="text-slate-400">Landmarks:</span>
            <span className="text-sky-300 font-medium">{handState}</span>
          </div>

          <div className="flex items-center space-x-1.5">
            <Layers className="w-3.5 h-3.5 text-indigo-400" />
            <span className="text-slate-400">Sliding Window:</span>
            <span className="font-mono text-indigo-300">
              {webcamHook.status === 'active' ? `${Math.min(30, bufferCount)}/30 frames` : '--'}
            </span>
          </div>
        </div>

        <div className="text-slate-400">
          Inference Architecture: <span className="text-slate-200 font-semibold">PyTorch BiLSTM (2.07 ms)</span>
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

          {/* 1-Click Authentic Dataset Sign Simulator */}
          <div className="bg-slate-800/80 backdrop-blur border border-slate-700/80 rounded-2xl p-5 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Sparkles className="w-4 h-4 text-amber-400" />
                <h3 className="text-sm font-bold text-white">Instant Sign Simulator</h3>
              </div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 border border-amber-500/20">
                Viva / Examiner Mode
              </span>
            </div>

            <p className="text-xs text-slate-400">
              Verify accuracy instantly using pre-recorded authentic ISL samples (without webcam calibration):
            </p>

            {/* Quick Test Chips */}
            <div className="flex flex-wrap gap-1.5">
              {POPULAR_TEST_SIGNS.map(({ label, sign }) => (
                <button
                  key={sign}
                  onClick={() => handleSimulateSample(sign)}
                  disabled={isTestingSample}
                  className="px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-900/80 hover:bg-sky-600/30 text-slate-300 hover:text-white border border-slate-700/60 hover:border-sky-500/40 transition-all flex items-center space-x-1"
                >
                  <span>{label}</span>
                </button>
              ))}
            </div>

            {/* Full 54-Class Dropdown & Execute Button */}
            <div className="flex items-center space-x-2 pt-1">
              <select
                value={selectedSample}
                onChange={(e) => setSelectedSample(e.target.value)}
                className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
              >
                {availableSamples.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>

              <button
                onClick={() => handleSimulateSample(selectedSample)}
                disabled={isTestingSample}
                className="px-4 py-2 bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white font-semibold rounded-xl text-xs shadow-lg shadow-sky-600/20 transition-all flex items-center space-x-1.5 disabled:opacity-50"
              >
                {isTestingSample ? (
                  <>
                    <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                    <span>Testing...</span>
                  </>
                ) : (
                  <>
                    <Play className="w-3.5 h-3.5 fill-current" />
                    <span>Test Sign</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Interactive ISL Gesture Reference Guide Modal */}
      <ISLGuideModal
        isOpen={isGuideOpen}
        onClose={() => setIsGuideOpen(false)}
        onSelectSign={(sign) => {
          setSelectedSample(sign);
          handleSimulateSample(sign);
        }}
      />
    </div>
  );
}
