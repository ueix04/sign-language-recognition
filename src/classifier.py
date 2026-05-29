from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import torch

from src.CNNModel import CNNModel


def _preprocess_landmarks(
    landmarks: List[Dict[str, float]],
) -> torch.Tensor:
    xs = [p["x"] for p in landmarks]
    ys = [p["y"] for p in landmarks]
    zs = [p["z"] for p in landmarks]
    min_x, min_y, min_z = min(xs), min(ys), min(zs)
    coords = []
    for p in landmarks:
        coords.extend([p["x"] - min_x, p["y"] - min_y, p["z"] - min_z])
    arr = np.array(coords, dtype=np.float32).reshape(1, 63, 1)
    return torch.from_numpy(arr)


def _load_labels(path: str | Path) -> Dict[int, str]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Labels file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        raw: Dict[str, str] = json.load(f)
    return {int(k): v for k, v in raw.items()}


class GestureClassifier:
    def __init__(
        self,
        weight_path: str | Path,
        labels_path: str | Path,
        confidence_threshold: float = 0.6,
        num_classes: int = 26,
    ) -> None:
        self._labels = _load_labels(labels_path)
        self._threshold = confidence_threshold
        self._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self._model = CNNModel(num_classes=num_classes)
        weight_path = Path(weight_path)
        if not weight_path.exists():
            raise FileNotFoundError(f"Model weight not found: {weight_path}")
        state = torch.load(weight_path, map_location=self._device, weights_only=True)
        self._model.load_state_dict(state)
        self._model.to(self._device)
        self._model.eval()

    def predict(self, landmarks: List[Dict[str, float]]) -> Dict[str, Any]:
        tensor = _preprocess_landmarks(landmarks).to(self._device)
        with torch.no_grad():
            outputs = self._model(tensor)
            probs = torch.softmax(outputs, dim=1)
            confidence, idx = torch.max(probs, 1)
            confidence = confidence.item()
            class_idx = idx.item()

        label = self._labels.get(class_idx, "Unknown")
        is_confident = confidence >= self._threshold
        return {
            "label": label if is_confident else "Unknown",
            "confidence": confidence,
            "is_confident": is_confident,
            "class_index": class_idx,
        }

    @property
    def labels(self) -> Dict[int, str]:
        return dict(self._labels)

    @property
    def device(self) -> torch.device:
        return self._device


class MockClassifier:
    def __init__(
        self,
        labels_path: str | Path,
        confidence_threshold: float = 0.6,
    ) -> None:
        self._labels = _load_labels(labels_path)
        self._threshold = confidence_threshold

    def predict(self, landmarks: List[Dict[str, float]]) -> Dict[str, Any]:
        class_idx = random.choice(list(self._labels.keys()))
        confidence = random.uniform(self._threshold - 0.2, min(1.0, self._threshold + 0.3))
        is_confident = confidence >= self._threshold
        return {
            "label": self._labels[class_idx] if is_confident else "Unknown",
            "confidence": confidence,
            "is_confident": is_confident,
            "class_index": class_idx,
        }

    @property
    def labels(self) -> Dict[int, str]:
        return dict(self._labels)
