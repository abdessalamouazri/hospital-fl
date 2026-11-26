"""Single entry point for configuration. Loads config.yaml once."""
import os
from functools import lru_cache
from pathlib import Path

import yaml

# Flower copies the app before running it, so the package location is not the
# project root. Resolve it from the env var (Docker) or the working directory.
ROOT = Path(os.environ.get("HOSPITAL_FL_ROOT", Path.cwd())).resolve()
# HOSPITAL_FL_CONFIG lets a sweep point every process at an alternative config.
CONFIG_PATH = Path(os.environ.get("HOSPITAL_FL_CONFIG", ROOT / "config.yaml"))


@lru_cache(maxsize=1)
def load(path: Path = CONFIG_PATH) -> dict:
    """Return the full config as a plain dict (cached)."""
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def raw_features(cfg: dict) -> list[str]:
    """Columns a patient is described with: all columns minus target minus dropped."""
    data = cfg["data"]
    excluded = set(data["drop_columns"]) | {data["target"]}
    return [col for col in data["columns"] if col not in excluded]


def features(cfg: dict) -> list[str]:
    """Model inputs, in order: raw columns with one-hot expansion, then the
    missing indicators. Derived from config only, so the server knows the
    input width without seeing any data."""
    data = cfg["data"]
    one_hot = data.get("one_hot", {})
    expand = lambda col: [f"{col}_{v}" for v in one_hot.get(col, [])] or [col]  # noqa: E731
    inputs = [name for col in raw_features(cfg) for name in expand(col)]
    return inputs + [f"{col}_missing" for col in data.get("missing_indicators", [])]
