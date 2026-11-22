"""
FastAPI REST & WebSocket Integration Test Suite
Verifies Health, Classes, Predict, Database Persistence, History, and WebSocket streaming.
"""

import sys
import os
import glob
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from backend.app.main import app

class TestBackendAPI:
    def test_root_and_health_endpoints(self):
        """Verifies GET / and GET /api/health report correct online status and metadata."""
        with TestClient(app) as client:
            res_root = client.get("/")
            assert res_root.status_code == 200
            assert res_root.json()["status"] == "online"

            res_health = client.get("/api/health")
            assert res_health.status_code == 200
            data = res_health.json()
            assert data["status"] == "healthy"
            assert data["model_loaded"] is True
            assert data["architecture"] == "ISLBiLSTM"
            assert data["supported_classes"] >= 37
            assert data["sequence_length"] == 30
            assert data["feature_dim"] == 225

    def test_get_classes_endpoint(self):
        """Verifies GET /api/classes returns supported ISL classes including alphabets and numbers."""
        with TestClient(app) as client:
            res = client.get("/api/classes")
            assert res.status_code == 200
            data = res.json()
            assert "classes" in data
            assert len(data["classes"]) >= 37
            assert "HELLO" in data["classes"]
            assert "LETTER_A" in data["classes"]
            assert "NUM_1" in data["classes"]

    def test_predict_and_history_lifecycle(self):
        """Verifies POST /api/predict inference, database persistence, and history retrieval."""
        with TestClient(app) as client:
            # Clear previous history
            del_res = client.delete("/api/history")
            assert del_res.status_code == 200

            # Load authentic sample sequence
            files = glob.glob("ml/dataset/processed/HELLO/*.npy")
            if files:
                seq = np.load(files[0]).tolist()
            else:
                seq = [[0.1] * 225 for _ in range(30)]

            # Post sequence 3 times to satisfy temporal stabilization trigger
            for _ in range(3):
                pred_res = client.post("/api/predict", json={"sequence": seq, "user_consent": True})
                assert pred_res.status_code == 200

            pred_data = pred_res.json()
            assert pred_data["predicted_sign"] == "HELLO"
            assert pred_data["status"] == "recognized"
            assert pred_data["emitted"] is True

            # Verify recorded history
            hist_res = client.get("/api/history")
            assert hist_res.status_code == 200
            hist_data = hist_res.json()
            assert hist_data["total"] >= 1
            assert hist_data["history"][0]["predicted_sign"] == "HELLO"

    def test_websocket_streaming(self):
        """Verifies WS /ws/recognition streaming sequence responses."""
        with TestClient(app) as client:
            files = glob.glob("ml/dataset/processed/THANK_YOU/*.npy")
            if files:
                seq = np.load(files[0]).tolist()
            else:
                seq = [[0.1] * 225 for _ in range(30)]

            with client.websocket_connect("/ws/recognition") as ws:
                ws.send_json({"sequence": seq})
                data = ws.receive_json()
                assert "predicted_sign" in data
                assert "confidence" in data
                assert "status" in data
                assert "latency_ms" in data
                assert data["predicted_sign"] == "THANK_YOU"
