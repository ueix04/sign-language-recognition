"""测试 HandDetector 初始化和边界情况。"""

import numpy as np
from src.hand_detector import HandDetector, normalize_landmarks


def test_no_hand():
    """无手部时返回 has_hand=False。"""
    detector = HandDetector()
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = detector.detect(frame)
    assert result["has_hand"] is False
    assert len(result["landmarks"]) == 0
    assert result["annotated_frame"] is not None
    detector.close()
    print("PASS: test_no_hand")


def test_normalize():
    """归一化后第一个点应为 (0,0,0)。"""
    landmarks = [
        {"x": 0.5, "y": 0.3, "z": 0.1},
        {"x": 0.6, "y": 0.4, "z": 0.2},
        {"x": 0.7, "y": 0.5, "z": 0.3},
    ]
    norm = normalize_landmarks(landmarks)
    assert norm[0] == {"x": 0.0, "y": 0.0, "z": 0.0}

    def approx(a, b, tol=1e-10):
        return all(abs(a[k] - b[k]) < tol for k in a)

    assert approx(norm[1], {"x": 0.1, "y": 0.1, "z": 0.1}), f"norm[1]: {norm[1]}"
    print("PASS: test_normalize")


if __name__ == "__main__":
    test_normalize()
    test_no_hand()
    print("All tests passed!")
