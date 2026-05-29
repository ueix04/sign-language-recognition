from __future__ import annotations
from torch.nn import Linear, ReLU, Sequential, Conv1d, MaxPool1d, Module, BatchNorm1d, Dropout
import torch

class CNNModel(Module):
    def __init__(self, num_classes: int = 26) -> None:
        super().__init__()
        self.cnnLayers = Sequential(
            Conv1d(63, 32, 3, 1, 2), BatchNorm1d(32), ReLU(),
            Conv1d(32, 64, 3, 1, 2), BatchNorm1d(64), ReLU(), MaxPool1d(2, 2),
            Conv1d(64, 128, 3, 1, 2), BatchNorm1d(128), ReLU(), Dropout(0.3),
            Conv1d(128, 256, 3, 1, 2), BatchNorm1d(256), ReLU(), MaxPool1d(2, 2),
            Conv1d(256, 512, 5, 1, 2), BatchNorm1d(512), ReLU(), MaxPool1d(2, 2),
            Conv1d(512, 512, 5, 1, 2), BatchNorm1d(512), ReLU(), Dropout(0.4),
        )
        final_feat = 512
        self.linearLayers = Sequential(
            Linear(final_feat, num_classes),
            BatchNorm1d(num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.cnnLayers(x)
        x = x.view(x.size(0), -1)
        x = self.linearLayers(x)
        return x
