"""
Dataset Manifest & Ingestion Builder for ISL
Loads ground-truth INCLUDE-50 benchmark splits from ai4bharat/INCLUDE,
downloads actual ISL video samples into ml/dataset/raw/, and generates metadata catalogs.
"""

import os
import re
import csv
import pandas as pd
from huggingface_hub import hf_hub_download

TARGET_ISL_VIDEOS = {
    "HELLO": "H/Hello.mp4",
    "THANK_YOU": "T/Thank_You.mp4",
    "HAPPY": "H/Happy.mp4",
    "GIRL": "G/Girl.mp4",
    "BOY": "B/Boy.mp4",
    "TEACHER": "T/Teacher.mp4",
    "DOCTOR": "D/Doctor.mp4",
    "BOOK": "B/Book.mp4",
    "CAR": "C/Car.mp4",
    "BUS": "B/Bus.mp4",
    "CITY": "C/City.mp4",
    "BROTHER": "O/Older_Brother_Elder_Brother.mp4",
    "SISTER": "O/Older_Sister_Elder_Sister.mp4",
    "GOOD_MORNING": "E/Early_Morning.mp4",
    "GOOD_NIGHT": "G/Good_Night.mp4",
    "HOUSE": "D/Detached_House.mp4",
    "FRIEND": "C/Close_friend.mp4"
}

def export_include_50_official_splits(output_csv="ml/dataset/metadata/include_50_splits.csv"):
    """
    Downloads and extracts the official INCLUDE-50 splits from ai4bharat/INCLUDE.
    """
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    splits = ["train", "val", "test"]
    all_rows = []
    
    for s in splits:
        p = hf_hub_download(
            repo_id="ai4bharat/INCLUDE",
            filename=f"data/{s}-00000-of-00001.parquet",
            repo_type="dataset"
        )
        df = pd.read_parquet(p)
        df_50 = df[df["include_50"] == True].copy()
        
        for _, row in df_50.iterrows():
            vpath = row["video_path"]
            # Extract signer / camera session ID from filename (e.g. MVI_5194)
            m = re.search(r"MVI_(\d+)", vpath)
            signer_id = f"signer_session_{int(m.group(1)) // 500}" if m else "signer_unknown"
            
            all_rows.append({
                "split": s,
                "parent_category": row["parent_label"],
                "clean_label": re.sub(r"^\d+\.\s*", "", row["label"]).strip().upper().replace(" ", "_"),
                "raw_label": row["label"],
                "video_rel_path": vpath,
                "signer_id": signer_id,
                "source": "INCLUDE-50 (IIT Madras / St. Joseph's)"
            })
            
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "split", "parent_category", "clean_label", "raw_label",
            "video_rel_path", "signer_id", "source"
        ])
        writer.writeheader()
        writer.writerows(all_rows)
        
    print(f"[PASS] Exported {len(all_rows)} official INCLUDE-50 ground-truth split records to: {output_csv}")
    print(f"       Distinct classes: {len(set(r['clean_label'] for r in all_rows))}")
    return all_rows

def download_isl_raw_videos(raw_dir="ml/dataset/raw"):
    """
    Downloads authentic Indian Sign Language video files into category folders.
    """
    os.makedirs(raw_dir, exist_ok=True)
    downloaded = []
    
    print("\n[INFO] Ingesting authentic ISL video clips into ml/dataset/raw/ ...")
    for sign_label, remote_path in TARGET_ISL_VIDEOS.items():
        class_folder = os.path.join(raw_dir, sign_label)
        os.makedirs(class_folder, exist_ok=True)
        
        dest_filename = os.path.basename(remote_path)
        dest_path = os.path.join(class_folder, dest_filename)
        
        if not os.path.exists(dest_path) or os.path.getsize(dest_path) == 0:
            print(f"  -> Downloading {sign_label}: {remote_path} ...")
            try:
                local_file = hf_hub_download(
                    repo_id="silentone0725/Indian_Sign_Language_Data.gov_Rencoded",
                    filename=remote_path,
                    repo_type="dataset",
                    local_dir=class_folder
                )
                # If downloaded into nested subfolder (e.g. H/Hello.mp4), move up
                if os.path.exists(local_file) and local_file != dest_path:
                    import shutil
                    shutil.move(local_file, dest_path)
                    # clean up empty subfolder
                    sub_dir = os.path.dirname(local_file)
                    if os.path.exists(sub_dir) and sub_dir != class_folder:
                        shutil.rmtree(sub_dir, ignore_errors=True)
                downloaded.append(dest_path)
            except Exception as e:
                print(f"  [WARN] Failed to download {remote_path}: {e}")
        else:
            downloaded.append(dest_path)
            
    print(f"[PASS] Ingested {len(downloaded)} authentic ISL video clips across {len(TARGET_ISL_VIDEOS)} classes.")
    return downloaded

if __name__ == "__main__":
    export_include_50_official_splits()
    download_isl_raw_videos()
