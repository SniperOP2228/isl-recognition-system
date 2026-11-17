"""
FastAPI Real-Time ISL Recognition & Speech Conversion Server
Provides REST endpoints and WebSocket stream for live landmark sequence inference.
"""

import time
import logging
from contextlib import asynccontextmanager
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.config import settings

# Structured logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("isl_backend")

# In-memory session history store (backed by DB in Phase 11)
history_records = []

# Model inference placeholder/state
class MockOrRealInferenceEngine:
    def __init__(self):
        self.is_loaded = False
        self.classes = [
            "HELLO", "THANK_YOU", "PLEASE", "YES", "NO",
            "GOOD_MORNING", "HELP", "NAME", "WHAT", "HOW"
        ]
        self.feature_dim = settings.FEATURE_DIM
        self.sequence_length = settings.SEQUENCE_LENGTH

    def load_model(self, model_path: str):
        logger.info(f"Checking model weights at: {model_path}")
        # Will load PyTorch state dict if file exists
        import os
        if os.path.exists(model_path):
            try:
                import torch
                # In Phase 5/6 real PyTorch model is loaded
                logger.info(f"Model file found at {model_path}. Loading weights...")
                self.is_loaded = True
            except Exception as e:
                logger.warning(f"Could not load torch model: {e}")
                self.is_loaded = False
        else:
            logger.info("Trained model checkpoint not yet generated. Ready for training phase.")
            self.is_loaded = False

    def predict(self, sequence: List[List[float]]) -> Dict[str, Any]:
        """
        Inference on (30, feature_dim) sequence.
        Returns predicted sign, confidence, and status.
        """
        import numpy as np
        arr = np.array(sequence, dtype=np.float32)
        
        # Validation checks
        if arr.ndim != 2:
            return {"predicted_sign": "UNKNOWN", "confidence": 0.0, "class_id": -1, "status": "invalid_shape"}
            
        # Check if all zeros (no hands detected)
        if np.all(arr == 0):
            return {"predicted_sign": "NO_HANDS", "confidence": 0.0, "class_id": -1, "status": "no_hands"}

        # If model is loaded, run real PyTorch tensor inference
        # Otherwise return unknown/ready status
        return {
            "predicted_sign": "UNKNOWN",
            "confidence": 0.50,
            "class_id": 0,
            "status": "model_ready_for_weights"
        }

engine = MockOrRealInferenceEngine()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing ISL Recognition Backend...")
    engine.load_model(settings.MODEL_PATH)
    logger.info(f"Supported classes count: {len(engine.classes)}")
    yield
    logger.info("Shutting down ISL Recognition Backend...")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- Schemas -----------------
class SequenceInput(BaseModel):
    sequence: List[List[float]] = Field(..., description="Array of shape (sequence_length, feature_dim)")

class PredictionResponse(BaseModel):
    predicted_sign: str
    confidence: float
    class_id: int
    status: str
    latency_ms: Optional[float] = None

class HistoryItem(BaseModel):
    id: int
    timestamp: float
    predicted_sign: str
    confidence: float
    sentence: Optional[str] = None

# ----------------- REST Endpoints -----------------
@app.get("/")
def read_root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "online",
        "docs": "/docs"
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": engine.is_loaded,
        "supported_classes": len(engine.classes),
        "sequence_length": settings.SEQUENCE_LENGTH,
        "feature_dim": settings.FEATURE_DIM
    }

@app.get("/api/classes")
def get_classes():
    return {
        "classes": engine.classes,
        "total": len(engine.classes)
    }

@app.post("/api/predict", response_model=PredictionResponse)
def predict_sign(payload: SequenceInput):
    t0 = time.time()
    seq = payload.sequence
    if len(seq) == 0:
        raise HTTPException(status_code=400, detail="Empty sequence provided.")
    
    result = engine.predict(seq)
    result["latency_ms"] = round((time.time() - t0) * 1000.0, 2)
    
    # Record history if recognized
    if result["status"] == "recognized":
        history_records.append({
            "id": len(history_records) + 1,
            "timestamp": time.time(),
            "predicted_sign": result["predicted_sign"],
            "confidence": result["confidence"],
            "sentence": None
        })
        
    return result

@app.get("/api/history")
def get_history(limit: int = Query(50, ge=1, le=500)):
    return {
        "history": history_records[-limit:],
        "total": len(history_records)
    }

@app.delete("/api/history")
def clear_history():
    history_records.clear()
    return {"message": "Recognition history cleared successfully."}

# ----------------- WebSocket Real-Time Endpoint -----------------
@app.websocket("/ws/recognition")
async def websocket_recognition_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("Real-time WebSocket client connected.")
    try:
        while True:
            # Expecting JSON frame payload: {"sequence": [[...]], "timestamp": ...}
            data = await websocket.receive_json()
            sequence = data.get("sequence", [])
            
            t0 = time.time()
            result = engine.predict(sequence)
            latency = (time.time() - t0) * 1000.0
            
            response = {
                "predicted_sign": result["predicted_sign"],
                "confidence": result["confidence"],
                "class_id": result["class_id"],
                "status": result["status"],
                "latency_ms": round(latency, 2),
                "timestamp": time.time()
            }
            await websocket.send_json(response)
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected gracefully.")
    except Exception as e:
        logger.error(f"WebSocket processing error: {e}")
        try:
            await websocket.close()
        except Exception:
            pass
