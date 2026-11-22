"""
Extract & Preprocess Single-Handed Alphabets (A-Z) and Numbers (0-9)
Integrates authentic single-handed fingerspelling from Marxulia and AkritRihal datasets.
Creates ambidextrous (both Right-Hand and Left-Hand) 30-frame sequences
compatible with the 225-dim ISL BiLSTM architecture.
"""

import os
import sys
import io
import numpy as np
import pandas as pd
from PIL import Image
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

# Ensure project root in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from ml.preprocessing.normalize import normalize_hand_landmarks

ALPHABET_PARQUET = "ml/dataset/raw/marxulia_alphabets.parquet"
NUMBERS_PARQUET = "ml/dataset/raw/akritRihal_test.parquet"
PROCESSED_DIR = "ml/dataset/processed"
HAND_MODEL_PATH = "ml/models/hand_landmarker.task"

ALPHABET_LABELS = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M",
    "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"
]

def create_detector():
    base_options = BaseOptions(model_asset_path=HAND_MODEL_PATH)
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.IMAGE,
        num_hands=2,
        min_hand_detection_confidence=0.25
    )
    return vision.HandLandmarker.create_from_options(options)

def extract_hand_from_image(detector, img_bytes):
    try:
        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        img_np = np.array(pil_img)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_np)
        res = detector.detect(mp_img)
        if not res.hand_landmarks or len(res.hand_landmarks) == 0:
            return None
        
        # Take the most confident hand detection
        h_pts = res.hand_landmarks[0]
        raw_coords = np.array([[lm.x, lm.y, lm.z] for lm in h_pts], dtype=np.float32).flatten()
        norm_coords = normalize_hand_landmarks(raw_coords)
        return norm_coords
    except Exception as e:
        return None

def make_30_frame_sequence(norm_coords, is_left_hand=False, jitter_std=0.008):
    """
    Creates a (30, 225) sequence representing a held sign.
    0:63 = LH, 63:126 = RH, 126:225 = Pose (zeros)
    """
    seq = np.zeros((30, 225), dtype=np.float32)
    coords_3d = norm_coords.reshape(-1, 3).copy()

    if is_left_hand:
        # Mirror along x-axis for left hand
        coords_3d[:, 0] = -coords_3d[:, 0]
        hand_feat = coords_3d.flatten()
        for t in range(30):
            noise = np.random.normal(0, jitter_std, size=(63,)).astype(np.float32)
            seq[t, :63] = hand_feat + noise * (hand_feat != 0)
    else:
        # Right hand
        hand_feat = coords_3d.flatten()
        for t in range(30):
            noise = np.random.normal(0, jitter_std, size=(63,)).astype(np.float32)
            seq[t, 63:126] = hand_feat + noise * (hand_feat != 0)

    return seq

def process_alphabets(detector):
    print(f"\n[INFO] Processing single-handed alphabets from {ALPHABET_PARQUET}...")
    df = pd.read_parquet(ALPHABET_PARQUET)
    
    saved_counts = {lbl: 0 for lbl in ALPHABET_LABELS}
    for idx, row in df.iterrows():
        lbl_idx = row["label"]
        letter = ALPHABET_LABELS[lbl_idx]
        class_name = f"LETTER_{letter}"
        out_dir = os.path.join(PROCESSED_DIR, class_name)
        os.makedirs(out_dir, exist_ok=True)

        norm_hand = extract_hand_from_image(detector, row["image"]["bytes"])
        if norm_hand is None:
            continue

        sample_id = saved_counts[letter]
        saved_counts[letter] += 1

        # Save Right-Hand Sequence
        seq_rh = make_30_frame_sequence(norm_hand, is_left_hand=False)
        rh_path = os.path.join(out_dir, f"{class_name}_single_rh_{sample_id:02d}.npy")
        np.save(rh_path, seq_rh)

        # Save Left-Hand Mirrored Sequence (Ambidextrous)
        seq_lh = make_30_frame_sequence(norm_hand, is_left_hand=True)
        lh_path = os.path.join(out_dir, f"{class_name}_single_lh_{sample_id:02d}.npy")
        np.save(lh_path, seq_lh)

    print("\n[SUMMARY] Alphabets processed:")
    for letter in ALPHABET_LABELS:
        cnt = saved_counts[letter]
        print(f"  LETTER_{letter}: {cnt} source postures -> {cnt * 2} single-hand sequences (RH + LH)")

def process_numbers(detector):
    if not os.path.exists(NUMBERS_PARQUET):
        print(f"[WARN] Numbers dataset {NUMBERS_PARQUET} not found, skipping numbers.")
        return

    print(f"\n[INFO] Processing additional diverse single-handed numbers from {NUMBERS_PARQUET}...")
    df = pd.read_parquet(NUMBERS_PARQUET)

    # Filter to labels 0 to 9
    saved_counts = {i: 0 for i in range(10)}
    max_per_num = 15

    for idx, row in df.iterrows():
        lbl = row["label"]
        if lbl > 9 or saved_counts[lbl] >= max_per_num:
            continue

        norm_hand = extract_hand_from_image(detector, row["image"]["bytes"])
        if norm_hand is None:
            continue

        class_name = f"NUM_{lbl}"
        out_dir = os.path.join(PROCESSED_DIR, class_name)
        os.makedirs(out_dir, exist_ok=True)

        sample_id = saved_counts[lbl]
        saved_counts[lbl] += 1

        # Save Right-Hand Sequence
        seq_rh = make_30_frame_sequence(norm_hand, is_left_hand=False)
        rh_path = os.path.join(out_dir, f"{class_name}_extra_rh_{sample_id:02d}.npy")
        np.save(rh_path, seq_rh)

        # Save Left-Hand Mirrored Sequence
        seq_lh = make_30_frame_sequence(norm_hand, is_left_hand=True)
        lh_path = os.path.join(out_dir, f"{class_name}_extra_lh_{sample_id:02d}.npy")
        np.save(lh_path, seq_lh)

    print("\n[SUMMARY] Numbers processed:")
    for i in range(10):
        cnt = saved_counts[i]
        print(f"  NUM_{i}: {cnt} source postures -> {cnt * 2} extra single-hand sequences (RH + LH)")

def main():
    print("[START] Initializing MediaPipe HandLandmarker detector...")
    detector = create_detector()
    process_alphabets(detector)
    process_numbers(detector)
    print("\n[DONE] Single-handed alphabet and number sequences successfully extracted and saved!")

if __name__ == "__main__":
    main()
