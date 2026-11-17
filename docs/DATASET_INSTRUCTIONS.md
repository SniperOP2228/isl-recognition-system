# Dataset Acquisition and Management Guide: INCLUDE / INCLUDE-50

## 1. Dataset Overview

The **INCLUDE** (INdian sign Language datasEt) dataset is a benchmark dataset for Indian Sign Language (ISL) recognition, recorded by researchers at St. Joseph's College of Engineering and Ramakrishna Mission Vivekananda Educational and Research Institute (RKMVERI).

- **Hugging Face Hub Repository:** [manojkumarcs/INCLUDE_Dataset](https://huggingface.co/datasets/manojkumarcs/INCLUDE_Dataset)
- **Official Research Portal:** [https://cs.rkmvu.ac.in/~isl/](https://cs.rkmvu.ac.in/~isl/)
- **License:** Research / Academic Use (Creative Commons / Non-Commercial Educational)
- **Vocabulary:**
  - Full INCLUDE contains 263 classes across 15 semantic categories (Greetings, Numbers, Pronouns, Actions, etc.).
  - **INCLUDE-50** is the standardized 50-word subset curated for efficient sequence training and real-time evaluation.
- **Modality:** Real video recordings of multiple deaf and hearing signers under varied indoor illumination.

---

## 2. Directory Structure Conventions

Store raw downloaded videos in `ml/dataset/raw/`. Do **not** commit video files to Git (they are ignored by `.gitignore`).

Target directory format:
```
ml/dataset/raw/
├── GREETINGS/
│   ├── HELLO/
│   │   ├── Signer01_HELLO_01.mp4
│   │   ├── Signer02_HELLO_01.mp4
│   │   └── ...
│   └── THANK_YOU/
│       ├── Signer01_THANK_YOU_01.mp4
│       └── ...
└── NUMBERS/
    ├── ONE/
    └── TWO/
```
Or flat category structure:
```
ml/dataset/raw/
├── HELLO/
│   ├── 001.mp4
│   └── 002.mp4
├── THANK_YOU/
│   └── ...
└── ...
```

---

## 3. Dataset Download Options

### Option A: Automated Hugging Face Download Script
We provide an automated ingestion utility:
```powershell
python -m ml.dataset.download_include --classes 50 --dest ml/dataset/raw
```

### Option B: Direct Hugging Face CLI Download
If you have `huggingface_hub` installed:
```powershell
huggingface-cli download manojkumarcs/INCLUDE_Dataset --local-dir ml/dataset/raw --repo-type dataset
```

### Option C: Manual Download
1. Navigate to: `https://huggingface.co/datasets/manojkumarcs/INCLUDE_Dataset/tree/main`
2. Download the `.zip` archive or the subset folder for the target classes.
3. Extract the contents directly into `d:\CSE 471\ml\dataset\raw\`.
4. Run the dataset inspection tool to verify files:
   ```powershell
   python -m ml.dataset.inspect_dataset
   ```

---

## 4. Dataset Inspection & Quality Assurance

Run the automated inspection tool to detect corrupt videos, inspect frame resolutions, check duplicate files, and verify signer labels:
```powershell
python -m ml.dataset.inspect_dataset --data_dir ml/dataset/raw
```

This generates a summary report at `ml/dataset/metadata/dataset_summary_report.json`.

---

## 5. Sequence Preprocessing

Once raw videos are validated in `ml/dataset/raw/`, extract normalized MediaPipe 3D landmark sequences:
```powershell
python -m ml.preprocessing.create_sequences --raw_dir ml/dataset/raw --processed_dir ml/dataset/processed --seq_len 30
```

This creates:
1. Compressed numerical `.npy` arrays for every video clip in `ml/dataset/processed/<SIGN_LABEL>/`.
2. A metadata manifest at `ml/dataset/metadata/dataset_metadata.csv` with columns:
   `video_path, processed_npy_path, sign_label, signer_id, dataset_source, sequence_length, feature_dim, split`.
3. Signer-independent train (70%), validation (15%), and test (15%) partitions.
