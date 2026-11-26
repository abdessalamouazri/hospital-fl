"""Non-federated baselines on the same splits: the price of privacy.

  central-same-arch  the configured network trained on all hospitals' training rows pooled
  logistic      sklearn logistic regression, pooled
  gbdt          sklearn gradient-boosted trees, pooled
Each is scored per hospital on the test rows (pooled scaler, no prior shift:
a central model sees the true mix). Writes reports/baselines.md.

    python scripts/baselines.py
"""
import numpy as np
import torch
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

from hospital_fl import settings
from hospital_fl.fl.hospital import build_hospital
from hospital_fl.model import trainer
from hospital_fl.model.mlp import build_model
from hospital_fl.report import metrics
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.tables import table

COLS = ["model", "hospital", "n", "majority_baseline", "accuracy", "auc", "sensitivity", "specificity", "brier", "log_loss"]


def pooled(cfg: dict) -> tuple[dict, np.ndarray, np.ndarray]:
    hospitals = {name: build_hospital(name) for name in cfg["data"]["hospitals"]}
    x = np.concatenate([h.split.x_train for h in hospitals.values()])
    y = np.concatenate([h.split.y_train for h in hospitals.values()])
    return hospitals, x, y


def central_mlp(cfg: dict, x: np.ndarray, y: np.ndarray, epochs: int):
    model = build_model(x.shape[1], cfg)
    local = {**cfg, "train": {**cfg["train"], "local_epochs": epochs, "proximal_mu": 0.0}}
    trainer.train(model, x, y, local)
    return lambda xt: 1 / (1 + np.exp(-model(torch.from_numpy(xt)).detach().numpy()))


def main() -> None:
    cfg = settings.load()
    hospitals, x, y = pooled(cfg)
    mean, scale = x.mean(axis=0), np.where(x.std(axis=0) > 0, x.std(axis=0), 1.0)
    z = lambda a: ((a - mean) / scale).astype(np.float32)  # noqa: E731
    rounds = cfg["train"]["rounds"] * cfg["train"]["local_epochs"]  # same number of passes as the federation's ceiling
    models = {
        "central-same-arch": central_mlp(cfg, z(x), y, rounds),
        "logistic": LogisticRegression(max_iter=1000).fit(z(x), y).predict_proba,
        "gbdt": HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, random_state=cfg["seed"]).fit(z(x), y).predict_proba,
    }
    prob = lambda name, xt: (models[name](xt)[:, 1] if name != "central-same-arch" else models[name](xt))  # noqa: E731
    rows = []
    for name in models:
        ys, ps = [], []
        for hname, h in hospitals.items():
            yt, pt = h.split.y_test, prob(name, z(h.split.x_test))
            rows.append({"model": name, "hospital": hname, **metrics.summary(yt, pt)})
            ys.append(yt), ps.append(pt)
        rows.append({"model": name, "hospital": "**all (pooled)**", **metrics.summary(np.concatenate(ys), np.concatenate(ps))})
    text = ("# Baselines trained centrally on the pooled training rows\n\nSame splits and encoding as the federation; "
            "pooled scaler fitted on the pooled training rows. Compare with reports/evaluation.md.\n\n" + table(rows, COLS))
    (REPORTS_DIR / "baselines.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
