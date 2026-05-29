from __future__ import annotations
import cv2
import numpy as np
import time
from collections import deque

class Visualizer:
    def __init__(self) -> None:
        self._timestamps: deque[float] = deque(maxlen=30)

    def _calculate_fps(self) -> float:
        self._timestamps.append(time.perf_counter())
        if self._timestamps.maxlen is not None and len(self._timestamps) < self._timestamps.maxlen:
            return 0.0
        return len(self._timestamps) / (self._timestamps[-1] - self._timestamps[0])

    def draw_info(
        self,
        frame: np.ndarray,
        prediction: str,
        confidence: float,
        fps: float,
        mode: str,
        has_hand: bool
    ) -> np.ndarray:
        self._calculate_fps()
        
        output = frame.copy()
        overlay = output.copy()
        
        rect_h = 115 if (has_hand and confidence >= 0.6) else 90
        cv2.rectangle(overlay, (10, 10), (300, 10 + rect_h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, output, 0.5, 0, output)
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        scale = 0.6
        color = (255, 255, 255)
        thick = 2
        
        curr_y = 35
        cv2.putText(output, f"Mode: {mode}", (20, curr_y), font, scale, color, thick)
        
        curr_y += 25
        if not has_hand:
            text = "No hand detected"
        elif confidence < 0.6:
            text = "Unknown"
        else:
            text = f"Prediction: {prediction}"
        cv2.putText(output, text, (20, curr_y), font, scale, color, thick)
        
        if has_hand and confidence >= 0.6:
            curr_y += 25
            cv2.putText(output, f"Confidence: {confidence:.2%}", (20, curr_y), font, scale, color, thick)
            
        curr_y += 25
        cv2.putText(output, f"FPS: {fps:.0f}", (20, curr_y), font, scale, color, thick)
        
        return output
