from __future__ import annotations

import argparse
import sys
import time as time_module
from pathlib import Path

import cv2

from src.camera import CameraStream
from src.classifier import GestureClassifier, MockClassifier
from src.config_loader import load_config
from src.hand_detector import HandDetector
from src.visualizer import Visualizer


def _create_classifier(
    mode: str,
    config: dict,
) -> GestureClassifier | MockClassifier:
    model_cfg = config["models"][mode]
    weight_path = str(Path(__file__).resolve().parent / model_cfg["weight_path"])
    labels_path = str(Path(__file__).resolve().parent / model_cfg["labels_path"])
    threshold = config["runtime"]["confidence_threshold"]
    num_classes = 26 if mode == "alphabet" else 9

    try:
        return GestureClassifier(
            weight_path=weight_path,
            labels_path=labels_path,
            confidence_threshold=threshold,
            num_classes=num_classes,
        )
    except FileNotFoundError as e:
        print(f"WARNING: Cannot load real model - {e}")
        print("Falling back to MockClassifier for demonstration.")
        return MockClassifier(
            labels_path=labels_path,
            confidence_threshold=threshold,
        )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Real-Time Sign Language Recognition"
    )
    parser.add_argument(
        "--mode",
        choices=["alphabet", "number"],
        default="alphabet",
        help="Recognition mode (default: alphabet)",
    )
    parser.add_argument(
        "--source",
        type=int,
        default=0,
        help="Camera source index (default: 0)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1280,
        help="Camera capture width (default: 1280)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=720,
        help="Camera capture height (default: 720)",
    )
    parser.add_argument(
        "--no-landmarks",
        action="store_true",
        help="Hide hand landmark overlay",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    config = load_config()

    cam: CameraStream | None = None
    detector: HandDetector | None = None

    try:
        cam = CameraStream(
            source=args.source,
            width=args.width,
            height=args.height,
        )
        print(f"Camera opened: {cam.width}x{cam.height}")

        detector = HandDetector()
        print("HandDetector initialized.")

        classifier = _create_classifier(args.mode, config)
        print(f"Classifier ready ({type(classifier).__name__}).")

        visualizer = Visualizer()
        print("Visualizer ready.")

        mode_display = args.mode.capitalize()

        print("Press 'q' to quit.")

        fps_tracker: list[float] = []

        while True:
            success, frame = cam.read()
            if not success or frame is None:
                print("Failed to read frame")
                break

            start = time_module.perf_counter()

            det_result = detector.detect(frame)
            has_hand = det_result["has_hand"]

            if has_hand and det_result["landmarks"]:
                landmarks = det_result["normalized_landmarks"][0]
                pred_result = classifier.predict(landmarks)
                prediction = pred_result["label"]
                confidence = pred_result["confidence"]
            else:
                prediction = ""
                confidence = 0.0

            elapsed = time_module.perf_counter() - start
            fps_tracker.append(elapsed)
            if len(fps_tracker) > 30:
                fps_tracker.pop(0)
            fps = len(fps_tracker) / sum(fps_tracker) if fps_tracker else 0.0

            display = det_result["annotated_frame"]

            if args.no_landmarks:
                display = frame.copy()

            display = visualizer.draw_info(
                frame=display,
                prediction=prediction,
                confidence=confidence,
                fps=fps,
                mode=mode_display,
                has_hand=has_hand,
            )

            cv2.imshow("Sign Language Recognition", display)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except RuntimeError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    finally:
        if detector is not None:
            detector.close()
        if cam is not None:
            cam.release()
        cv2.destroyAllWindows()
        print("Resources released. Exiting.")


if __name__ == "__main__":
    main()
