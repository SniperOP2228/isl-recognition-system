"""
Dataset Sequence Generation Pipeline
Converts raw sign language video clips into uniform (30, feature_dim) numerical
landmark sequences and produces signer-aware dataset metadata splits.
"""

import os
import glob
import csv
import argparse
import numpy as np
import cv2
from ml.preprocessing.extract_landmarks import ISLLandmarkExtractor
from ml.preprocessing.normalize import sample_sequence_uniformly

def process_video_to_sequence(video_path, extractor, target_seq_len=30, normalize=True):
    """
    Reads a video file frame-by-frame, extracts spatial-normalized landmarks,
    and uniformly resamples the sequence to target_seq_len frames.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[WARN] Failed to open video: {video_path}")
        return None

    frame_features = []
    has_valid_detection = False
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        res = extractor.process_frame(frame, normalize=normalize)
        frame_features.append(res["features"])
        if res["any_hand_detected"]:
            has_valid_detection = True

    cap.release()
    
    if len(frame_features) == 0:
        print(f"[WARN] No frames could be decoded from: {video_path}")
        return None

    # Resample temporally to target_seq_len (e.g. 30 frames)
    sequence = sample_sequence_uniformly(frame_features, target_len=target_seq_len)
    return sequence, has_valid_detection

def build_dataset_sequences(
    raw_dir="ml/dataset/raw",
    processed_dir="ml/dataset/processed",
    metadata_csv_path="ml/dataset/metadata/dataset_metadata.csv",
    target_seq_len=30,
    include_pose=True
):
    """
    Discovers all videos in raw_dir, processes them into sequence arrays,
    saves .npy files, and creates a metadata CSV with signer-independent splits.
    """
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(os.path.dirname(metadata_csv_path), exist_ok=True)

    extractor = ISLLandmarkExtractor(include_pose=include_pose)
    video_extensions = ("*.mp4", "*.avi", "*.mov", "*.mkv")
    
    video_paths = []
    for ext in video_extensions:
        video_paths.extend(glob.glob(os.path.join(raw_dir, "**", ext), recursive=True))

    print(f"[INFO] Found {len(video_paths)} videos in {raw_dir}")
    if len(video_paths) == 0:
        print("[INFO] No raw videos found yet. Dataset ingestion instructions will be provided.")
        extractor.close()
        return

    metadata_rows = []
    corrupt_count = 0
    success_count = 0

    for idx, vpath in enumerate(video_paths):
        # Extract sign label from directory name or filename
        rel_path = os.path.relpath(vpath, raw_dir)
        path_parts = rel_path.replace("\\", "/").split("/")
        
        # In INCLUDE dataset: Category/Word/signer_video.mp4 or Word/signer_video.mp4
        if len(path_parts) >= 2:
            sign_label = path_parts[-2].strip().upper()
        else:
            sign_label = os.path.splitext(os.path.basename(vpath))[0].split("_")[0].strip().upper()

        # Parse signer ID if present in filename (e.g. Signer01_Word.mp4)
        fname = os.path.basename(vpath)
        signer_id = "signer_unknown"
        for part in fname.split("_"):
            if part.lower().startswith("signer") or part.lower().startswith("user"):
                signer_id = part.lower()
                break

        res = process_video_to_sequence(vpath, extractor, target_seq_len=target_seq_len)
        if res is None:
            corrupt_count += 1
            continue

        seq, has_hand = res
        save_subfolder = os.path.join(processed_dir, sign_label)
        os.makedirs(save_subfolder, exist_ok=True)
        
        base_name = os.path.splitext(os.path.basename(vpath))[0]
        out_npy_path = os.path.join(save_subfolder, f"{base_name}.npy")
        np.save(out_npy_path, seq)
        
        metadata_rows.append({
            "video_path": vpath.replace("\\", "/"),
            "processed_npy_path": out_npy_path.replace("\\", "/"),
            "sign_label": sign_label,
            "signer_id": signer_id,
            "dataset_source": "INCLUDE",
            "sequence_length": target_seq_len,
            "feature_dim": seq.shape[1],
            "split": "train" # will be assigned by partitioner
        })
        success_count += 1

    extractor.close()

    # Assign signer-independent train/val/test splits (e.g. 70/15/15)
    assign_splits(metadata_rows)

    # Write metadata CSV
    fieldnames = ["video_path", "processed_npy_path", "sign_label", "signer_id", "dataset_source", "sequence_length", "feature_dim", "split"]
    with open(metadata_csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(metadata_rows)

    print(f"\n[SUMMARY] Processed {success_count} videos successfully. Corrupt/Skipped: {corrupt_count}")
    print(f"[SUMMARY] Metadata saved to: {metadata_csv_path}")

def assign_splits(metadata_rows, train_ratio=0.70, val_ratio=0.15):
    """
    Partitions samples into train, val, and test splits.
    Enforces signer independence if multiple signers exist;
    otherwise uses stratified splitting by sign_label.
    """
    from collections import defaultdict
    signers = set(r["signer_id"] for r in metadata_rows)
    
    if len(signers) > 3 and "signer_unknown" not in signers:
        # Signer-independent split
        signer_list = sorted(list(signers))
        np.random.seed(42)
        np.random.shuffle(signer_list)
        n_train = int(len(signer_list) * train_ratio)
        n_val = int(len(signer_list) * val_ratio)
        
        train_signers = set(signer_list[:n_train])
        val_signers = set(signer_list[n_train:n_train + n_val])
        
        for r in metadata_rows:
            sid = r["signer_id"]
            if sid in train_signers:
                r["split"] = "train"
            elif sid in val_signers:
                r["split"] = "val"
            else:
                r["split"] = "test"
    else:
        # Stratified split per sign_label
        by_class = defaultdict(list)
        for r in metadata_rows:
            by_class[r["sign_label"]].append(r)
            
        np.random.seed(42)
        for label, items in by_class.items():
            np.random.shuffle(items)
            n_tot = len(items)
            n_tr = max(1, int(n_tot * train_ratio))
            n_vl = max(0, int(n_tot * val_ratio))
            
            for i, r in enumerate(items):
                if i < n_tr:
                    r["split"] = "train"
                elif i < n_tr + n_vl:
                    r["split"] = "val"
                else:
                    r["split"] = "test"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create landmark sequences from video clips")
    parser.add_argument("--raw_dir", default="ml/dataset/raw", help="Path to raw videos")
    parser.add_argument("--processed_dir", default="ml/dataset/processed", help="Path to save processed sequences")
    parser.add_argument("--metadata_csv", default="ml/dataset/metadata/dataset_metadata.csv", help="Path for metadata CSV")
    parser.add_argument("--seq_len", type=int, default=30, help="Target sequence frame count")
    args = parser.parse_args()
    build_dataset_sequences(args.raw_dir, args.processed_dir, args.metadata_csv, args.seq_len)
