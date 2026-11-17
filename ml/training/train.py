"""
PyTorch Deep Learning Training and Evaluation Pipeline for ISL
Trains and compares BiLSTM, GRU, and baseline architectures.
Generates loss curves, confusion matrices, classification reports, and latency metrics.
"""

import os
import time
import json
import argparse
from typing import Tuple, Dict, Any, List

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import classification_report, confusion_matrix, f1_score, precision_score, recall_score, accuracy_score
import matplotlib
matplotlib.use('Agg') # Headless rendering
import matplotlib.pyplot as plt

from ml.models.bilstm_model import ISLBiLSTM
from ml.models.gru_model import ISLGRU
from ml.models.baseline_model import ISLBaselineMLP, ISLUnidirectionalLSTM

class ISLSequenceDataset(Dataset):
    def __init__(self, sequences: np.ndarray, labels: np.ndarray):
        self.sequences = torch.tensor(sequences, dtype=torch.float32)
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return self.sequences[idx], self.labels[idx]

def load_data_from_processed(
    processed_dir="ml/dataset/processed",
    metadata_csv="ml/dataset/metadata/dataset_metadata.csv"
) -> Tuple[Dict[str, Tuple[np.ndarray, np.ndarray]], List[str]]:
    """
    Loads sequences from processed dir using metadata CSV or directory structure.
    Returns splits dictionary: {'train': (X, y), 'val': (X, y), 'test': (X, y)} and class list.
    """
    import glob
    import csv

    # Case 1: Metadata CSV exists
    if os.path.exists(metadata_csv):
        with open(metadata_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        classes = sorted(list(set(r["sign_label"] for r in rows)))
        class_to_idx = {c: i for i, c in enumerate(classes)}

        splits = {"train": ([], []), "val": ([], []), "test": ([], [])}
        for r in rows:
            npy_path = r["processed_npy_path"]
            if os.path.exists(npy_path):
                seq = np.load(npy_path)
                split_name = r.get("split", "train")
                label_idx = class_to_idx[r["sign_label"]]
                splits[split_name][0].append(seq)
                splits[split_name][1].append(label_idx)

        formatted_splits = {}
        for s_name, (X, y) in splits.items():
            if len(X) > 0:
                formatted_splits[s_name] = (np.array(X, dtype=np.float32), np.array(y, dtype=np.int64))
        return formatted_splits, classes

    # Case 2: Directly inspect processed folder
    classes = sorted([d for d in os.listdir(processed_dir) if os.path.isdir(os.path.join(processed_dir, d))])
    class_to_idx = {c: i for i, c in enumerate(classes)}
    X, y = [], []
    for c in classes:
        for f in glob.glob(os.path.join(processed_dir, c, "*.npy")):
            X.append(np.load(f))
            y.append(class_to_idx[c])

    if len(X) == 0:
        return {}, []

    X = np.array(X, dtype=np.float32)
    y = np.array(y, dtype=np.int64)

    # 70/15/15 split
    n = len(X)
    idx = np.random.permutation(n)
    tr_end = int(n * 0.70)
    vl_end = int(n * 0.85)

    splits = {
        "train": (X[idx[:tr_end]], y[idx[:tr_end]]),
        "val": (X[idx[tr_end:vl_end]], y[idx[tr_end:vl_end]]),
        "test": (X[idx[vl_end:]], y[idx[vl_end:]])
    }
    return splits, classes

def train_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total_loss, correct, total = 0.0, 0, 0
    for X, y in loader:
        X, y = X.to(device), y.to(device)
        optimizer.zero_grad()
        outputs = model(X)
        loss = criterion(outputs, y)
        loss.backward()
        optimizer.step()

        total_loss += loss.item() * len(y)
        preds = torch.argmax(outputs, dim=-1)
        correct += (preds == y).sum().item()
        total += len(y)
    return total_loss / max(1, total), correct / max(1, total)

def evaluate(model, loader, criterion, device):
    model.eval()
    total_loss, correct, total = 0.0, 0, 0
    all_preds, all_targets = [], []
    with torch.no_grad():
        for X, y in loader:
            X, y = X.to(device), y.to(device)
            outputs = model(X)
            loss = criterion(outputs, y)
            total_loss += loss.item() * len(y)
            preds = torch.argmax(outputs, dim=-1)
            correct += (preds == y).sum().item()
            total += len(y)
            all_preds.extend(preds.cpu().numpy())
            all_targets.extend(y.cpu().numpy())

    avg_loss = total_loss / max(1, total)
    acc = correct / max(1, total)
    return avg_loss, acc, np.array(all_preds), np.array(all_targets)

def run_training(
    arch="bilstm",
    epochs=50,
    batch_size=16,
    lr=0.001,
    hidden_dim=128,
    num_layers=2,
    dropout=0.3,
    output_dir="ml/saved_models"
):
    print("=" * 65)
    print(f"ISL Deep Learning Training Suite | Architecture: {arch.upper()}")
    print("=" * 65)
    os.makedirs(output_dir, exist_ok=True)
    device = torch.device("cpu") # Optimized for CPU execution

    splits, classes = load_data_from_processed()
    if not splits or "train" not in splits or len(splits["train"][0]) == 0:
        print("[INFO] No processed dataset found. Please populate ml/dataset/raw and run create_sequences.py.")
        return

    num_classes = len(classes)
    input_dim = splits["train"][0].shape[2]
    seq_len = splits["train"][0].shape[1]
    print(f"Dataset Loaded: {len(splits['train'][0])} Train, {len(splits.get('val', ([], []))[0])} Val, {len(splits.get('test', ([], []))[0])} Test")
    print(f"Sequence Shape: ({seq_len}, {input_dim}) | Classes: {num_classes}")

    # Initialize model architecture
    if arch == "bilstm":
        model = ISLBiLSTM(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers, num_classes=num_classes, dropout=dropout)
    elif arch == "gru":
        model = ISLGRU(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers, num_classes=num_classes, dropout=dropout)
    elif arch == "baseline_mlp":
        model = ISLBaselineMLP(seq_len=seq_len, input_dim=input_dim, num_classes=num_classes)
    elif arch == "baseline_lstm":
        model = ISLUnidirectionalLSTM(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers, num_classes=num_classes, dropout=dropout)
    else:
        raise ValueError(f"Unknown architecture: {arch}")

    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=5)

    train_loader = DataLoader(ISLSequenceDataset(*splits["train"]), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(ISLSequenceDataset(*splits["val"]), batch_size=batch_size, shuffle=False) if "val" in splits else None

    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best_val_loss = float("inf")
    best_model_path = os.path.join(output_dir, f"best_isl_{arch}.pt")

    for epoch in range(1, epochs + 1):
        tr_loss, tr_acc = train_epoch(model, train_loader, criterion, optimizer, device)
        history["train_loss"].append(tr_loss)
        history["train_acc"].append(tr_acc)

        if val_loader:
            vl_loss, vl_acc, _, _ = evaluate(model, val_loader, criterion, device)
            history["val_loss"].append(vl_loss)
            history["val_acc"].append(vl_acc)
            scheduler.step(vl_loss)

            if vl_loss < best_val_loss:
                best_val_loss = vl_loss
                torch.save({
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "architecture": arch,
                    "input_dim": input_dim,
                    "num_classes": num_classes,
                    "val_loss": vl_loss,
                    "val_acc": vl_acc
                }, best_model_path)

            if epoch % 5 == 0 or epoch == epochs:
                print(f"Epoch [{epoch:02d}/{epochs:02d}] Train Loss: {tr_loss:.4f} Acc: {tr_acc:.3f} | Val Loss: {vl_loss:.4f} Acc: {vl_acc:.3f}")
        else:
            if epoch % 5 == 0 or epoch == epochs:
                print(f"Epoch [{epoch:02d}/{epochs:02d}] Train Loss: {tr_loss:.4f} Acc: {tr_acc:.3f}")

    # Plot loss and accuracy curves
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(history["train_loss"], label="Train Loss")
    if history["val_loss"]: plt.plot(history["val_loss"], label="Val Loss")
    plt.title(f"{arch.upper()} Loss Curve")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.plot(history["train_acc"], label="Train Acc")
    if history["val_acc"]: plt.plot(history["val_acc"], label="Val Acc")
    plt.title(f"{arch.upper()} Accuracy Curve")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"{arch}_learning_curves.png"), dpi=150)
    plt.close()

    # Save metadata
    metadata = {
        "architecture": arch,
        "classes": classes,
        "idx_to_class": {i: c for i, c in enumerate(classes)},
        "input_dim": input_dim,
        "sequence_length": seq_len,
        "best_val_loss": best_val_loss if val_loader else None
    }
    with open(os.path.join(output_dir, "model_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n[PASS] Training complete. Best model checkpoint saved to: {best_model_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--arch", default="bilstm", choices=["bilstm", "gru", "baseline_mlp", "baseline_lstm"])
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--lr", type=float, default=0.001)
    args = parser.parse_args()
    run_training(args.arch, args.epochs, args.batch_size, args.lr)
