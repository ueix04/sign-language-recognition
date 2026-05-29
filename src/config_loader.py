import yaml
from pathlib import Path
from typing import Dict, Any, Union

DEFAULT_CONFIG: Dict[str, Any] = {
    "camera": {
        "default_source": 0,
        "width": 1280,
        "height": 720
    },
    "runtime": {
        "show_landmarks": True,
        "show_fps": True,
        "confidence_threshold": 0.6
    },
    "models": {
        "alphabet": {
            "weight_path": "models/CNN_model_alphabet_SIBI.pth",
            "labels_path": "labels/alphabet.json"
        },
        "number": {
            "weight_path": "models/CNN_model_number_SIBI.pth",
            "labels_path": "labels/number.json"
        }
    }
}

def load_config(path: Union[str, Path, None] = None) -> Dict[str, Any]:
    if path is None:
        config_path = Path(__file__).resolve().parent.parent / "config.yaml"
    else:
        config_path = Path(path)

    if not config_path.exists():
        return DEFAULT_CONFIG.copy()

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            user_config = yaml.safe_load(f) or {}
        
        config = DEFAULT_CONFIG.copy()
        config.update(user_config)
        return config
    except Exception:
        return DEFAULT_CONFIG.copy()
