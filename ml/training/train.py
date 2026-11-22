"""
PyTorch Deep Learning Training and Evaluation Pipeline for ISL
Trains and compares BiLSTM, GRU, Unidirectional LSTM, and Baseline MLP.
Computes Loss curves, Accuracy, Precision, Recall, F1-scores, Confusion Matrix,
and CPU Inference Latency Benchmarks.
"""

import os
import sys
import time
import json
import glob
import argparse
from typing import Tuple, Dict, Any, List

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    accuracy_score
)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from ml.models.bilstm_model import ISLBiLSTM
from ml.models.gru_model import ISLGRU
from ml.models.baseline_model import ISLBaselineMLP, ISLUnidirectionalLSTM

class ISLSequenceDataset(Dataset):
    def __init__(self, sequences: np.ndarray, labels: np.ndarray, is_training: bool = False):
        self.sequences = torch.tensor(sequences, dtype=torch.float32)
        self.labels = torch.tensor(labels, dtype=torch.long)
        self.is_training = is_training

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        seq = self.sequences[idx].clone()
        if self.is_training:
            # 50% pose dropout to force network to classify by hand finger landmarks
            if torch.rand(1).item() > 0.5:
                seq[:, 126:] = 0.0
            else:
                seq[:, 126:] *= 0.30
        else:
            seq[:, 126:] *= 0.30
        return seq, self.labels[idx]

def load_data_from_processed(
    processed_dir="ml/dataset/processed",
    train_ratio=0.70,
    val_ratio=0.15
) -> Tuple[Dict[str, Tuple[np.ndarray, np.ndarray]], List[str]]:
    """
    Loads all sequences and performs stratified train/val/test splitting per class.
    """
    classes = sorted([d for d in os.listdir(processed_dir) if os.path.isdir(os.path.join(processed_dir, d))])
    class_to_idx = {c: i for i, c in enumerate(classes)}

    train_X, train_y = [], []
    val_X, val_y = [], []
    test_X, test_y = [], []

    np.random.seed(42)

    for c in classes:
        c_files = glob.glob(os.path.join(processed_dir, c, "*.npy"))
        if not c_files:
            continue
        np.random.shuffle(c_files)
        n = len(c_files)
        n_train = max(1, int(n * train_ratio))
        n_val = max(1, int(n * val_ratio))

        for i, f in enumerate(c_files):
            seq = np.load(f)
            label = class_to_idx[c]
            if i < n_train:
                train_X.append(seq)
                train_y.append(label)
            elif i < n_train + n_val:
                val_X.append(seq)
                val_y.append(label)
            else:
                test_X.append(seq)
                test_y.append(label)

    splits = {
        "train": (np.array(train_X, dtype=np.float32), np.array(train_y, dtype=np.int64)),
        "val": (np.array(val_X, dtype=np.float32), np.array(val_y, dtype=np.int64)),
        "test": (np.array(test_X, dtype=np.float32), np.array(test_y, dtype=np.int64))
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

def measure_latency(model, sample_input, num_iterations=100, device="cpu"):
    """
    Measures CPU single-sample inference latency (mean, median, 95th percentile, FPS).
    """
    model.eval()
    sample = torch.tensor(sample_input, dtype=torch.float32).unsqueeze(0).to(device)
    
    # Warmup
    for _ in range(10):
        with torch.no_grad():
            _ = model(sample)

    latencies = []
    for _ in range(num_iterations):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(sample)
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1000.0) # in ms

    latencies = np.array(latencies)
    return {
        "mean_ms": round(float(np.mean(latencies)), 2),
        "median_ms": round(float(np.median(latencies)), 2),
        "p95_ms": round(float(np.percentile(latencies, 95)), 2),
        "fps": round(1000.0 / float(np.mean(latencies)), 1)
    }

def train_single_model(
    arch="bilstm",
    splits=None,
    classes=None,
    epochs=35,
    batch_size=16,
    lr=0.001,
    hidden_dim=128,
    num_layers=2,
    dropout=0.3,
    output_dir="ml/saved_models"
) -> Dict[str, Any]:
    print("\n" + "=" * 65)
    print(f"TRAINING PIPELINE: {arch.upper()}")
    print("=" * 65)
    os.makedirs(output_dir, exist_ok=True)
    device = torch.device("cpu")

    num_classes = len(classes)
    input_dim = splits["train"][0].shape[2]
    seq_len = splits["train"][0].shape[1]

    # Model instantiation
    if arch == "bilstm":
        model = ISLBiLSTM(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers, num_classes=num_classes, dropout=dropout)
    elif arch == "gru":
        model = ISLGRU(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers, num_classes=num_classes, dropout=dropout)
    elif arch == "baseline_lstm":
        model = ISLUnidirectionalLSTM(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers, num_classes=num_classes, dropout=dropout)
    elif arch == "baseline_mlp":
        model = ISLBaselineMLP(seq_len=seq_len, input_dim=input_dim, num_classes=num_classes)
    else:
        raise ValueError(f"Unknown architecture: {arch}")

    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=4)

    train_loader = DataLoader(ISLSequenceDataset(*splits["train"], is_training=True), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(ISLSequenceDataset(*splits["val"], is_training=False), batch_size=batch_size, shuffle=False)
    test_loader = DataLoader(ISLSequenceDataset(*splits["test"], is_training=False), batch_size=batch_size, shuffle=False)

    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best_val_loss = float("inf")
    best_model_path = os.path.join(output_dir, f"best_isl_{arch}.pt")
    start_train_time = time.time()

    for epoch in range(1, epochs + 1):
        tr_loss, tr_acc = train_epoch(model, train_loader, criterion, optimizer, device)
        vl_loss, vl_acc, _, _ = evaluate(model, val_loader, criterion, device)

        history["train_loss"].append(tr_loss)
        history["train_acc"].append(tr_acc)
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
                "sequence_length": seq_len,
                "num_classes": num_classes,
                "classes": classes,
                "val_loss": vl_loss,
                "val_acc": vl_acc
            }, best_model_path)

        if epoch % 5 == 0 or epoch == epochs:
            print(f"Epoch [{epoch:02d}/{epochs:02d}] Train Loss: {tr_loss:.4f} Acc: {tr_acc:.3f} | Val Loss: {vl_loss:.4f} Acc: {vl_acc:.3f}")

    total_training_time = round(time.time() - start_train_time, 2)

    # Load best checkpoint for test set evaluation
    checkpoint = torch.load(best_model_path, map_location=device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    test_loss, test_acc, test_preds, test_targets = evaluate(model, test_loader, criterion, device)
    macro_f1 = float(f1_score(test_targets, test_preds, average="macro", zero_division=0))
    weighted_f1 = float(f1_score(test_targets, test_preds, average="weighted", zero_division=0))
    macro_prec = float(precision_score(test_targets, test_preds, average="macro", zero_division=0))
    macro_rec = float(recall_score(test_targets, test_preds, average="macro", zero_division=0))

    # Latency benchmark
    sample_seq = splits["test"][0][0]
    latency = measure_latency(model, sample_seq, device=device)

    # Model file size
    model_size_mb = round(os.path.getsize(best_model_path) / (1024 * 1024), 2)

    # Learning Curves Plot
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(history["train_loss"], label="Train Loss", color="royalblue")
    plt.plot(history["val_loss"], label="Val Loss", color="orange")
    plt.title(f"{arch.upper()} - Loss Curve")
    plt.xlabel("Epoch")
    plt.ylabel("Cross-Entropy Loss")
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    plt.plot(history["train_acc"], label="Train Acc", color="royalblue")
    plt.plot(history["val_acc"], label="Val Acc", color="forestgreen")
    plt.title(f"{arch.upper()} - Accuracy Curve")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    curve_path = os.path.join(output_dir, f"{arch}_learning_curves.png")
    plt.savefig(curve_path, dpi=150)
    plt.close()

    # Confusion matrix plot for BiLSTM and GRU
    cm = confusion_matrix(test_targets, test_preds)
    plt.figure(figsize=(8, 7))
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title(f"{arch.upper()} - Confusion Matrix")
    plt.colorbar()
    tick_marks = np.arange(num_classes)
    plt.xticks(tick_marks, classes, rotation=90, fontsize=8)
    plt.yticks(tick_marks, classes, fontsize=8)
    plt.ylabel('True Class')
    plt.xlabel('Predicted Class')
    plt.tight_layout()
    cm_path = os.path.join(output_dir, f"{arch}_confusion_matrix.png")
    plt.savefig(cm_path, dpi=150)
    plt.close()

    # Classification report text
    cls_report = classification_report(
        test_targets, test_preds,
        target_names=classes,
        zero_division=0
    )
    with open(os.path.join(output_dir, f"{arch}_classification_report.txt"), "w", encoding="utf-8") as f:
        f.write(cls_report)

    metrics = {
        "architecture": arch,
        "test_accuracy": round(float(test_acc), 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "macro_precision": round(macro_prec, 4),
        "macro_recall": round(macro_rec, 4),
        "inference_latency_ms": latency["mean_ms"],
        "p95_latency_ms": latency["p95_ms"],
        "recognition_fps": latency["fps"],
        "model_size_mb": model_size_mb,
        "training_time_sec": total_training_time,
        "best_epoch": checkpoint["epoch"]
    }

    print(f"Results for {arch.upper()}:")
    print(f"  Test Accuracy:     {test_acc * 100:.2f}%")
    print(f"  Macro F1-Score:    {macro_f1:.4f}")
    print(f"  Mean Latency (CPU):{latency['mean_ms']} ms ({latency['fps']} FPS)")
    print(f"  Model Size:        {model_size_mb} MB")

    return metrics

def run_training_suite(compare_all=True, target_arch="bilstm", epochs=30):
    splits, classes = load_data_from_processed()
    print(f"[INFO] Dataset Loaded: {len(splits['train'][0])} Train, {len(splits['val'][0])} Val, {len(splits['test'][0])} Test across {len(classes)} Classes.")

    architectures = ["bilstm", "gru", "baseline_lstm", "baseline_mlp"] if compare_all else [target_arch]
    comparison_results = {}

    for arch in architectures:
        results = train_single_model(
            arch=arch,
            splits=splits,
            classes=classes,
            epochs=epochs,
            output_dir="ml/saved_models"
        )
        comparison_results[arch] = results

    # Save comparison report
    comp_path = "ml/saved_models/model_comparison_report.json"
    with open(comp_path, "w", encoding="utf-8") as f:
        json.dump(comparison_results, f, indent=2)

    # Save active model metadata (BiLSTM as default primary model)
    primary = comparison_results.get("bilstm", list(comparison_results.values())[0])
    metadata = {
        "model_version": "v1.0.0",
        "primary_architecture": "bilstm",
        "classes": classes,
        "idx_to_class": {i: c for i, c in enumerate(classes)},
        "sequence_length": 30,
        "feature_dim": 225,
        "performance": primary,
        "all_models_compared": list(comparison_results.keys())
    }
    with open("ml/saved_models/model_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print("\n" + "=" * 65)
    print("MODEL COMPARISON BENCHMARK SUMMARY")
    print("=" * 65)
    print(f"{'Architecture':<16} | {'Test Acc':<9} | {'Macro F1':<9} | {'Latency':<10} | {'FPS':<6} | {'Size':<8}")
    print("-" * 65)
    for arch, r in comparison_results.items():
        print(f"{arch.upper():<16} | {r['test_accuracy']*100:6.2f}%   | {r['macro_f1']:8.4f}  | {r['inference_latency_ms']:6.2f} ms | {r['recognition_fps']:4.0f} | {r['model_size_mb']:4.2f} MB")
    print("=" * 65)
    print(f"Reports and plots saved to ml/saved_models/")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare_all", action="store_true", default=True, help="Train and benchmark all 4 architectures")
    parser.add_argument("--arch", default="bilstm", choices=["bilstm", "gru", "baseline_lstm", "baseline_mlp"])
    parser.add_argument("--epochs", type=int, default=30)
    args = parser.parse_args()
    run_training_suite(compare_all=args.compare_all, target_arch=args.arch, epochs=args.epochs)
