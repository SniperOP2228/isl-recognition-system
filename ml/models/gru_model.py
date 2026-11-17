"""
Gated Recurrent Unit (GRU) Architecture for ISL Gesture Recognition
Lightweight recurrent architecture evaluated alongside BiLSTM for lower latency inference.
"""

import torch
import torch.nn as nn

class ISLGRU(nn.Module):
    def __init__(
        self,
        input_dim: int = 225,
        hidden_dim: int = 128,
        num_layers: int = 2,
        num_classes: int = 50,
        dropout: float = 0.3
    ):
        super(ISLGRU, self).__init__()
        self.gru = nn.GRU(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0
        )
        self.batch_norm = nn.BatchNorm1d(hidden_dim * 2)
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim * 2, num_classes)

    def forward(self, x):
        gru_out, _ = self.gru(x)
        pooled = torch.mean(gru_out, dim=1)
        normed = self.batch_norm(pooled)
        dropped = self.dropout(normed)
        logits = self.fc(dropped)
        return logits
