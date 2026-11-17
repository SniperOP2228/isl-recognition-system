# Project Development Status
## Real-Time Indian Sign Language Recognition and Speech Conversion System

**Current Date & Time:** 2026-11-17 15:36 IST  
**Target Environment:** Windows 10/11, Python 3.11, React + Vite, FastAPI, PyTorch (CPU-optimized), OpenCV, MediaPipe, PostgreSQL  
**Current Phase:** PHASE 1 — Environment Setup & Project Structure Verification  
**Repository Branch:** `main`

---

## 1. Phase Progress Checklist

- [x] **Workspace Inspection:** Verified clean initialization at `d:\CSE 471`.
- [x] **Runtime Environment Verification:**
  - Python: CPython 3.11.15 validated (via Astral `uv` toolchain, avoiding incompatible system 3.14).
  - Node.js: `v24.21.0` verified.
  - npm: `11.19.0` verified.
  - Git: `2.56.0.windows.4` initialized on branch `main`.
  - Available Storage: C: ~213 GB free, D: ~74 GB free.
- [x] **Monorepo Directory Structure:**
  - `frontend/` (React + Vite SPA)
  - `backend/` (FastAPI REST & WebSocket server)
  - `ml/` (Dataset, Preprocessing, Models, Training, Inference, Checkpoints)
  - `tests/` (Automated unit and integration test suite)
  - `docs/` (Academic documentation, UML, SRS, viva slides)
- [x] **Version Control & Artifact Hygiene:**
  - `.gitignore` created: excludes heavy `.venv`, raw videos, large `.pt` model weights, secrets.
  - `.gitkeep` files placed in raw, processed, and model checkpoint folders.
  - `.env.example` created for multi-environment orchestration.
  - `docker-compose.yml` created for containerized local services.
- [x] **Core Preprocessing & Verification Scripts:**
  - `verify_environment.py`: Multi-component self-test suite (Python, OpenCV, MediaPipe, PyTorch, Backend, Webcam).
  - `ml/preprocessing/normalize.py`: Spatial normalization (wrist-centered, scale invariant) & uniform temporal resampling.
  - `ml/preprocessing/extract_landmarks.py`: MediaPipe Holistic 3D feature extractor (hands + pose = 225 dims or hands = 126 dims).
  - `ml/preprocessing/create_sequences.py`: Video-to-sequence processor with signer-independent split partitioner.
  - `ml/preprocessing/webcam_test.py`: Real-time camera & synthetic stream latency, FPS, and buffer tester.
- [ ] **Package Installations:**
  - PyTorch CPU (`torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`): Installed successfully.
  - OpenCV & MediaPipe: In progress.
  - Backend dependencies (FastAPI, Uvicorn, SQLAlchemy, WebSockets): Next step.
  - Frontend scaffolding: Phase 8 / Phase 1 setup.

---

## 2. Technical Decisions & Architectural Rationale

1. **Python 3.11 Selection:**  
   The host machine default Python is 3.14.7, which lacks binary wheels for MediaPipe and PyTorch. We isolated the project to a dedicated Python 3.11.15 virtual environment (`.venv`) ensuring stable C-extension ABI compatibility.
2. **CPU-Optimized PyTorch Build:**  
   Using PyTorch CPU wheels (`+cpu`) to avoid requiring NVIDIA CUDA hardware while maintaining efficient matrix computation for BiLSTM/GRU architectures.
3. **Feature Dimensionality Strategy:**  
   - Hand landmarks: 21 keypoints × 3 (x, y, z) × 2 hands = 126 features.
   - Pose upper body landmarks: 33 keypoints × 3 = 99 features.
   - Total feature vector per frame = 225 features (or 126 hands-only mode).
   - Temporal sequence window: Fixed 30 frames (~1.0s at 30 FPS).
4. **Signer Independence:**  
   Sign language datasets frequently overfit to specific signers' background, clothing, and body proportions. The partitioner enforces signer-independent splits across train, validation, and test partitions.

---

## 3. Immediate Next Actions

1. Complete OpenCV, MediaPipe, and backend dependency installation in `.venv`.
2. Run `verify_environment.py` and `webcam_test.py --headless`.
3. Scaffold the React + Vite frontend skeleton.
4. Prepare Phase 1 verification summary report for approval.
