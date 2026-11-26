"""Factory pattern: build a ready-to-train Hospital from a Flower Context.

A Hospital owns its own data (never leaves the process), its audit trail and
its event bus. Built once per process and cached by (name, run_id).
Synthetic rows (config.yaml -> augment) are appended to the train rows here.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from hospital_fl import settings
from hospital_fl.augment import store
from hospital_fl.data.cleaner import clean
from hospital_fl.data.loader import load_hospital
from hospital_fl.data.splitter import Split, split
from hospital_fl.report.bus_factory import make_bus
from hospital_fl.report.observer import EventBus


@dataclass(frozen=True)
class Hospital:
    name: str
    split: Split
    audit: list[dict]
    bus: EventBus

    @property
    def n_features(self) -> int:
        return self.split.x_train.shape[1]


def hospital_name(node_config: dict, cfg: dict) -> str:
    """Deployment passes hospital='x'; simulation passes partition-id=N."""
    hospitals = cfg["data"]["hospitals"]
    return node_config.get("hospital") or hospitals[int(node_config["partition-id"])]


@lru_cache(maxsize=None)
def build_hospital(name: str, run_id: int = 0) -> Hospital:
    cfg = settings.load()
    bus = make_bus(f"hospital_{name}", run_id)
    frame, audit = clean(load_hospital(name, cfg), cfg)
    data = store.extend(split(frame, cfg), name, cfg)
    bus.publish("data_prepared", hospital=name, features=settings.features(cfg),
                cleaning=audit, split=data.summary())
    return Hospital(name, data, audit, bus)


def from_context(context) -> Hospital:
    name = hospital_name(context.node_config, settings.load())
    return build_hospital(name, context.run_id)


def class_balance(y: np.ndarray) -> dict:
    return {"positives": int(y.sum()), "negatives": int(len(y) - y.sum())}
