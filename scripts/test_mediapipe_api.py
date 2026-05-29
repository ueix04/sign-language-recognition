"""测试 MediaPipe Tasks API 的手部关键点检测。"""

import sys
import time

try:
    from mediapipe.tasks.python import BaseOptions
    from mediapipe.tasks.python.vision import (
        HandLandmarker,
        HandLandmarkerOptions,
        RunningMode,
    )
    from mediapipe.tasks.python.vision.drawing_utils import draw_landmarks
    print("Tasks API imports OK")
except ImportError as e:
    print(f"Tasks API import error: {e}")
    sys.exit(1)

# Check if there's a built-in model path
try:
    import mediapipe as mp
    print(f"MediaPipe version: {mp.__version__}")
    print(f"MediaPipe path: {mp.__path__}")
except Exception as e:
    print(f"MediaPipe base import error: {e}")

# Try to find model file
import subprocess
result = subprocess.run(
    ["where", "hand_landmarker.task"],
    capture_output=True, text=True, shell=True
)
print(f"Model search: {result.stdout or 'not found'}")

# Check the package for bundled models
from pathlib import Path
mp_path = Path(mp.__path__[0])
for f in mp_path.rglob("*"):
    if f.suffix in (".task", ".tflite", ".pth"):
        print(f"Found model: {f.relative_to(mp_path)}")

print("Script completed")
