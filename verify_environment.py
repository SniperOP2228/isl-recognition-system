"""
Environment and Hardware Verification Script
Real-Time Indian Sign Language Recognition System
"""

import sys
import platform
import os

def check_python():
    print("=" * 60)
    print("1. Python Environment Check")
    print("=" * 60)
    ver = sys.version_info
    print(f"Python executable: {sys.executable}")
    print(f"Python version:    {ver.major}.{ver.minor}.{ver.micro}")
    print(f"OS Platform:       {platform.system()} {platform.release()} ({platform.machine()})")
    if ver.major == 3 and ver.minor == 11:
        print("[PASS] Python 3.11 environment validated.")
        return True
    else:
        print(f"[WARN] Recommended version is Python 3.11, current is {ver.major}.{ver.minor}.{ver.micro}")
        return False

def check_opencv():
    print("\n" + "=" * 60)
    print("2. OpenCV Verification")
    print("=" * 60)
    try:
        import cv2
        import numpy as np
        print(f"[PASS] OpenCV installed: version {cv2.__version__}")
        # Test basic image matrix creation and drawing
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(img, "ISL Verification", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        assert img.shape == (480, 640, 3)
        print("[PASS] OpenCV matrix operations functional.")
        return True
    except Exception as e:
        print(f"[FAIL] OpenCV check failed: {e}")
        return False

def check_mediapipe():
    print("\n" + "=" * 60)
    print("3. MediaPipe Verification")
    print("=" * 60)
    try:
        import mediapipe as mp
        print(f"[PASS] MediaPipe installed: version {mp.__version__}")
        
        # Test ISLLandmarkExtractor (supports Tasks API and Solutions API)
        from ml.preprocessing.extract_landmarks import ISLLandmarkExtractor
        extractor = ISLLandmarkExtractor(include_pose=True)
        import numpy as np
        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        res = extractor.process_frame(dummy_frame)
        assert len(res["features"]) == 225
        extractor.close()
        print(f"[PASS] MediaPipe landmark extractor validated. Extracted {len(res['features'])} feature vector successfully.")
        return True
    except Exception as e:
        print(f"[FAIL] MediaPipe check failed: {e}")
        return False

def check_pytorch():
    print("\n" + "=" * 60)
    print("4. PyTorch & Deep Learning Stack Verification")
    print("=" * 60)
    try:
        import torch
        import torch.nn as nn
        print(f"[PASS] PyTorch installed: version {torch.__version__}")
        print(f"CUDA available: {torch.cuda.is_available()} (CPU execution is default & optimized)")
        
        # Test basic tensor operation and BiLSTM layer
        x = torch.randn(2, 30, 126) # batch_size=2, seq_len=30, features=126
        lstm = nn.LSTM(input_size=126, hidden_size=64, num_layers=2, batch_first=True, bidirectional=True)
        out, _ = lstm(x)
        assert out.shape == (2, 30, 128)
        print(f"[PASS] PyTorch BiLSTM feed-forward verification passed. Output shape: {out.shape}")
        return True
    except Exception as e:
        print(f"[FAIL] PyTorch check failed: {e}")
        return False

def check_backend_deps():
    print("\n" + "=" * 60)
    print("5. Backend Framework Dependencies Verification")
    print("=" * 60)
    deps = ["fastapi", "uvicorn", "pydantic", "sqlalchemy", "websockets"]
    all_passed = True
    for dep in deps:
        try:
            mod = __import__(dep)
            ver = getattr(mod, "__version__", "unknown")
            print(f"[PASS] {dep} installed: version {ver}")
        except Exception as e:
            print(f"[FAIL] {dep} could not be imported: {e}")
            all_passed = False
    return all_passed

def check_webcam():
    print("\n" + "=" * 60)
    print("6. Webcam Hardware Access Check")
    print("=" * 60)
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("[INFO] Camera index 0 could not be opened (no physical webcam connected or permission denied in this shell).")
            print("       Webcam access will be handled via browser MediaDevices API in the React frontend.")
            cap.release()
            return True
        ret, frame = cap.read()
        cap.release()
        if ret:
            print(f"[PASS] Webcam 0 accessed successfully. Frame resolution: {frame.shape[1]}x{frame.shape[0]}")
        else:
            print("[INFO] Webcam opened but returned empty frame. Normal for headless/virtualized sessions.")
        return True
    except Exception as e:
        print(f"[WARN] Webcam probe encountered: {e}")
        return True

def main():
    print("=" * 60)
    print("REAL-TIME INDIAN SIGN LANGUAGE RECOGNITION SYSTEM")
    print("PHASE 1: ENVIRONMENT & HARDWARE VERIFICATION SUITE")
    print("=" * 60)
    
    results = {
        "Python 3.11": check_python(),
        "OpenCV": check_opencv(),
        "MediaPipe": check_mediapipe(),
        "PyTorch": check_pytorch(),
        "Backend Dependencies": check_backend_deps(),
        "Webcam Probing": check_webcam()
    }
    
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    all_ok = True
    for name, status in results.items():
        state_str = "PASSED" if status else "FAILED"
        print(f"{name:<25}: {state_str}")
        if not status:
            all_ok = False
            
    print("=" * 60)
    if all_ok:
        print(">> ALL PHASE 1 ENVIRONMENT CHECKS PASSED.")
    else:
        print(">> SOME CHECKS FAILED. PLEASE REVIEW LOGS ABOVE.")
    print("=" * 60)
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
