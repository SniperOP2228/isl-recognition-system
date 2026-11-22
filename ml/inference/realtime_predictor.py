"""
Real-Time PyTorch Inference Pipeline for ISL Recognition
Manages model loading, sliding sequence buffer, boundary detection,
softmax forward pass, and temporal stabilization.
"""

import os
import sys
import json
import time
from collections import deque
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import torch
import numpy as np

from ml.models.bilstm_model import ISLBiLSTM
from ml.models.gru_model import ISLGRU
from ml.inference.temporal_smoother import TemporalSmoother

class RealTimeISLPredictor:
    def __init__(
        self,
        model_path: str = "ml/saved_models/best_isl_bilstm.pt",
        metadata_path: str = "ml/saved_models/model_metadata.json",
        device: str = "cpu",
        confidence_threshold: float = 0.70,
        sequence_length: int = 30
    ):
        self.device = torch.device(device)
        self.model_path = model_path
        self.metadata_path = metadata_path
        self.sequence_length = sequence_length
        self.confidence_threshold = confidence_threshold

        # Sliding frame buffer
        self.frame_buffer = deque(maxlen=sequence_length)
        
        # Smoother
        self.smoother = TemporalSmoother(confidence_threshold=confidence_threshold)
        
        # Class mappings
        self.classes: List[str] = []
        self.idx_to_class: Dict[int, str] = {}
        self.model: Optional[torch.nn.Module] = None
        self.is_loaded = False

        self._load_metadata_and_model()

    def _load_metadata_and_model(self):
        """Loads class list and PyTorch model weights."""
        if os.path.exists(self.metadata_path):
            try:
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                    self.classes = meta.get("classes", [])
                    self.idx_to_class = {int(k): v for k, v in meta.get("idx_to_class", {}).items()}
            except Exception as e:
                print(f"[WARN] Failed to load metadata from {self.metadata_path}: {e}")

        # Default fallback classes if metadata not yet created
        if not self.classes:
            self.classes = [
                "HELLO", "THANK_YOU", "PLEASE", "YES", "NO",
                "GOOD_MORNING", "HELP", "NAME", "WHAT", "HOW"
            ]
            self.idx_to_class = {i: c for i, c in enumerate(self.classes)}

        if os.path.exists(self.model_path):
            try:
                print(f"[INFO] Loading PyTorch model checkpoint from: {self.model_path}")
                checkpoint = torch.load(self.model_path, map_location=self.device)
                
                arch = checkpoint.get("architecture", "bilstm").lower()
                input_dim = checkpoint.get("input_dim", 225)
                num_classes = len(self.classes)
                
                if "gru" in arch:
                    self.model = ISLGRU(input_dim=input_dim, num_classes=num_classes)
                else:
                    self.model = ISLBiLSTM(input_dim=input_dim, num_classes=num_classes)

                self.model.load_state_dict(checkpoint["model_state_dict"])
                self.model.to(self.device)
                self.model.eval()
                self.is_loaded = True
                print(f"[PASS] Model loaded successfully: {arch.upper()} with {num_classes} classes.")
            except Exception as e:
                print(f"[WARN] Could not load model checkpoint: {e}")
                self.is_loaded = False
        else:
            print(f"[INFO] Model checkpoint not found at {self.model_path}. Ready for training.")
            self.is_loaded = False

    def _forward_pass_internal(self, arr: np.ndarray):
        tensor_in = torch.from_numpy(arr).unsqueeze(0).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor_in)
            probs = torch.softmax(logits, dim=-1).cpu().numpy()[0]
        class_id = int(np.argmax(probs))
        confidence = float(probs[class_id])
        sign_label = self.idx_to_class.get(class_id, "UNKNOWN")
        return probs, class_id, confidence, sign_label

    def predict_sequence(self, sequence_array: np.ndarray, apply_smoother: bool = True) -> Dict[str, Any]:
        """
        Runs model inference on a (30, feature_dim) sequence array.
        Enforces pose invariance and single-hand ambidextrous slot evaluation.
        """
        t0 = time.time()
        arr = np.array(sequence_array, dtype=np.float32)

        # Dimension validation
        if arr.ndim != 2 or arr.shape[0] != self.sequence_length:
            return {
                "predicted_sign": "UNKNOWN",
                "confidence": 0.0,
                "class_id": -1,
                "status": "invalid_sequence_shape",
                "latency_ms": 0.0
            }

        # Check if all zeros or no hands detected across sequence (first 126 dims are left & right hands)
        if np.all(arr == 0) or np.all(arr[:, :126] == 0):
            return {
                "predicted_sign": "NO_HANDS",
                "confidence": 0.0,
                "class_id": -1,
                "status": "no_hands",
                "latency_ms": 0.0
            }

        if not self.is_loaded or self.model is None:
            return {
                "predicted_sign": "STANDBY",
                "confidence": 0.50,
                "class_id": -1,
                "status": "model_awaiting_training",
                "latency_ms": 0.1
            }

        # Pose features are isolated to zero to prevent torso distance, webcam framing,
        # or shoulder angles from distorting hand gestures.
        arr[:, 126:] = 0.0

        probs, class_id, confidence, sign_label = self._forward_pass_internal(arr)

        # Single-hand ambidexterity & handedness-swap invariance:
        # If only one hand is active, also evaluate the alternative hand slot (RH <-> LH)
        # and mirrored orientation to select the highest-confidence interpretation.
        lh_active = np.any(arr[:, :63] != 0)
        rh_active = np.any(arr[:, 63:126] != 0)
        if (lh_active and not rh_active) or (rh_active and not lh_active):
            arr_alt = np.zeros_like(arr)
            slot = 63 if lh_active else 0
            if lh_active:
                arr_alt[:, 63:126] = arr[:, :63]
            else:
                arr_alt[:, :63] = arr[:, 63:126]

            p_alt, cid_alt, conf_alt, lbl_alt = self._forward_pass_internal(arr_alt)
            if conf_alt > confidence:
                probs, class_id, confidence, sign_label = p_alt, cid_alt, conf_alt, lbl_alt

            # Check mirrored orientation for ambidextrous signing
            arr_mir = arr_alt.copy()
            hand_pts = arr_alt[:, slot:slot+63].copy().reshape(self.sequence_length, 21, 3)
            hand_pts[:, :, 0] = -hand_pts[:, :, 0]
            arr_mir[:, slot:slot+63] = hand_pts.reshape(self.sequence_length, 63)
            p_mir, cid_mir, conf_mir, lbl_mir = self._forward_pass_internal(arr_mir)
            if conf_mir > confidence:
                probs, class_id, confidence, sign_label = p_mir, cid_mir, conf_mir, lbl_mir

        latency_ms = round((time.time() - t0) * 1000.0, 2)

        # Top-3 predictions with confidence
        topk_indices = np.argsort(probs)[::-1][:3]
        top_predictions = [
            {
                "sign": self.idx_to_class.get(int(idx), "UNKNOWN"),
                "confidence": round(float(probs[idx]), 3)
            }
            for idx in topk_indices
        ]

        if not apply_smoother:
            is_valid = confidence >= self.confidence_threshold
            return {
                "predicted_sign": sign_label,
                "confidence": round(confidence, 3),
                "class_id": class_id,
                "status": "recognized" if is_valid else "uncertain",
                "emitted": is_valid,
                "latency_ms": latency_ms,
                "top_predictions": top_predictions
            }

        # Pass through temporal smoother for streaming predictions
        smoothed = self.smoother.update(
            predicted_sign=sign_label,
            confidence=confidence,
            class_id=class_id,
            probabilities=probs
        )
        smoothed["latency_ms"] = latency_ms
        smoothed["top_predictions"] = top_predictions
        return smoothed

    def add_frame_and_predict(self, frame_features: np.ndarray) -> Optional[Dict[str, Any]]:
        """
        Adds a single frame's features (225,) to the rolling sequence buffer.
        Seeds the buffer immediately on gesture start and purges on hands-down.
        """
        arr_feat = np.array(frame_features, dtype=np.float32)
        has_hands = not np.all(arr_feat[:126] == 0)

        # If hands are not raised at all:
        if not has_hands:
            self.frame_buffer.clear()
            if hasattr(self, "smoother"):
                self.smoother.reset()
            self._had_hands_prev = False
            return {
                "predicted_sign": "NO_HANDS",
                "confidence": 0.0,
                "class_id": -1,
                "status": "no_hands",
                "emitted": False,
                "latency_ms": 0.1,
                "top_predictions": []
            }

        # Gesture Start Transition: Hands were down, now hands are raised!
        if not getattr(self, "_had_hands_prev", False):
            self.frame_buffer.clear()
            # Seed all 30 frames with the initial active hand pose
            for _ in range(self.sequence_length):
                self.frame_buffer.append(arr_feat)
            self._had_hands_prev = True
            seq = np.array(self.frame_buffer)
            return self.predict_sequence(seq, apply_smoother=True)

        self._had_hands_prev = True
        self.frame_buffer.append(arr_feat)
        if len(self.frame_buffer) == self.sequence_length:
            seq = np.array(self.frame_buffer)
            return self.predict_sequence(seq, apply_smoother=True)
        return None
