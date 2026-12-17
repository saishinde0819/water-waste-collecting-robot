from pathlib import Path
import yaml

def load_config(path="config.yaml"):
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    required = ["hardware", "model", "gpio_bcm", "sensors", "control"]
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError(f"Missing configuration sections: {missing}")
    return data
