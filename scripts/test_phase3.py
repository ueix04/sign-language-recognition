"""Phase 3 verification: test HandDetector init, model loading, and no-hand case."""
import sys
import time
import numpy as np

sys.path.insert(0, "D:\\work\\Project\\sign-language-recognition")

from src.hand_detector import HandDetector, normalize_landmarks


def approx(a, b, tol=1e-10):
    return all(abs(a[k] - b[k]) < tol for k in a)


# Test 1: init with model loading
print("Test 1: HandDetector init...")
detector = HandDetector()
print("  PASS: Model loaded successfully")

# Test 2: no-hand case
print("Test 2: No hand detection on blank frame...")
frame = np.zeros((480, 640, 3), dtype=np.uint8)
result = detector.detect(frame)
assert result["has_hand"] is False, f"Expected False, got {result['has_hand']}"
assert len(result["landmarks"]) == 0
assert result["annotated_frame"] is not None
print("  PASS: No hand correctly detected")

# Test 3: normalize_landmarks
print("Test 3: normalize_landmarks...")
landmarks = [
    {"x": 0.5, "y": 0.3, "z": 0.1},
    {"x": 0.6, "y": 0.4, "z": 0.2},
    {"x": 0.7, "y": 0.5, "z": 0.3},
]
norm = normalize_landmarks(landmarks)
assert norm[0] == {"x": 0.0, "y": 0.0, "z": 0.0}, f"norm[0]: {norm[0]}"
assert approx(norm[1], {"x": 0.1, "y": 0.1, "z": 0.1}), f"norm[1]: {norm[1]}"
assert approx(norm[2], {"x": 0.2, "y": 0.2, "z": 0.2}), f"norm[2]: {norm[2]}"
print("  PASS: Normalization correct")

# Test 4: close
print("Test 4: HandDetector close...")
detector.close()
print("  PASS: Close OK")

print("\nALL PHASE 3 TESTS PASSED")
