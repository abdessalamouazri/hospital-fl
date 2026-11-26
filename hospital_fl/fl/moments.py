"""Query round, run once before training: every hospital returns the sums of
its training features (not the rows) and the server pools them into one
mean/std and one prior. Those three vectors are then broadcast inside the
round config, so every hospital standardises the same way (fix for the
"four scalers, one network" problem) and knows the pooled prior (fix for
label shift). Each hospital's own imputation values ride along, so the model
card can later score a patient with a missing exercise test the same way.
"""
import math

from flwr.app import ConfigRecord, MessageType, RecordDict
from flwr.serverapp import Grid
from flwr.serverapp.strategy.strategy_utils import sample_nodes

from hospital_fl.settings import raw_features

Reply = tuple[str, dict]  # (hospital name, moments dict from Split.moments())


def _per_hospital(name: str, m: dict, names: list[str]) -> dict:
    return {"train_rows": int(m["n"]), "synthetic_rows": int(m.get("synthetic_rows", 0)), "prior": m["positives"] / m["n"],
            "scaler_mean": list(m["local_mean"]), "scaler_scale": list(m["local_scale"]),
            "fill": dict(zip(names, m.get("fill", [])))}


def pool(replies: list[Reply], names: list[str] = ()) -> dict:
    """Pooled mean, std (population) and prior from per-hospital sums."""
    n = sum(m["n"] for _, m in replies)
    width = len(replies[0][1]["sum"])
    mean = [sum(m["sum"][j] for _, m in replies) / n for j in range(width)]
    second = [sum(m["sum_sq"][j] for _, m in replies) / n for j in range(width)]
    scale = [math.sqrt(max(s2 - mu ** 2, 1e-12)) for s2, mu in zip(second, mean)]
    return {
        "scaler_mean": mean,
        "scaler_scale": scale,
        "global_prior": sum(m["positives"] for _, m in replies) / n,
        "train_rows": n,
        "hospitals": {name: _per_hospital(name, m, list(names)) for name, m in replies},
    }


def collect(grid: Grid, cfg: dict) -> dict:
    """Ask every hospital for its moments and pool them."""
    n_nodes = len(cfg["data"]["hospitals"])
    node_ids, _ = sample_nodes(grid, n_nodes, n_nodes)
    content = RecordDict({"config": ConfigRecord({"purpose": "moments"})})
    messages = [grid.create_message(content, MessageType.QUERY, nid, "0") for nid in node_ids]
    replies = grid.send_and_receive(messages)
    return pool([(str(r.content["meta"]["hospital"]), dict(r.content["moments"])) for r in replies], raw_features(cfg))


def shared_config(pooled: dict) -> ConfigRecord:
    """What travels to the hospitals each round, next to the weights."""
    return ConfigRecord({
        "scaler_mean": list(pooled["scaler_mean"]),
        "scaler_scale": list(pooled["scaler_scale"]),
        "global_prior": float(pooled["global_prior"]),
    })
