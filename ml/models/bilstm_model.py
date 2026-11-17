"""
Bidirectional LSTM Architecture for ISL Gesture Recognition
Processes sequential (30, feature_dim) landmark inputs to classify dynamic and static signs.
"""

import torch
import torch.nn as nn

class ISLBiLSTM(nn.Module):
    def __init__(
        self,
        input_dim: int = 225,
        hidden_dim: int = 128,
        num_layers: int = 2,
        num_classes: int = 50,
        dropout: float = 0.3
    ):
        super(ISLBiLSTM, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.num_classes = num_classes

        # Bidirectional LSTM Layer
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0
        )

        # Batch normalization for temporal features
        self.batch_norm = nn.BatchNorm1d(hidden_dim * 2)
        
        # Regularization Dropout
        self.dropout = nn.Dropout(dropout)
        
        # Fully connected classification head
        self.fc1 = nn.Linear(hidden_dim * 2, 128)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(128, num_classes)

    def forward(self, x):
        """
        Input shape: (batch_size, seq_len, input_dim)
        Output shape: (batch_size, num_classes)
        """
        # LSTM forward pass
        lstm_out, (hn, cn) = self.lstm(x)
        
        # Use last temporal hidden state or global average pooling over sequence
        # Global max + average pooling over time for robust gesture boundary handling
        avg_pool = torch.mean(lstm_out, dim=1) # (batch_size, hidden_dim * 2)
        max_pool, _ = torch.max(lstm_out, dim=1) # (batch_size, hidden_dim * 2)
        pooled = (avg_pool + max_pool) / 2.0
        
        # Batch Norm & Dropout
        normed = self.batch_norm(pooled)
        dropped = self.dropout(normed)
        
        # Dense classification head
        dense = self.relu(self.fc1(dropped))
        logits = self.fc2(dense)
        return logits

    def predict_proba(self, x):
        """Returns softmax probabilities."""
        logits = self.forward(x)
        return torch.softmax(logits, dim=-1)
