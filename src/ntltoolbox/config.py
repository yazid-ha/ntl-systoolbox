import yaml
from pathlib import Path

CONFIG_PATH = Path("config.yaml")


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError("config.yaml introuvable")

    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)
