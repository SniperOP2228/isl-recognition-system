import React, { useEffect, useRef } from 'react';

// MediaPipe Hand landmark standard 21-joint connections
const HAND_CONNECTIONS = [
  // Thumb
  [0, 1], [1, 2], [2, 3], [3, 4],
  // Index finger
  [0, 5], [5, 6], [6, 7], [7, 8],
  // Middle finger
  [0, 9], [9, 10], [10, 11], [11, 12],
  // Ring finger
  [0, 13], [13, 14], [14, 15], [15, 16],
  // Pinky
  [0, 17], [17, 18], [18, 19], [19, 20],
  // Palm base
  [5, 9], [9, 13], [13, 17]
];

export default function LandmarkOverlay({
  width = 640,
  height = 480,
  landmarks = null, // { left_hand: [...], right_hand: [...], pose: [...] }
  showSkeleton = true,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, width, height);

    if (!showSkeleton || !landmarks) return;

    const drawHand = (ptsFlat, colorJoint, colorBone) => {
      if (!ptsFlat || ptsFlat.length < 63) return;
      
      // Parse (21, 3) points
      const points = [];
      let isNonZero = false;
      for (let i = 0; i < 21; i++) {
        const x = ptsFlat[i * 3];
        const y = ptsFlat[i * 3 + 1];
        if (x !== 0 || y !== 0) isNonZero = true;
        points.push({ x: x * width, y: y * height });
      }

      if (!isNonZero) return;

      // Draw bones
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = colorBone;
      HAND_CONNECTIONS.forEach(([startIdx, endIdx]) => {
        const p1 = points[startIdx];
        const p2 = points[endIdx];
        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.stroke();
      });

      // Draw joints
      points.forEach((pt, idx) => {
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, idx === 0 ? 5 : 3.5, 0, 2 * Math.PI);
        ctx.fillStyle = idx === 0 ? '#f43f5e' : colorJoint;
        ctx.fill();
        ctx.lineWidth = 1;
        ctx.strokeStyle = '#ffffff';
        ctx.stroke();
      });
    };

    // Draw Left Hand (Green bones, Lime joints)
    if (landmarks.left_hand) {
      drawHand(landmarks.left_hand, '#a3e635', '#22c55e');
    }

    // Draw Right Hand (Cyan bones, Sky joints)
    if (landmarks.right_hand) {
      drawHand(landmarks.right_hand, '#38bdf8', '#0284c7');
    }

  }, [landmarks, width, height, showSkeleton]);

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      className="absolute top-0 left-0 w-full h-full pointer-events-none z-10 transform scale-x-[-1]"
    />
  );
}
