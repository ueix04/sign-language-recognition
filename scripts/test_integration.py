"""Phase 10: v0.1 MVP integration check."""
import subprocess
import sys

sys.path.insert(0, "D:\\work\\Project\\sign-language-recognition")

from src.config_loader import load_config
from src.hand_detector import HandDetector
import numpy as np


def test_cli_help():
    result = subprocess.run(
        ["D:\\develop_tools\\anaconda3\\envs\\pytorch\\python.exe", "app.py", "--help"],
        capture_output=True, text=True,
        cwd="D:\\work\\Project\\sign-language-recognition"
    )
    assert "--mode" in result.stdout
    assert "--source" in result.stdout
    assert "--no-landmarks" in result.stdout
    print("PASS: --help output correct")


def test_cli_defaults():
    from app import parse_args
    args = parse_args([])
    assert args.mode == "alphabet"
    assert args.source == 0
    assert args.width == 1280
    assert args.height == 720
    assert args.no_landmarks is False
    print("PASS: CLI defaults correct")


def test_cli_custom_args():
    from app import parse_args
    args = parse_args(["--mode", "number", "--source", "2", "--width", "640", "--height", "480", "--no-landmarks"])
    assert args.mode == "number"
    assert args.source == 2
    assert args.no_landmarks is True
    print("PASS: CLI custom args correct")


def test_config_loading():
    config = load_config()
    assert config["camera"]["width"] == 1280
    assert config["runtime"]["confidence_threshold"] == 0.6
    assert "alphabet" in config["models"]
    print("PASS: config loading correct")


def test_fallback_to_mock():
    from app import _create_classifier
    from src.classifier import MockClassifier
    config = load_config()
    classifier = _create_classifier("alphabet", config)
    assert isinstance(classifier, MockClassifier)
    print("PASS: Fallback to MockClassifier when .pth missing")


def test_mock_prediction():
    from app import _create_classifier
    from src.classifier import MockClassifier
    config = load_config()
    classifier = _create_classifier("alphabet", config)
    fake_landmarks = [{"x": 0.1 * i, "y": 0.2 * i, "z": 0.3 * i} for i in range(21)]
    result = classifier.predict(fake_landmarks)
    assert "label" in result
    assert "confidence" in result
    assert "is_confident" in result
    print(f"PASS: MockClassifier predict -> {result['label']} (conf={result['confidence']:.3f})")


def test_hand_detector_no_hand():
    detector = HandDetector()
    blank = np.zeros((480, 640, 3), dtype=np.uint8)
    det_result = detector.detect(blank)
    assert det_result["has_hand"] is False
    detector.close()
    print("PASS: HandDetector no-hand on blank frame")


if __name__ == "__main__":
    print("=== Phase 10: v0.1 MVP Integration Checks ===\n")
    test_cli_help()
    test_cli_defaults()
    test_cli_custom_args()
    test_config_loading()
    test_fallback_to_mock()
    test_mock_prediction()
    test_hand_detector_no_hand()
    print("\n=== ALL INTEGRATION CHECKS PASSED ===")
