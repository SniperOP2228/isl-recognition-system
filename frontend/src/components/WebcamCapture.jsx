import React, { useState } from 'react';
import { Camera, CameraOff, Video, RefreshCw, AlertCircle, Eye, EyeOff } from 'lucide-react';
import LandmarkOverlay from './LandmarkOverlay';

export default function WebcamCapture({
  webcamHook,
  landmarks = null,
  fps = 0,
  latencyMs = 0,
  wsStatus = 'disconnected',
}) {
  const {
    videoRef,
    status,
    errorMsg,
    devices,
    selectedDeviceId,
    setSelectedDeviceId,
    startCamera,
    stopCamera,
  } = webcamHook;

  const [showSkeleton, setShowSkeleton] = useState(true);

  const isActive = status === 'active';
  const isRequesting = status === 'requesting';

  return (
    <div className="relative bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl flex flex-col">
      {/* Video Stream Container */}
      <div className="relative aspect-[4/3] w-full bg-slate-950 flex items-center justify-center overflow-hidden">
        {/* HTML5 Video element */}
        <video
          ref={videoRef}
          playsInline
          muted
          className={`w-full h-full object-cover transform scale-x-[-1] ${
            isActive ? 'block' : 'hidden'
          }`}
        />

        {/* Real-time Landmark Canvas Overlay */}
        {isActive && (
          <LandmarkOverlay
            width={640}
            height={480}
            landmarks={landmarks}
            showSkeleton={showSkeleton}
          />
        )}

        {/* Live HUD Overlay when Camera is Active */}
        {isActive && (
          <div className="absolute top-3 left-3 right-3 flex justify-between items-start pointer-events-none z-20">
            {/* FPS & Latency */}
            <div className="flex flex-col space-y-1">
              <div className="bg-slate-900/80 backdrop-blur px-2.5 py-1 rounded-md text-[11px] font-mono text-emerald-400 border border-emerald-500/20 shadow">
                FPS: {fps > 0 ? fps : '--'} | {latencyMs > 0 ? `${latencyMs}ms` : '--'}
              </div>
              <div className="bg-slate-900/80 backdrop-blur px-2.5 py-1 rounded-md text-[11px] font-mono text-slate-300 border border-slate-700/50 shadow flex items-center space-x-1.5">
                <span className={`w-1.5 h-1.5 rounded-full ${wsStatus === 'connected' ? 'bg-emerald-400' : 'bg-rose-400'}`} />
                <span>WS: {wsStatus}</span>
              </div>
            </div>

            {/* Skeleton Toggle Button */}
            <button
              onClick={() => setShowSkeleton(!showSkeleton)}
              className="pointer-events-auto bg-slate-900/80 backdrop-blur hover:bg-slate-800 text-slate-300 p-1.5 rounded-lg border border-slate-700 shadow text-xs transition-colors"
              title={showSkeleton ? 'Hide Landmark Overlay' : 'Show Landmark Overlay'}
            >
              {showSkeleton ? <Eye className="w-4 h-4 text-sky-400" /> : <EyeOff className="w-4 h-4 text-slate-400" />}
            </button>
          </div>
        )}

        {/* Standby / Permission Placeholders */}
        {!isActive && (
          <div className="text-center p-6 max-w-sm flex flex-col items-center">
            {status === 'denied' || status === 'error' ? (
              <>
                <div className="w-12 h-12 rounded-full bg-rose-500/10 border border-rose-500/20 flex items-center justify-center text-rose-400 mb-3">
                  <AlertCircle className="w-6 h-6" />
                </div>
                <h4 className="text-sm font-bold text-white mb-1">Camera Permission Required</h4>
                <p className="text-xs text-rose-300 mb-4">{errorMsg}</p>
              </>
            ) : (
              <>
                <div className="w-14 h-14 rounded-2xl bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400 mb-3 shadow-inner">
                  <Video className="w-7 h-7" />
                </div>
                <h4 className="text-base font-bold text-white mb-1">Webcam Inactive</h4>
                <p className="text-xs text-slate-400 mb-4">
                  Enable your camera to begin real-time Indian Sign Language detection and speech conversion.
                </p>
              </>
            )}

            <button
              onClick={() => startCamera(selectedDeviceId)}
              disabled={isRequesting}
              className="px-4 py-2 bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white font-semibold rounded-xl text-xs shadow-lg shadow-sky-600/30 transition-all flex items-center space-x-2"
            >
              {isRequesting ? (
                <>
                  <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                  <span>Requesting Access...</span>
                </>
              ) : (
                <>
                  <Camera className="w-3.5 h-3.5" />
                  <span>Start Camera</span>
                </>
              )}
            </button>
          </div>
        )}
      </div>

      {/* Camera Toolbar */}
      <div className="bg-slate-900/90 border-t border-slate-800 p-3 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center space-x-2">
          {isActive ? (
            <button
              onClick={stopCamera}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/20 text-xs font-medium transition-colors"
            >
              <CameraOff className="w-3.5 h-3.5" />
              <span>Stop Camera</span>
            </button>
          ) : (
            <button
              onClick={() => startCamera(selectedDeviceId)}
              disabled={isRequesting}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/20 text-xs font-medium transition-colors"
            >
              <Camera className="w-3.5 h-3.5" />
              <span>Start Camera</span>
            </button>
          )}

          {devices.length > 1 && (
            <select
              value={selectedDeviceId}
              onChange={(e) => {
                setSelectedDeviceId(e.target.value);
                if (isActive) startCamera(e.target.value);
              }}
              className="bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1 text-xs text-slate-300 focus:outline-none"
            >
              {devices.map((d, i) => (
                <option key={d.deviceId || i} value={d.deviceId}>
                  {d.label || `Camera ${i + 1}`}
                </option>
              ))}
            </select>
          )}
        </div>

        <div className="text-[11px] text-slate-500">
          Resolution: 640×480 @ 30 FPS
        </div>
      </div>
    </div>
  );
}
