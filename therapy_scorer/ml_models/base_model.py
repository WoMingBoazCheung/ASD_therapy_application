import torch
import torch.nn as nn
import torch.nn.functional as F

class BaseScoringModel(nn.Module):
    def __init__(self, input_dim: int, hidden_dim: int = 64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.BatchNorm1d(hidden_dim),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.BatchNorm1d(hidden_dim),
            nn.Linear(hidden_dim, 1),  # Output: scalar score
            nn.Sigmoid()  # Normalize to [0, 1] range
        )

    def forward(self, x):
        return self.net(x).squeeze(1)  # Return shape: (batch,)
