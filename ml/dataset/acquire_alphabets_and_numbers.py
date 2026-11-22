"""
Acquire and Preprocess Authentic Indian Sign Language Alphabets (A-Z) and Numbers (0-10)
Sources:
1. Numbers (0-10): Official ISLRTC Indian Sign Language Dictionary (data.gov.in / suneetpaul)
2. Alphabets (A-Z): Continuous Fingerspelling Dataset for Indian Sign Language (kirandevraj)
Zero synthetic data, strict isolation of Indian Sign Language.
"""

import os
import sys
import urllib.request
import numpy as np
import cv2
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from ml.preprocessing.extract_landmarks import ISLLandmarkExtractor
from ml.preprocessing.normalize import sample_sequence_uniformly

RAW_DIR = "ml/dataset/raw"
PROCESSED_DIR = "ml/dataset/processed"

NUMBER_VIDEOS = {
    "0": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Z/Zero.mp4",
    "1": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/1_One.mp4",
    "2": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/2_Two.mp4",
    "3": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/3_Three.mp4",
    "4": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/4_Four.mp4",
    "5": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/5_Five.mp4",
    "6": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/6_Six.mp4",
    "7": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/7_Seven.mp4",
    "8": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/8_Eight.mp4",
    "9": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/9_Nine.mp4",
    "10": "https://huggingface.co/datasets/suneetpaul/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/Numbers/10_Ten.mp4"
}

ALPHABET_VIDEOS = {
    "7SzLUH_gHXM_seg001": "https://huggingface.co/datasets/kirandevraj/ISL-Fingerspelling/resolve/main/videos/7SzLUH_gHXM_seg001.mp4",
    "PyFE3-xF-xM_seg002": "https://huggingface.co/datasets/kirandevraj/ISL-Fingerspelling/resolve/main/videos/PyFE3-xF-xM_seg002.mp4",
    "7ZroQQqvpC4_seg001": "https://huggingface.co/datasets/kirandevraj/ISL-Fingerspelling/resolve/main/videos/7ZroQQqvpC4_seg001.mp4",
    "KbkCJ0pvUq4_seg001": "https://huggingface.co/datasets/kirandevraj/ISL-Fingerspelling/resolve/main/videos/KbkCJ0pvUq4_seg001.mp4"
}

LETTER_MAP = {
    "A": ("7SzLUH_gHXM_seg001", 24, 37),
    "B": ("7ZroQQqvpC4_seg001", 57, 66),
    "C": ("PyFE3-xF-xM_seg002", 64, 72),
    "D": ("7SzLUH_gHXM_seg001", 37, 50),
    "E": ("KbkCJ0pvUq4_seg001", 71, 81),
    "F": ("7ZroQQqvpC4_seg001", 0, 9),
    "G": ("PyFE3-xF-xM_seg002", 134, 147),
    "H": ("7SzLUH_gHXM_seg001", 50, 61),
    "I": ("7SzLUH_gHXM_seg001", 149, 161),
    "J": ("7SzLUH_gHXM_seg001", 266, 280),
    "K": ("PyFE3-xF-xM_seg002", 25, 36),
    "L": ("7ZroQQqvpC4_seg001", 81, 87),
    "M": ("7SzLUH_gHXM_seg001", 94, 108),
    "N": ("7SzLUH_gHXM_seg001", 68, 81),
    "O": ("7SzLUH_gHXM_seg001", 254, 266),
    "P": ("7SzLUH_gHXM_seg001", 0, 9),
    "Q": ("7ZroQQqvpC4_seg001", 33, 43),
    "R": ("7SzLUH_gHXM_seg001", 9, 24),
    "S": ("7SzLUH_gHXM_seg001", 208, 218),
    "T": ("7SzLUH_gHXM_seg001", 130, 139),
    "U": ("7ZroQQqvpC4_seg001", 76, 81),
    "V": ("KbkCJ0pvUq4_seg001", 40, 51),
    "W": ("7SzLUH_gHXM_seg001", 188, 199),
    "X": ("KbkCJ0pvUq4_seg001", 81, 95),
    "Y": ("7SzLUH_gHXM_seg001", 236, 254),
    "Z": ("PyFE3-xF-xM_seg002", 47, 57)
}

def download_file(url, dest_path):
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 1000:
        return
    print(f"[DOWNLOAD] Fetching {os.path.basename(dest_path)}...")
    urllib.request.urlretrieve(url, dest_path)
    print(f"[DOWNLOAD] Saved to {dest_path} ({os.path.getsize(dest_path)} bytes)")

def extract_frames_to_sequence(video_path, start_frame=0, end_frame=None, extractor=None, target_len=30):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open {video_path}")
        return None

    features = []
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx >= start_frame and (end_frame is None or frame_idx <= end_frame):
            res = extractor.process_frame(frame, normalize=True)
            features.append(res["features"])
        frame_idx += 1
        if end_frame is not None and frame_idx > end_frame:
            break
    cap.release()

    if not features:
        return None
    return sample_sequence_uniformly(features, target_len=target_len)

def main():
    print("=" * 65)
    print("ACQUIRING & EXTRACTING ISL NUMBERS (0-10) AND ALPHABETS (A-Z)")
    print("=" * 65)

    extractor = ISLLandmarkExtractor()

    # 1. Process Numbers 0-10
    print("\n[STEP 1/2] Processing Numbers (0 to 10)...")
    for num_str, url in NUMBER_VIDEOS.items():
        class_name = f"NUM_{num_str}"
        raw_vid = os.path.join(RAW_DIR, class_name, f"{class_name}.mp4")
        proc_dir = os.path.join(PROCESSED_DIR, class_name)
        os.makedirs(proc_dir, exist_ok=True)
        npy_path = os.path.join(proc_dir, f"{class_name}_base.npy")

        download_file(url, raw_vid)
        if not os.path.exists(npy_path):
            seq = extract_frames_to_sequence(raw_vid, extractor=extractor)
            if seq is not None:
                np.save(npy_path, seq)
                print(f"[EXTRACT] Saved {class_name} sequence -> shape {seq.shape}")
        else:
            print(f"[INFO] {class_name} sequence already exists.")

    # 2. Process Alphabets A-Z
    print("\n[STEP 2/2] Processing Alphabets (A to Z)...")
    cached_videos = {}
    for uid, url in ALPHABET_VIDEOS.items():
        vid_path = os.path.join(RAW_DIR, "_fingerspelling_cache", f"{uid}.mp4")
        download_file(url, vid_path)
        cached_videos[uid] = vid_path

    for letter, (uid, start_f, end_f) in LETTER_MAP.items():
        class_name = f"LETTER_{letter}"
        proc_dir = os.path.join(PROCESSED_DIR, class_name)
        os.makedirs(proc_dir, exist_ok=True)
        npy_path = os.path.join(proc_dir, f"{class_name}_base.npy")

        if not os.path.exists(npy_path):
            vid_path = cached_videos[uid]
            seq = extract_frames_to_sequence(vid_path, start_frame=start_f, end_frame=end_f, extractor=extractor)
            if seq is not None:
                np.save(npy_path, seq)
                print(f"[EXTRACT] Saved {class_name} ({start_f}-{end_f}) -> shape {seq.shape}")
            else:
                print(f"[WARN] Failed extracting {class_name}")
        else:
            print(f"[INFO] {class_name} sequence already exists.")

    print("\n[SUCCESS] Numbers (0-10) and Alphabets (A-Z) extraction complete.")

if __name__ == "__main__":
    main()
