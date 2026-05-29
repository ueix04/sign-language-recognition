"""摄像头封装模块 — CameraStream。

提供 OpenCV 摄像头读取的封装，支持分辨率设置和资源自动释放。
"""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np


class CameraStream:
    """封装 OpenCV 摄像头读取，支持分辨率配置和上下文管理。"""

    def __init__(self, source: int = 0, width: int = 1280, height: int = 720) -> None:
        """初始化摄像头并尝试打开。

        Args:
            source: 摄像头设备索引，默认 0（主摄像头）。
            width:  期望的宽度，默认 1280。
            height: 期望的高度，默认 720。

        Raises:
            RuntimeError: 摄像头无法打开时抛出。
        """
        self._source: int = source
        self._width: int = width
        self._height: int = height
        self._cap: Optional[cv2.VideoCapture] = None
        self._open()

    def _open(self) -> None:
        """打开摄像头并设置分辨率。打开失败时抛出 RuntimeError。"""
        cap = cv2.VideoCapture(self._source)
        if not cap.isOpened():
            raise RuntimeError(
                f"Camera source not available (source={self._source}). "
                f"Check if the camera is connected and not used by another application."
            )

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)

        self._cap = cap
        self._width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self._height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    @property
    def width(self) -> int:
        """当前实际帧宽度。"""
        return self._width

    @property
    def height(self) -> int:
        """当前实际帧高度。"""
        return self._height

    @property
    def source(self) -> int:
        """摄像头设备索引。"""
        return self._source

    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        """读取一帧画面。

        Returns:
            (success, frame): success 为 False 时 frame 为 None。
        """
        if self._cap is None:
            return False, None
        ret, frame = self._cap.read()
        if not ret:
            return False, None
        return True, frame

    def release(self) -> None:
        """释放摄像头资源。可重复调用。"""
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> CameraStream:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.release()


def main() -> None:
    """独立测试：打开摄像头并读取几帧后退出。"""
    import sys

    try:
        source = int(sys.argv[1]) if len(sys.argv) > 1 else 0
        width = int(sys.argv[2]) if len(sys.argv) > 2 else 1280
        height = int(sys.argv[3]) if len(sys.argv) > 3 else 720
    except (IndexError, ValueError):
        source, width, height = 0, 1280, 720

    print(f"Opening camera source={source} width={width} height={height} ...")

    try:
        cam = CameraStream(source=source, width=width, height=height)
    except RuntimeError as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    print(f"Camera opened: {cam.width}x{cam.height}")

    for i in range(10):
        success, frame = cam.read()
        if not success or frame is None:
            print(f"Frame {i}: read failed")
            continue
        print(f"Frame {i}: {frame.shape[1]}x{frame.shape[0]}, dtype={frame.dtype}")

    cam.release()
    print("Camera released.")


if __name__ == "__main__":
    main()
