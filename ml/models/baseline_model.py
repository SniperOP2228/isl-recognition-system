"""
Baseline Models for ISL Gesture Recognition
Provides standard MLP and Unidirectional LSTM benchmarks to compare against BiLSTM and GRU.
"""

import torch
import torch.nn as nn

class ISLBaselineMLP(nn.Module):
    """Simple feed-forward baseline flattening the 30-frame sequence."""
    def __init__(self, seq_len: int = 30, input_dim: int = 225, num_classes: int = 50):
        super(ISLBaselineMLP, self).__init__()
        self.flatten = nn.Flatten()
        self.fc1 = nn.Linear(seq_len * input_dim, 256)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.fc2 = nn.Linear(256, 128)
        self.fc3 = nn.Linear(128, num_classes)

    def forward(self, x):
        flat = self.flatten(x)
        x = self.dropout(self.relu(self.fc1(flat)))
        x = self.relu(self.fc2(x))
        return self.fc3(x)

class ISLUnidirectionalLSTM(nn.Module):
    """Standard unidirectional LSTM baseline."""
    def __init__(self, input_dim: int = 225, hidden_dim: int = 128, num_layers: int = 2, num_classes: int = 50, dropout: float = 0.3):
        super(ISLUnidirectionalLSTM, self).__init__()
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_hidden = lstm_out[:, -1, :] # Last frame representation
        return self.fc(self.dropout(last_hidden))
