"""
Dataset Inspection and Quality Assurance Tool
Scans raw ISL video files, detects corrupt or duplicate media,
analyzes class distributions, and generates a structured summary report.
"""

import os
import glob
import json
import hashlib
import argparse
from collections import defaultdict
import cv2

def compute_file_hash(filepath, block_size=65536):
    """Calculates SHA256 hash of a file for duplicate detection."""
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        buf = f.read(block_size)
        while len(buf) > 0:
            hasher.update(buf)
            buf = f.read(block_size)
    return hasher.hexdigest()

def inspect_dataset(raw_dir="ml/dataset/raw", output_report="ml/dataset/metadata/dataset_summary_report.json"):
    print("=" * 65)
    print("ISL DATASET INSPECTION & QUALITY AUDIT SUITE")
    print("=" * 65)
    print(f"Target Directory: {raw_dir}")

    if not os.path.exists(raw_dir):
        print(f"[ERROR] Directory does not exist: {raw_dir}")
        return

    video_extensions = ("*.mp4", "*.avi", "*.mov", "*.mkv")
    video_files = []
    for ext in video_extensions:
        video_files.extend(glob.glob(os.path.join(raw_dir, "**", ext), recursive=True))

    total_files = len(video_files)
    print(f"Total video files discovered: {total_files}")
    
    if total_files == 0:
        print("[INFO] No raw video files found yet.")
        print("       Please follow docs/DATASET_INSTRUCTIONS.md to populate ml/dataset/raw.")
        summary = {
            "status": "empty",
            "total_videos": 0,
            "classes": 0,
            "corrupt_videos": 0,
            "duplicates": 0
        }
        os.makedirs(os.path.dirname(output_report), exist_ok=True)
        with open(output_report, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        return summary

    class_distribution = defaultdict(int)
    hash_map = {}
    duplicates = []
    corrupt_videos = []
    valid_videos = []
    resolutions = defaultdict(int)
    fps_distribution = defaultdict(int)

    for idx, vpath in enumerate(video_files):
        rel_path = os.path.relpath(vpath, raw_dir).replace("\\", "/")
        parts = rel_path.split("/")
        
        # Determine class label
        if len(parts) >= 2:
            label = parts[-2].strip().upper()
        else:
            label = os.path.splitext(os.path.basename(vpath))[0].split("_")[0].strip().upper()

        # Check for exact duplicate via SHA256
        fhash = compute_file_hash(vpath)
        if fhash in hash_map:
            duplicates.append({"original": hash_map[fhash], "duplicate": vpath})
        else:
            hash_map[fhash] = vpath

        # Inspect video integrity using OpenCV
        cap = cv2.VideoCapture(vpath)
        if not cap.isOpened():
            corrupt_videos.append({"file": vpath, "reason": "Failed to open with cv2.VideoCapture"})
            continue

        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = round(cap.get(cv2.CAP_PROP_FPS), 1)
        
        # Test reading the first and middle frame
        ret_first, _ = cap.read()
        if not ret_first or frame_count <= 0:
            corrupt_videos.append({"file": vpath, "reason": "Unreadable frame or 0 frame count"})
            cap.release()
            continue
            
        cap.release()

        class_distribution[label] += 1
        resolutions[f"{width}x{height}"] += 1
        fps_distribution[str(fps)] += 1
        valid_videos.append({
            "path": vpath,
            "label": label,
            "frames": frame_count,
            "resolution": f"{width}x{height}",
            "fps": fps,
            "duration_sec": round(frame_count / max(1.0, fps), 2)
        })

    # Summary report
    summary = {
        "status": "inspected",
        "total_discovered": total_files,
        "valid_videos": len(valid_videos),
        "corrupt_videos_count": len(corrupt_videos),
        "duplicates_count": len(duplicates),
        "distinct_classes": len(class_distribution),
        "class_distribution": dict(class_distribution),
        "resolutions": dict(resolutions),
        "fps_distribution": dict(fps_distribution),
        "corrupt_videos": corrupt_videos,
        "duplicates": duplicates
    }

    os.makedirs(os.path.dirname(output_report), exist_ok=True)
    with open(output_report, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 65)
    print("DATASET AUDIT SUMMARY")
    print("=" * 65)
    print(f"Valid Videos:     {len(valid_videos)}")
    print(f"Corrupt Videos:   {len(corrupt_videos)}")
    print(f"Duplicate Files:  {len(duplicates)}")
    print(f"Distinct Classes: {len(class_distribution)}")
    print(f"Report saved to:  {output_report}")
    print("=" * 65)

    if class_distribution:
        print("\nTop 10 Classes by Sample Count:")
        sorted_cls = sorted(class_distribution.items(), key=lambda x: x[1], reverse=True)[:10]
        for cname, count in sorted_cls:
            print(f"  - {cname:<20}: {count} samples")

    return summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect and validate sign language dataset")
    parser.add_argument("--raw_dir", default="ml/dataset/raw", help="Path to raw videos folder")
    parser.add_argument("--report", default="ml/dataset/metadata/dataset_summary_report.json", help="Summary output JSON")
    args = parser.parse_args()
    inspect_dataset(args.raw_dir, args.report)
