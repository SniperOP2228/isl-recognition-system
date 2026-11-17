"""
Webcam and MediaPipe Holistic Real-Time Verification
Tests camera streaming, landmark extraction latency, FPS, and sequence buffering.
Supports both GUI window and headless automated test mode.
"""

import sys
import os
import time
import argparse
import collections
import cv2
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

def run_webcam_test(camera_idx=0, max_frames=None, headless=False):
    print("=" * 60)
    print("ISL Computer Vision & MediaPipe Webcam Verification")
    print("=" * 60)
    
    from ml.preprocessing.extract_landmarks import ISLLandmarkExtractor
    
    extractor = ISLLandmarkExtractor(include_pose=True)
    cap = cv2.VideoCapture(camera_idx)
    
    if not cap.isOpened():
        print(f"[WARN] Camera index {camera_idx} could not be opened.")
        print("       In headless or remote environments, virtual/synthetic frames will be tested.")
        test_synthetic_stream(extractor)
        extractor.close()
        return True

    print(f"[INFO] Camera {camera_idx} opened successfully.")
    print("[INFO] Press 'q' to quit.")
    
    frame_count = 0
    start_time = time.time()
    fps_history = collections.deque(maxlen=30)
    buffer = collections.deque(maxlen=30)
    
    try:
        while True:
            t0 = time.time()
            ret, frame = cap.read()
            if not ret:
                print("[WARN] Failed to read frame from webcam.")
                break
                
            frame_count += 1
            # Mirror frame for natural interaction
            frame = cv2.flip(frame, 1)
            
            # Extract landmarks
            res = extractor.process_frame(frame, normalize=True)
            buffer.append(res["features"])
            
            # FPS calculation
            t1 = time.time()
            latency_ms = (t1 - t0) * 1000.0
            fps_history.append(1.0 / max(1e-4, (t1 - t0)))
            avg_fps = sum(fps_history) / len(fps_history)
            
            # Status text
            lh_status = "Detected" if res["left_hand_detected"] else "None"
            rh_status = "Detected" if res["right_hand_detected"] else "None"
            
            if not headless:
                annotated = extractor.draw_landmarks(frame, res["results"])
                # Display HUD overlay
                cv2.rectangle(annotated, (10, 10), (380, 130), (0, 0, 0), -1)
                cv2.putText(annotated, f"ISL CV Test - FPS: {avg_fps:.1f} ({latency_ms:.1f}ms)", (20, 35),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.putText(annotated, f"Left Hand:  {lh_status}", (20, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                cv2.putText(annotated, f"Right Hand: {rh_status}", (20, 85),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                cv2.putText(annotated, f"Buffer: {len(buffer)}/30 | Feat dim: {len(res['features'])}", (20, 110),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
                
                cv2.imshow("ISL Real-Time Webcam Test", annotated)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                if frame_count % 10 == 0:
                    print(f"Frame {frame_count:03d} | FPS: {avg_fps:.1f} | Latency: {latency_ms:.1f}ms | LH: {lh_status} | RH: {rh_status}")

            if max_frames and frame_count >= max_frames:
                print(f"[INFO] Reached requested limit of {max_frames} frames.")
                break

    finally:
        cap.release()
        if not headless:
            cv2.destroyAllWindows()
        extractor.close()
        
    total_elapsed = time.time() - start_time
    print(f"\n[SUMMARY] Processed {frame_count} frames in {total_elapsed:.2f}s ({frame_count/max(1e-4, total_elapsed):.1f} avg FPS)")
    return True

def test_synthetic_stream(extractor, n_frames=30):
    """
    Tests pipeline using synthetic camera frames for verification
    when no physical webcam is connected to the environment.
    """
    print("[INFO] Running synthetic frame landmark verification...")
    blank = np.zeros((480, 640, 3), dtype=np.uint8)
    for i in range(n_frames):
        res = extractor.process_frame(blank, normalize=True)
        assert len(res["features"]) == 225
    print(f"[PASS] Synthetic stream processed {n_frames} frames successfully. Feature dimension verified: 225.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Real-time webcam verification for ISL")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device index")
    parser.add_argument("--max_frames", type=int, default=None, help="Stop after N frames")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window for automated testing")
    args = parser.parse_args()
    run_webcam_test(camera_idx=args.camera, max_frames=args.max_frames, headless=args.headless)
