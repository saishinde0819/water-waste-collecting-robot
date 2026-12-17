from robot.config import load_config

def test_load_config():
    cfg = load_config("config.yaml")
    assert cfg["hardware"]["enable_motors"] is False
    assert len(cfg["model"]["class_names"]) >= 6
