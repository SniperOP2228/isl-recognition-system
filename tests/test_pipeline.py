"""
Automated Test Suite for Real-Time ISL Recognition System
Verifies Normalization, Model Inference, Temporal Smoothing, and Edge Cases.
"""

import sys
import os
try:
    import pytest
except ImportError:
    pytest = None

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np
import torch

from ml.preprocessing.normalize import (
    normalize_hand_landmarks,
    normalize_pose_landmarks,
    sample_sequence_uniformly
)
from ml.models.bilstm_model import ISLBiLSTM
from ml.models.gru_model import ISLGRU
from ml.models.baseline_model import ISLBaselineMLP, ISLUnidirectionalLSTM
from ml.inference.temporal_smoother import TemporalSmoother
from ml.inference.realtime_predictor import RealTimeISLPredictor

class TestNormalization:
    def test_hand_normalization_zero_input(self):
        """Test Case 3: No hands visible (all zeros)"""
        zeros = np.zeros(63, dtype=np.float32)
        normed = normalize_hand_landmarks(zeros)
        assert len(normed) == 63
        assert np.all(normed == 0)

    def test_hand_normalization_translation_and_scale(self):
        """Test Case 1: Valid ISL hand coordinates translation to wrist origin"""
        pts = np.ones((21, 3), dtype=np.float32) * 0.5
        pts[0, :] = [0.5, 0.5, 0.5] # Wrist at (0.5, 0.5, 0.5)
        pts[1, :] = [0.6, 0.5, 0.5] # Joint 1 offset by 0.1
        normed = normalize_hand_landmarks(pts.flatten())
        assert len(normed) == 63
        # Wrist coordinate should now be translated to (0, 0, 0)
        np.testing.assert_allclose(normed[:3], [0.0, 0.0, 0.0], atol=1e-5)

    def test_sample_sequence_uniformly(self):
        """Verifies uniform temporal resampling to 30 frames."""
        # 10 frames -> 30 frames
        short_seq = np.random.randn(10, 225).astype(np.float32)
        resampled = sample_sequence_uniformly(short_seq, target_len=30)
        assert resampled.shape == (30, 225)

        # 50 frames -> 30 frames
        long_seq = np.random.randn(50, 225).astype(np.float32)
        resampled_down = sample_sequence_uniformly(long_seq, target_len=30)
        assert resampled_down.shape == (30, 225)

class TestDeepLearningModels:
    def test_bilstm_forward_pass(self):
        """Verifies PyTorch BiLSTM output shapes and logits."""
        model = ISLBiLSTM(input_dim=225, hidden_dim=64, num_layers=2, num_classes=10)
        x = torch.randn(2, 30, 225) # (batch, seq_len, dim)
        logits = model(x)
        assert logits.shape == (2, 10)

    def test_gru_forward_pass(self):
        """Verifies PyTorch GRU output shapes."""
        model = ISLGRU(input_dim=225, hidden_dim=64, num_layers=2, num_classes=10)
        x = torch.randn(2, 30, 225)
        logits = model(x)
        assert logits.shape == (2, 10)

    def test_baseline_models_forward_pass(self):
        """Verifies Baseline MLP and Unidirectional LSTM output shapes."""
        x = torch.randn(2, 30, 225)
        mlp = ISLBaselineMLP(seq_len=30, input_dim=225, num_classes=10)
        assert mlp(x).shape == (2, 10)

        lstm = ISLUnidirectionalLSTM(input_dim=225, hidden_dim=64, num_layers=1, num_classes=10)
        assert lstm(x).shape == (2, 10)

class TestTemporalSmootherAndEdgeCases:
    def test_no_hands_detected(self):
        """Test Case 3: No hands visible returns status 'no_hands'"""
        smoother = TemporalSmoother()
        res = smoother.update("NO_HANDS", 0.0, -1)
        assert res["status"] == "no_hands"
        assert res["emitted"] is False

    def test_low_confidence_filtering(self):
        """Test Case 7: Low-confidence prediction returns status 'uncertain'"""
        smoother = TemporalSmoother(confidence_threshold=0.75)
        res = smoother.update("HELLO", confidence=0.55, class_id=0)
        assert res["status"] == "uncertain"
        assert res["emitted"] is False

    def test_debounce_and_consecutive_trigger(self):
        """Test Case 6: Prevents duplicate repetition until debounce expires"""
        smoother = TemporalSmoother(window_size=3, consecutive_triggers=2, confidence_threshold=0.70, debounce_seconds=1.0)
        
        # Frame 1: stabilizing
        r1 = smoother.update("HELLO", confidence=0.90, class_id=0)
        assert r1["emitted"] is False
        
        # Frame 2: consecutive match -> recognized & emitted
        r2 = smoother.update("HELLO", confidence=0.92, class_id=0)
        assert r2["status"] == "recognized"
        assert r2["emitted"] is True

        # Frame 3: immediate duplicate before cooldown -> stabilizing, not re-emitted
        r3 = smoother.update("HELLO", confidence=0.95, class_id=0)
        assert r3["emitted"] is False

class TestRealTimePredictorEdgeCases:
    def test_invalid_input_sequence_dimension(self):
        """Test Case 9: Invalid input sequence dimensions return error status"""
        predictor = RealTimeISLPredictor()
        invalid_seq = np.zeros((15, 225)) # Expected 30 frames
        res = predictor.predict_sequence(invalid_seq)
        assert res["status"] == "invalid_sequence_shape"

    def test_missing_model_file_handling(self):
        """Test Case 10: Missing model file handles gracefully without crash"""
        predictor = RealTimeISLPredictor(model_path="ml/saved_models/nonexistent_model.pt")
        dummy_seq = np.ones((30, 225), dtype=np.float32)
        res = predictor.predict_sequence(dummy_seq)
        assert res["status"] == "model_awaiting_training"
