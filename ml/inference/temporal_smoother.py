"""
Temporal Smoothing and Debouncing Filter for Real-Time Gesture Inference
Applies rolling window probability smoothing, confidence thresholding,
and debounce timing to prevent jitter and redundant word emissions.
"""

import time
from collections import deque
from typing import Dict, Any, Optional
import numpy as np

class TemporalSmoother:
    def __init__(
        self,
        window_size: int = 5,
        consecutive_triggers: int = 3,
        confidence_threshold: float = 0.70,
        debounce_seconds: float = 1.2
    ):
        self.window_size = window_size
        self.consecutive_triggers = consecutive_triggers
        self.confidence_threshold = confidence_threshold
        self.debounce_seconds = debounce_seconds

        # Rolling buffers
        self.prob_window = deque(maxlen=window_size)
        self.history_signs = deque(maxlen=consecutive_triggers)
        
        # Debounce state
        self.last_emitted_sign: Optional[str] = None
        self.last_emitted_time: float = 0.0

    def update(
        self,
        predicted_sign: str,
        confidence: float,
        class_id: int,
        probabilities: Optional[np.ndarray] = None
    ) -> Dict[str, Any]:
        """
        Receives an instantaneous frame-level or window-level prediction.
        Returns a stabilized, filtered recognition status dictionary.
        """
        now = time.time()
        
        # If no hand was detected in this sequence
        if predicted_sign in ("NO_HANDS", "IDLE"):
            self.history_signs.clear()
            return {
                "predicted_sign": "NO_HANDS",
                "confidence": 0.0,
                "class_id": -1,
                "status": "no_hands",
                "emitted": False
            }

        # Accumulate probabilities for window averaging if provided
        if probabilities is not None:
            self.prob_window.append(probabilities)
            smoothed_probs = np.mean(self.prob_window, axis=0)
            smoothed_class_id = int(np.argmax(smoothed_probs))
            smoothed_conf = float(smoothed_probs[smoothed_class_id])
        else:
            smoothed_conf = confidence
            smoothed_class_id = class_id

        # Low confidence check
        if smoothed_conf < self.confidence_threshold:
            return {
                "predicted_sign": predicted_sign,
                "confidence": round(smoothed_conf, 3),
                "class_id": smoothed_class_id,
                "status": "uncertain",
                "emitted": False
            }

        # Track consecutive detections of the same class
        self.history_signs.append(predicted_sign)
        all_match = (
            len(self.history_signs) == self.consecutive_triggers and
            len(set(self.history_signs)) == 1
        )

        # Check debounce timing to prevent duplicate spamming
        is_cooldown_expired = (now - self.last_emitted_time) > self.debounce_seconds
        is_different_sign = (predicted_sign != self.last_emitted_sign)

        if all_match and (is_different_sign or is_cooldown_expired):
            self.last_emitted_sign = predicted_sign
            self.last_emitted_time = now
            self.history_signs.clear() # Reset after successful emission
            return {
                "predicted_sign": predicted_sign,
                "confidence": round(smoothed_conf, 3),
                "class_id": smoothed_class_id,
                "status": "recognized",
                "emitted": True
            }

        return {
            "predicted_sign": predicted_sign,
            "confidence": round(smoothed_conf, 3),
            "class_id": smoothed_class_id,
            "status": "stabilizing",
            "emitted": False
        }

    def reset(self):
        """Resets all buffers and debounce states."""
        self.prob_window.clear()
        self.history_signs.clear()
        self.last_emitted_sign = None
        self.last_emitted_time = 0.0
