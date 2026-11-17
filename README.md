# Real-Time Indian Sign Language Recognition and Speech Conversion System

An AI-powered assistive communication system designed for real-time recognition of Indian Sign Language (ISL) gestures from live webcam video feeds, dynamic sentence assembly, and synthesized speech audio playback.

Developed for university AI/ML engineering submission, technical demonstration, viva examination, and portfolio review.

---

## 1. System Overview & Architecture

```
[Webcam Stream] 
       │
       ▼
[MediaPipe Holistic (CV)] ──► Extracts 3D Hand (126) + Upper Body Pose (99) Landmarks
       │
       ▼
[Spatial & Temporal Normalization] ──► Wrist-anchored, Scale-invariant, 30-frame sequence buffer
       │
       ▼
[WebSocket Client (React)] ──► Real-time JSON stream over /ws/recognition
       │
       ▼
[FastAPI Backend Engine] ──► In-memory PyTorch BiLSTM Deep Learning Model
       │
       ▼
[Gesture Smoothing & Confidence Filter] ──► Temporal debounce, thresholding, unknown gesture filter
       │
       ▼
[Sentence Builder & TTS Engine] ──► Sign sequence concatenation + Web Speech API audio output
       │
       ▼
[PostgreSQL Database] ──► Session history, predictions, user preferences
```

---

## 2. Technology Stack

- **Operating System:** Windows 10/11
- **Python Environment:** Python 3.11 (64-bit)
- **Computer Vision:** OpenCV (`opencv-python`), MediaPipe Holistic
- **Deep Learning:** PyTorch (CPU-optimized, BiLSTM / GRU architecture)
- **Backend API:** FastAPI, Uvicorn, WebSockets, Pydantic v2
- **Database:** PostgreSQL (with SQLAlchemy 2.0 Async ORM; SQLite fallback for local test)
- **Frontend SPA:** React 18, Vite, TailwindCSS / Accessible UI
- **Speech Synthesis:** Web Speech API (`SpeechSynthesisUtterance`)
- **Dataset:** INCLUDE / INCLUDE-50 Indian Sign Language Dataset

---

## 3. Project Directory Structure

```
ISL-Recognition-System/
├── frontend/                  # React + Vite Client Application
│   ├── public/                # Static assets, icons
│   ├── src/
│   │   ├── components/        # WebcamCapture, LandmarkOverlay, SpeechControls, etc.
│   │   ├── pages/             # Home, LiveRecognition, Dashboard, History, About
│   │   ├── hooks/             # useWebcam, useWebSocket, useSpeechSynthesis
│   │   ├── services/          # API & WebSocket client
│   │   ├── utils/             # Coordinate transforms, helpers
│   │   ├── App.jsx            # Application routing & layout
│   │   └── main.jsx           # React DOM root
│   └── package.json
│
├── backend/                   # FastAPI REST & WebSocket Server
│   ├── app/
│   │   ├── api/               # REST router endpoints & WebSocket handlers
│   │   ├── services/          # ML inference service, sentence builder, session manager
│   │   ├── database/          # SQLAlchemy models, database connection & migrations
│   │   ├── schemas/           # Pydantic request/response validation schemas
│   │   ├── main.py            # FastAPI application entrypoint
│   │   └── config.py          # Environment settings
│   └── requirements.txt
│
├── ml/                        # Machine Learning Pipeline
│   ├── dataset/
│   │   ├── raw/               # Downloaded raw video files (.mp4)
│   │   ├── processed/         # Normalized numerical sequences (.npy)
│   │   ├── metadata/          # Dataset metadata & signer split CSVs
│   │   └── splits/            # Train, validation, test index splits
│   ├── preprocessing/
│   │   ├── extract_landmarks.py # MediaPipe Holistic feature extraction
│   │   ├── normalize.py       # Spatial coordinate & temporal normalization
│   │   ├── create_sequences.py# Batch video-to-sequence processor
│   │   └── webcam_test.py     # Standalone camera & FPS benchmark
│   ├── models/                # PyTorch architectures (BiLSTM, GRU, LSTM baseline)
│   ├── training/              # Training loop, validation, metrics, loss curves
│   ├── inference/             # Real-time sequence prediction & smoothing
│   └── saved_models/          # Trained weights (.pt), metadata, class mappings
│
├── tests/                     # Automated unit and integration test suite
├── docs/                      # Academic report, UML diagrams, viva presentation
├── verify_environment.py      # Automated environment & hardware verification suite
├── DEVELOPMENT_STATUS.md      # Live phase progress tracker
├── docker-compose.yml         # Containerized local setup
├── .env.example               # Environment variable templates
└── .gitignore                 # Binary, checkpoint, and secret exclusions
```

---

## 4. Getting Started (Phase 1 Setup)

### Prerequisites
- Python 3.11 installed
- Node.js 18+ and npm installed
- Git installed

### Python Environment Setup
```powershell
# Create Python 3.11 virtual environment
uv venv --python 3.11 .venv

# Activate environment
.\.venv\Scripts\activate

# Install backend & ML dependencies
pip install -r backend/requirements.txt
```

### Verification Suite
Run the automated environment validation script:
```powershell
python verify_environment.py
```

Test webcam and landmark extraction latency (headless mode):
```powershell
python -m ml.preprocessing.webcam_test --headless --max_frames 30
```

---

## 5. Dataset Information

The system uses the **INCLUDE-50 / INCLUDE** dataset recorded by St. Joseph's College of Engineering and Indian signers:
- **Hugging Face Hub:** `manojkumarcs/INCLUDE_Dataset`
- **Official Portal:** `https://cs.rkmvu.ac.in/~isl/`
- **Signer Independence:** Video samples from distinct signers are partitioned across train, validation, and test splits to evaluate real-world generalization.

---

## 6. Academic Team Organization

- **Member 1 (ML / Data):** Dataset acquisition, sequence extraction, model architecture design (BiLSTM/GRU), training, hyperparameter tuning, and metric evaluation.
- **Member 2 (Computer Vision):** MediaPipe Holistic integration, landmark normalization, spatial/temporal feature pipelines, and real-time streaming buffers.
- **Member 3 (Full-Stack & Integration):** FastAPI REST/WebSocket server, React frontend, Web Speech API integration, PostgreSQL storage, and cloud deployment.
