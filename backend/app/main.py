"""
FastAPI Real-Time ISL Recognition & Speech Conversion Server
Provides REST endpoints and WebSocket stream for live landmark sequence inference.
Supports live camera frame streaming via MediaPipe Holistic and PyTorch BiLSTM classification.
"""

import os
import sys
import time
import base64
import glob
import logging
from contextlib import asynccontextmanager
from typing import List, Dict, Any, Optional

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, delete

from backend.app.config import settings
from backend.app.database.connection import init_db, get_db
from backend.app.database.models import Prediction as DBPrediction, Sentence as DBSentence, ModelVersion as DBModelVersion
from ml.inference.realtime_predictor import RealTimeISLPredictor
from ml.preprocessing.extract_landmarks import ISLLandmarkExtractor

# Structured logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("isl_backend")

# Global instances
predictor: Optional[RealTimeISLPredictor] = None
extractor: Optional[ISLLandmarkExtractor] = None

# In-memory session history store (fallback & rapid access)
in_memory_history: List[Dict[str, Any]] = []

# ----------------- Lifespan (Startup/Shutdown) -----------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    global predictor, extractor
    logger.info("Initializing ISL Recognition Backend...")
    
    # Initialize Database Schema
    try:
        await init_db()
        logger.info("Database schema initialized.")
    except Exception as e:
        logger.warning(f"Database initialization warning: {e}")

    # Load Deep Learning Predictor
    try:
        predictor = RealTimeISLPredictor(
            model_path=settings.MODEL_PATH,
            metadata_path=settings.MODEL_METADATA_PATH,
            confidence_threshold=settings.CONFIDENCE_THRESHOLD,
            sequence_length=settings.SEQUENCE_LENGTH
        )
        logger.info(f"ISL Predictor initialized. Loaded: {predictor.is_loaded}, Classes: {len(predictor.classes)}")
    except Exception as e:
        logger.error(f"Failed to initialize ISL Predictor: {e}")
        predictor = RealTimeISLPredictor()

    # Load MediaPipe Holistic Landmark Extractor for real-time video frames
    try:
        extractor = ISLLandmarkExtractor()
        logger.info("MediaPipe Holistic Landmark Extractor initialized successfully.")
    except Exception as e:
        logger.warning(f"MediaPipe extractor initialization note: {e}")

    yield
    logger.info("Shutting down ISL Recognition Backend...")

# ----------------- Application Setup -----------------
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Real-Time Indian Sign Language Recognition & Speech Conversion API with PyTorch deep learning and MediaPipe landmark integration.",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- Request / Response Schemas -----------------
class SequenceInput(BaseModel):
    sequence: List[List[float]] = Field(..., description="Array of shape (30, 225)")
    user_consent: Optional[bool] = Field(default=False, description="Explicit user consent to store prediction for history")

class FrameImageInput(BaseModel):
    image: str = Field(..., description="Base64-encoded JPEG/PNG frame from webcam")
    user_consent: Optional[bool] = Field(default=False)

class PredictionResponse(BaseModel):
    predicted_sign: str
    confidence: float
    class_id: int
    status: str
    emitted: bool = False
    latency_ms: Optional[float] = None
    landmarks: Optional[Dict[str, Any]] = None
    timestamp: Optional[float] = None

class SentenceCreate(BaseModel):
    raw_sign_sequence: str = Field(..., description="Raw signs sequence, e.g. 'HELLO THANK_YOU'")
    spoken_sentence: Optional[str] = Field(None, description="English translated or spoken sentence")
    user_consent: Optional[bool] = Field(default=False, description="User consent to persist")

class HistoryItem(BaseModel):
    id: int
    timestamp: float
    predicted_sign: str
    confidence: float
    status: str

# ----------------- REST Endpoints -----------------
@app.get("/", tags=["General"])
def read_root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "status": "online",
        "docs_url": "/docs",
        "supported_classes": len(predictor.classes) if predictor else 0
    }

@app.get("/api/health", tags=["Monitoring"])
def health_check():
    is_loaded = predictor.is_loaded if predictor else False
    classes_cnt = len(predictor.classes) if predictor else 0
    arch = predictor.model.__class__.__name__ if (predictor and predictor.model) else "None"
    return {
        "status": "healthy",
        "model_loaded": is_loaded,
        "architecture": arch,
        "supported_classes": classes_cnt,
        "sequence_length": settings.SEQUENCE_LENGTH,
        "feature_dim": settings.FEATURE_DIM,
        "confidence_threshold": settings.CONFIDENCE_THRESHOLD,
        "mediapipe_ready": extractor is not None
    }

@app.get("/api/classes", tags=["Inference"])
def get_classes():
    classes_list = predictor.classes if predictor else []
    return {
        "classes": classes_list,
        "total": len(classes_list)
    }

@app.get("/api/samples", tags=["Inference"])
def list_available_samples():
    """Lists available pre-recorded authentic sample signs for 1-click testing."""
    sample_dirs = glob.glob("ml/dataset/processed/*")
    classes = [os.path.basename(d) for d in sample_dirs if os.path.isdir(d) and len(glob.glob(os.path.join(d, "*.npy"))) > 0]
    return {
        "samples": sorted(classes),
        "total": len(classes)
    }

@app.get("/api/sample/{class_name}", tags=["Inference"])
def get_sample_sequence(class_name: str):
    """Returns a pre-recorded authentic sequence for testing any sign."""
    class_name = class_name.strip()
    files = glob.glob(f"ml/dataset/processed/{class_name}/*.npy")
    if not files:
        raise HTTPException(status_code=404, detail=f"No sample sequence found for class '{class_name}'.")
    seq = np.load(files[0])
    return {
        "class_name": class_name,
        "sequence": seq.tolist(),
        "shape": list(seq.shape)
    }

@app.post("/api/predict", response_model=PredictionResponse, tags=["Inference"])
async def predict_sign(payload: SequenceInput, db: AsyncSession = Depends(get_db)):
    if not predictor:
        raise HTTPException(status_code=503, detail="Inference engine is initializing.")
    
    seq = payload.sequence
    if len(seq) == 0:
        raise HTTPException(status_code=400, detail="Empty sequence provided.")

    t0 = time.time()
    result = predictor.predict_sequence(seq, apply_smoother=False)
    latency_ms = result.get("latency_ms", round((time.time() - t0) * 1000.0, 2))
    
    response = {
        "predicted_sign": result["predicted_sign"],
        "confidence": result["confidence"],
        "class_id": result["class_id"],
        "status": result["status"],
        "emitted": result.get("emitted", False),
        "latency_ms": latency_ms,
        "timestamp": time.time()
    }

    # Record in history if recognized and emitted
    if result["status"] == "recognized" and result.get("emitted", False):
        record = {
            "id": len(in_memory_history) + 1,
            "timestamp": time.time(),
            "predicted_sign": result["predicted_sign"],
            "confidence": result["confidence"],
            "status": result["status"]
        }
        in_memory_history.append(record)

        if payload.user_consent:
            try:
                db_pred = DBPrediction(
                    predicted_sign=result["predicted_sign"],
                    confidence=result["confidence"],
                    class_id=result["class_id"],
                    latency_ms=latency_ms,
                    status=result["status"]
                )
                db.add(db_pred)
                await db.commit()
            except Exception as e:
                logger.warning(f"Could not persist prediction to database: {e}")

    return response

@app.post("/api/predict_frame", response_model=PredictionResponse, tags=["Inference"])
def predict_single_frame_image(payload: FrameImageInput):
    """Accepts a base64 webcam frame, runs MediaPipe extraction, updates buffer and predicts."""
    if not predictor or not extractor:
        raise HTTPException(status_code=503, detail="Predictor or Landmark Extractor is not ready.")

    b64_str = payload.image
    if "," in b64_str:
        b64_str = b64_str.split(",", 1)[1]

    try:
        raw_bytes = base64.b64decode(b64_str)
        nparr = np.frombuffer(raw_bytes, np.uint8)
        frame_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid base64 image data: {e}")

    if frame_bgr is None:
        raise HTTPException(status_code=400, detail="Could not decode image frame.")

    t0 = time.time()
    lm_res = extractor.process_frame(frame_bgr, normalize=True)
    features = lm_res["features"]
    
    landmarks_out = {
        "left_hand": lm_res["left_hand"].tolist() if lm_res.get("left_hand_detected") else None,
        "right_hand": lm_res["right_hand"].tolist() if lm_res.get("right_hand_detected") else None
    }

    result = predictor.add_frame_and_predict(features)
    latency_ms = round((time.time() - t0) * 1000.0, 2)

    if result is None:
        return {
            "predicted_sign": "BUFFERING",
            "confidence": 0.0,
            "class_id": -1,
            "status": "buffering",
            "emitted": False,
            "latency_ms": latency_ms,
            "landmarks": landmarks_out,
            "timestamp": time.time()
        }

    return {
        "predicted_sign": result["predicted_sign"],
        "confidence": result["confidence"],
        "class_id": result["class_id"],
        "status": result["status"],
        "emitted": result.get("emitted", False),
        "latency_ms": latency_ms,
        "landmarks": landmarks_out,
        "timestamp": time.time()
    }

@app.post("/api/sentence", tags=["Sentence Construction"])
async def save_sentence(payload: SentenceCreate, db: AsyncSession = Depends(get_db)):
    """Saves constructed sign sequence and spoken sentence."""
    if payload.user_consent:
        try:
            db_sentence = DBSentence(
                raw_sign_sequence=payload.raw_sign_sequence,
                spoken_sentence=payload.spoken_sentence or payload.raw_sign_sequence
            )
            db.add(db_sentence)
            await db.commit()
            return {"status": "persisted", "id": db_sentence.id}
        except Exception as e:
            logger.warning(f"Failed to persist sentence: {e}")
            return {"status": "in_memory_only"}
    return {"status": "not_stored_no_consent"}

@app.get("/api/history", tags=["History"])
async def get_history(limit: int = Query(50, ge=1, le=500), db: AsyncSession = Depends(get_db)):
    """Returns recent recognition history from database or memory fallback."""
    try:
        query = select(DBPrediction).order_by(desc(DBPrediction.created_at)).limit(limit)
        result = await db.execute(query)
        db_records = result.scalars().all()
        if db_records:
            return {
                "source": "database",
                "history": [
                    {
                        "id": r.id,
                        "timestamp": r.created_at.timestamp() if r.created_at else time.time(),
                        "predicted_sign": r.predicted_sign,
                        "confidence": r.confidence,
                        "status": r.status
                    }
                    for r in db_records
                ],
                "total": len(db_records)
            }
    except Exception:
        pass

    return {
        "source": "memory",
        "history": in_memory_history[-limit:],
        "total": len(in_memory_history)
    }

@app.delete("/api/history", tags=["History"])
async def clear_history(db: AsyncSession = Depends(get_db)):
    """Clears all stored recognition records."""
    in_memory_history.clear()
    try:
        await db.execute(delete(DBPrediction))
        await db.execute(delete(DBSentence))
        await db.commit()
    except Exception as e:
        logger.warning(f"DB clear warning: {e}")
    return {"message": "Recognition and sentence history cleared successfully."}

# ----------------- WebSocket Real-Time Endpoint -----------------
@app.websocket("/ws/recognition")
async def websocket_recognition_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("Real-time WebSocket client connected.")
    try:
        while True:
            data = await websocket.receive_json()
            landmarks_out = None
            t0 = time.time()

            # Handle 1: Direct webcam image frame (Base64 JPEG)
            if "image" in data:
                b64_str = data["image"]
                if "," in b64_str:
                    b64_str = b64_str.split(",", 1)[1]
                try:
                    raw_bytes = base64.b64decode(b64_str)
                    nparr = np.frombuffer(raw_bytes, np.uint8)
                    frame_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                except Exception:
                    frame_bgr = None

                if frame_bgr is not None and extractor is not None:
                    lm_res = extractor.process_frame(frame_bgr, normalize=True)
                    features = lm_res["features"]
                    landmarks_out = {
                        "left_hand": lm_res["left_hand"].tolist() if lm_res.get("left_hand_detected") else None,
                        "right_hand": lm_res["right_hand"].tolist() if lm_res.get("right_hand_detected") else None
                    }
                    result = predictor.add_frame_and_predict(features) if predictor else None
                    latency_ms = round((time.time() - t0) * 1000.0, 2)
                    
                    if result is None:
                        # Buffering frames (fewer than 30 accumulated)
                        await websocket.send_json({
                            "predicted_sign": "BUFFERING",
                            "confidence": 0.0,
                            "class_id": -1,
                            "status": "buffering",
                            "emitted": False,
                            "latency_ms": latency_ms,
                            "landmarks": landmarks_out,
                            "buffer_len": len(predictor.frame_buffer) if predictor else 0,
                            "timestamp": time.time()
                        })
                        continue
                else:
                    result = {
                        "predicted_sign": "UNKNOWN", "confidence": 0.0, "class_id": -1, "status": "frame_decode_error", "emitted": False
                    }
                    latency_ms = round((time.time() - t0) * 1000.0, 2)

            # Handle 2: Pre-computed sequence array
            elif "sequence" in data:
                sequence = data.get("sequence", [])
                result = predictor.predict_sequence(sequence, apply_smoother=False) if predictor else {
                    "predicted_sign": "STANDBY", "confidence": 0.0, "class_id": -1, "status": "initializing", "emitted": False
                }
                latency_ms = round((time.time() - t0) * 1000.0, 2)

            # Handle 3: Pre-computed single frame feature vector
            elif "frame" in data:
                frame = data.get("frame", [])
                result = predictor.add_frame_and_predict(frame) if predictor else None
                if result is None:
                    await websocket.send_json({
                        "predicted_sign": "BUFFERING",
                        "confidence": 0.0,
                        "class_id": -1,
                        "status": "buffering",
                        "emitted": False,
                        "latency_ms": 0.1,
                        "timestamp": time.time()
                    })
                    continue
                latency_ms = round((time.time() - t0) * 1000.0, 2)
            else:
                await websocket.send_json({
                    "predicted_sign": "UNKNOWN",
                    "confidence": 0.0,
                    "class_id": -1,
                    "status": "invalid_payload",
                    "emitted": False,
                    "timestamp": time.time()
                })
                continue

            response = {
                "predicted_sign": result["predicted_sign"],
                "confidence": result["confidence"],
                "class_id": result["class_id"],
                "status": result["status"],
                "emitted": result.get("emitted", False),
                "latency_ms": latency_ms,
                "top_predictions": result.get("top_predictions", []),
                "landmarks": landmarks_out,
                "timestamp": time.time()
            }

            if result.get("status") in ("recognized", "stabilizing"):
                logger.info(f"[LIVE] sign={result['predicted_sign']} conf={result['confidence']} status={result['status']}")

            if result["status"] == "recognized" and result.get("emitted", False):
                in_memory_history.append({
                    "id": len(in_memory_history) + 1,
                    "timestamp": time.time(),
                    "predicted_sign": result["predicted_sign"],
                    "confidence": result["confidence"],
                    "status": result["status"]
                })

            await websocket.send_json(response)

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected gracefully.")
    except Exception as e:
        logger.error(f"WebSocket processing error: {e}")
        try:
            await websocket.close()
        except Exception:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
