import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
from src.camera import CameraStream

def main() -> None:
    try:
        source = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    except ValueError:
        source = 0

    try:
        cam = CameraStream(source=source, width=640, height=480)
    except RuntimeError as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    print(f"Camera opened: {cam.width}x{cam.height}. Press 'q' to quit.")

    while True:
        success, frame = cam.read()
        if not success or frame is None:
            print("Failed to read frame")
            break
        cv2.putText(frame, f"{cam.width}x{cam.height}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Camera Test", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
