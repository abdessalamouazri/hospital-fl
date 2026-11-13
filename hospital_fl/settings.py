"""Single entry point for configuration. Loads config.yaml once."""
import os
from functools import lru_cache
from pathlib import Path

import yaml

# Flower copies the app before running it, so the package location is not the
# project root. Resolve it from the env var (Docker) or the working directory.
ROOT = Path(os.environ.get("HOSPITAL_FL_ROOT", Path.cwd())).resolve()
CONFIG_PATH = ROOT / "config.yaml"


@lru_cache(maxsize=1)
def load(path: Path = CONFIG_PATH) -> dict:
    """Return the full config as a plain dict (cached)."""
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def features(cfg: dict) -> list[str]:
    """Feature columns = all columns minus target minus dropped columns."""
    data = cfg["data"]
    excluded = set(data["drop_columns"]) | {data["target"]}
    return [col for col in data["columns"] if col not in excluded]
