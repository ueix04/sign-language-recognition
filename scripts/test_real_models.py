"""Test loading real .pth models and running predictions."""
import sys
sys.path.insert(0, "D:\\work\\Project\\sign-language-recognition")

from src.classifier import GestureClassifier

fake = [{"x": 0.1 * i, "y": 0.2 * i, "z": 0.3 * i} for i in range(21)]

# Alphabet model
print("Testing alphabet model (26 classes)...")
gc_a = GestureClassifier(
    weight_path="D:\\work\\Project\\sign-language-recognition\\models\\CNN_model_alphabet_SIBI.pth",
    labels_path="D:\\work\\Project\\sign-language-recognition\\labels\\alphabet.json",
)
print(f"  Device: {gc_a.device}")
print(f"  Labels: {len(gc_a.labels)} classes")
r = gc_a.predict(fake)
print(f"  Predict: {r['label']} (conf={r['confidence']:.4f})")

# Number model
print("\nTesting number model (9 classes)...")
gc_n = GestureClassifier(
    weight_path="D:\\work\\Project\\sign-language-recognition\\models\\CNN_model_number_SIBI.pth",
    labels_path="D:\\work\\Project\\sign-language-recognition\\labels\\number.json",
)
print(f"  Device: {gc_n.device}")
print(f"  Labels: {len(gc_n.labels)} classes")
r = gc_n.predict(fake)
print(f"  Predict: {r['label']} (conf={r['confidence']:.4f})")

print("\nBOTH MODELS LOADED AND PREDICT SUCCESSFULLY")
