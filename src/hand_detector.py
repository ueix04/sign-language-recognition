"""手部检测模块 — HandDetector。

使用 MediaPipe Tasks HandLandmarker 检测手部并提取 21 个关键点，
支持关键点绘制和归一化处理。
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

mp_hand_connections = vision.HandLandmarksConnections
mp_drawing = vision.drawing_utils
mp_drawing_styles = vision.drawing_styles


class HandDetector:
    """MediaPipe HandLandmarker 封装，支持关键点提取和绘制。"""

    def __init__(
        self,
        model_path: str = "",
        num_hands: int = 1,
    ) -> None:
        """初始化 HandLandmarker 检测器。

        Args:
            model_path: hand_landmarker.task 模型文件路径。
            num_hands: 最大检测手数，默认 1。
        """
        resolved = Path(model_path).resolve() if model_path else Path(
            __file__).resolve().parent.parent / "models" / "hand_landmarker.task"
        model_path_str = str(resolved)

        if not Path(model_path_str).exists():
            raise FileNotFoundError(
                f"HandLandmarker model not found: {model_path_str}. "
                f"Download from: https://storage.googleapis.com/mediapipe-models/"
                f"hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            )

        base_options = python.BaseOptions(model_asset_path=model_path_str)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
        )
        self._detector = vision.HandLandmarker.create_from_options(options)

    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """对输入帧执行手部检测。

        Args:
            frame: BGR 格式图像帧。

        Returns:
            包含检测结果的字典：
            - has_hand: bool
            - landmarks: List[List[Dict]] — 每只手 21 个关键点 [{x, y, z}, ...]
            - normalized_landmarks: List[List[Dict]] — 平移归一化后的关键点
            - handedness: List[str] — 左右手标签
            - annotated_frame: np.ndarray — 绘制了关键点的帧
        """
        h, w = frame.shape[:2]
        annotated = frame.copy()

        if self._detector is None:
            return _empty_result(annotated)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        timestamp_ms = int(time.time() * 1000)
        result = self._detector.detect_for_video(mp_image, timestamp_ms)

        if not result.hand_landmarks:
            return _empty_result(annotated)

        all_landmarks: List[List[Dict[str, float]]] = []
        all_normalized: List[List[Dict[str, float]]] = []
        all_handedness: List[str] = []

        for hand_landmarks, handedness in zip(
            result.hand_landmarks, result.handedness
        ):
            landmarks = [
                {"x": lm.x, "y": lm.y, "z": lm.z}
                for lm in hand_landmarks
            ]
            all_landmarks.append(landmarks)
            all_normalized.append(normalize_landmarks(landmarks))

            label = handedness[0].category_name if handedness else "Unknown"
            all_handedness.append(label)

            mp_drawing.draw_landmarks(
                annotated,
                hand_landmarks,
                mp_hand_connections.HAND_CONNECTIONS,
                mp_drawing_styles.get_default_hand_landmarks_style(),
                mp_drawing_styles.get_default_hand_connections_style(),
            )

        return {
            "has_hand": True,
            "landmarks": all_landmarks,
            "normalized_landmarks": all_normalized,
            "handedness": all_handedness,
            "annotated_frame": annotated,
        }

    def close(self) -> None:
        """释放 HandLandmarker 资源。"""
        if self._detector is not None:
            self._detector.close()
            self._detector = None


def _empty_result(frame: np.ndarray) -> Dict[str, Any]:
    """返回无手部检测时的空结果。"""
    return {
        "has_hand": False,
        "landmarks": [],
        "normalized_landmarks": [],
        "handedness": [],
        "annotated_frame": frame,
    }


def normalize_landmarks(
    landmarks: List[Dict[str, float]],
) -> List[Dict[str, float]]:
    """Min-Max 平移归一化：将关键点平移至原点（减去各轴最小值）。

    Args:
        landmarks: 原始关键点列表 [{x, y, z}, ...]。

    Returns:
        归一化后的关键点列表。
    """
    xs = [p["x"] for p in landmarks]
    ys = [p["y"] for p in landmarks]
    zs = [p["z"] for p in landmarks]

    min_x, min_y, min_z = min(xs), min(ys), min(zs)

    return [
        {"x": p["x"] - min_x, "y": p["y"] - min_y, "z": p["z"] - min_z}
        for p in landmarks
    ]


def main() -> None:
    """独立测试：打开摄像头运行手部检测，按 q 退出。"""
    import sys

    from src.camera import CameraStream

    try:
        source = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    except ValueError:
        source = 0

    try:
        cam = CameraStream(source=source, width=640, height=480)
    except RuntimeError as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    try:
        detector = HandDetector()
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    print("Hand detector running. Press 'q' to quit.")

    while True:
        success, frame = cam.read()
        if not success or frame is None:
            print("Failed to read frame")
            break

        result = detector.detect(frame)
        display = result["annotated_frame"]

        if result["has_hand"]:
            info = f"Hands: {len(result['landmarks'])} | "
            info += ", ".join(result["handedness"])
            cv2.putText(display, info, (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            cv2.putText(display, "No hand detected", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        cv2.imshow("Hand Detection Test", display)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    detector.close()
    cam.release()
    cv2.destroyAllWindows()
    print("Hand detector closed.")


if __name__ == "__main__":
    main()
