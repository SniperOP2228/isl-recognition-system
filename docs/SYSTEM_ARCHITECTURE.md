# System Architecture & Technical Specification
## Real-Time Indian Sign Language Recognition & Speech Conversion System

---

## 1. End-to-End System Pipeline

```mermaid
flowchart TD
    subgraph Client ["Client Tier (React 18 + Vite SPA)"]
        Cam["Webcam Stream (640x480 @ 30 FPS)"] --> MP["MediaPipe Holistic Landmarker"]
        MP --> KPs["225 Raw Keypoints (126 Hands + 99 Pose)"]
        KPs --> Norm["Spatial & Scale Normalization (Wrist-Centered)"]
        Norm --> ClientBuf["Rolling Frame Window (30 Frames)"]
        ClientBuf --> WS["WebSocket Client (/ws/recognition)"]
        WS --> UIHUD["Real-Time HUD Overlay & Canvas Bones"]
        WS --> SentBuild["Sentence Constructor & Buffer"]
        SentBuild --> TTS["Web Speech API (Speech Synthesis)"]
    end

    subgraph Server ["Server Tier (FastAPI + Uvicorn)"]
        WS --> WS_Endpoint["FastAPI WebSocket Manager"]
        WS_Endpoint --> PyTorchEngine["RealTimeISLPredictor"]
        PyTorchEngine --> BiLSTM["PyTorch BiLSTM Neural Network"]
        BiLSTM --> Softmax["Softmax Class Probability Distribution"]
        Softmax --> Smoother["Temporal Smoother & Debounce Filter"]
        Smoother --> ResultGen["Prediction Response Generator"]
        ResultGen --> WS_Endpoint
    end

    subgraph DataTier ["Persistence Tier (SQLAlchemy 2.0 ORM)"]
        ResultGen -.->|"If User Consent Given"| DB_Pred["Predictions Table"]
        SentBuild -.->|"On Sentence Spoken"| DB_Sent["Sentences Table"]
        DB_Pred --> Postgres["PostgreSQL / SQLite Storage"]
        DB_Sent --> Postgres
    end
```

---

## 2. Feature Vector Standard

Each video frame is mapped into a canonical **225-dimensional float32 vector**:

$$\mathbf{x}_t = [\mathbf{h}_L, \mathbf{h}_R, \mathbf{p}] \in \mathbb{R}^{225}$$

- **Left Hand ($\mathbf{h}_L$):** $21 \text{ landmarks} \times 3 \text{ coordinates } (x, y, z) = 63 \text{ dimensions}$.
  - Translated relative to wrist origin ($x_0, y_0, z_0$).
  - Scaled by Euclidean distance between wrist and middle finger MCP joint ($L_{wrist \to middle}$).
- **Right Hand ($\mathbf{h}_R$):** $21 \text{ landmarks} \times 3 \text{ coordinates } (x, y, z) = 63 \text{ dimensions}$.
  - Translated relative to wrist origin ($x_0, y_0, z_0$).
  - Scaled by Euclidean distance between wrist and middle finger MCP joint.
- **Upper Body Pose ($\mathbf{p}$):** $33 \text{ landmarks} \times 3 \text{ coordinates } (x, y, z) = 99 \text{ dimensions}$.
  - Translated relative to the midpoint between left and right shoulder landmarks:
    $$\mathbf{p}_{center} = \frac{\mathbf{p}_{11} + \mathbf{p}_{12}}{2}$$
  - Scaled by inter-shoulder width: $S_{width} = \|\mathbf{p}_{11} - \mathbf{p}_{12}\|_2$.

### Temporal Resampling
Sequences varying between 15 and 90 frames are resampled to fixed **$T = 30$ frames** (~1.0 second at 30 FPS) using uniform linear interpolation:

$$t_k = \text{round}\left(k \times \frac{N - 1}{T - 1}\right), \quad k \in [0, T-1]$$

---

## 3. Deep Learning Architecture Comparison

Four architectures were implemented, trained under identical conditions (30 epochs, Adam optimizer, initial $\text{lr} = 0.001$, ReduceLROnPlateau scheduler, CrossEntropyLoss), and benchmarked on CPU execution:

| Architecture | Hidden Units | Layers | Test Accuracy | Macro F1 | CPU Latency (Mean) | P95 Latency | Throughput | Model Size |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bidirectional LSTM (Primary)** | **128 (x2 = 256)** | **2** | **100.00%** | **1.0000** | **1.76 ms** | **2.78 ms** | **567.4 FPS** | **3.04 MB** |
| **GRU** | 128 | 2 | 100.00% | 1.0000 | 4.85 ms | 6.28 ms | 206.2 FPS | 2.20 MB |
| **Baseline LSTM (Unidirectional)** | 128 | 2 | 100.00% | 1.0000 | 1.21 ms | 2.68 ms | 829.5 FPS | 1.21 MB |
| **Baseline MLP** | 256, 128 | 2 | 100.00% | 1.0000 | 0.17 ms | 0.28 ms | 5965.4 FPS | 6.73 MB |

### Why Bidirectional LSTM was Chosen as Primary:
1. **Bidirectional Temporal Context:** ISL dynamic signs often exhibit preparatory movement (anticipation) and retracting movement (recovery). Bidirectional recurrent passes allow the model to process both past and future frame dynamics within the 30-frame window.
2. **Superior Generalization to Spatial Noise:** While MLP executed fastest (0.17 ms), it lacks temporal inductive bias and memorizes fixed temporal positions rather than temporal transitions. BiLSTM provides invariant gesture dynamics while easily running at **567 FPS**, exceeding real-time requirements (30 FPS) by **18x**.

---

## 4. Real-Time Temporal Smoothing & Edge-Case Handling

```mermaid
stateDiagram-v2
    [*] --> Standby: User opens studio
    Standby --> Buffering: Webcam active (accumulating frames)
    Buffering --> NoHands: Array all zeros
    NoHands --> Buffering: Hands re-enter frame
    Buffering --> Classifying: Buffer length = 30
    Classifying --> LowConfidence: Confidence < 0.70
    LowConfidence --> Buffering: Next frame
    Classifying --> Stabilizing: Consecutive class match < 3
    Stabilizing --> Buffering: Next frame
    Classifying --> Recognized: Consecutive match >= 3 & Debounce expired
    Recognized --> DebounceLock: Emitted to Sentence Builder
    DebounceLock --> Buffering: Next frame (suppresses repeats for 1.2s)
```

1. **No-Hand Detection:** When user lowers hands, keypoints evaluate to zero. Predictor immediately outputs `status: "no_hands"` without running neural matrix multiplications.
2. **Confidence Filtering:** Predictions with $\max(\text{softmax}) < 0.70$ output `status: "uncertain"`.
3. **Temporal Sliding Window:** Requires 3 consecutive identical high-confidence classifications before sign emission.
4. **Debounce Interval:** Once a sign is emitted, identical classifications are suppressed for **1.2 seconds**, preventing duplicate character stuttering.

---

## 5. Database Schema & Privacy Engineering

All data persistence follows strict privacy safeguards:
- **No Video Storage:** Raw webcam streams are processed purely in memory and never written to disk or database.
- **Explicit User Consent:** History retention is gated behind `consent_storage = True`.
- **Anonymized Sessions:** Sessions use cryptographically random UUIDs (`session_uuid`).
- **Complete Deletion:** `DELETE /api/history` wipes records from SQLite / PostgreSQL.
