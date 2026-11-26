"""One hospital's encoded arrays. Real rows come from the stratified split;
synthetic rows (optional, config.yaml -> augment) are appended to the TRAIN
rows only and only when the model takes gradient steps. The scaler moments,
the prior, validation and test never see a synthetic patient."""
from dataclasses import dataclass, field

import numpy as np

Arrays = tuple[np.ndarray, np.ndarray, np.ndarray]
EMPTY = lambda: np.zeros((0,), dtype=np.float32)  # noqa: E731


@dataclass(frozen=True)
class Split:
    x_train: np.ndarray
    y_train: np.ndarray
    x_val: np.ndarray
    y_val: np.ndarray
    x_test: np.ndarray
    y_test: np.ndarray
    fill: dict  # imputation values fitted on the training rows
    x_synth: np.ndarray = field(default_factory=EMPTY)
    y_synth: np.ndarray = field(default_factory=EMPTY)

    @property
    def scaler_mean(self) -> list[float]:
        return self.x_train.mean(axis=0).tolist()

    @property
    def scaler_scale(self) -> list[float]:
        std = self.x_train.std(axis=0)
        return np.where(std > 0, std, 1.0).tolist()  # constant input: leave it unscaled, as sklearn does

    @property
    def prior(self) -> float:
        return float(self.y_train.mean())

    @property
    def y_fit(self) -> np.ndarray:
        """Labels the optimiser sees: real training rows, then synthetic ones."""
        return np.concatenate([self.y_train, self.y_synth]).astype(np.float32)

    def with_synthetic(self, x: np.ndarray, y: np.ndarray) -> "Split":
        assert x.shape[1:] == self.x_train.shape[1:] and len(x) == len(y)
        return Split(self.x_train, self.y_train, self.x_val, self.y_val, self.x_test, self.y_test, self.fill,
                     x.astype(np.float32), y.astype(np.float32))

    def summary(self) -> dict:
        return {"train_rows": len(self.y_train), "synthetic_rows": len(self.y_synth), "val_rows": len(self.y_val),
                "test_rows": len(self.y_test), "prior": round(self.prior, 3),
                "imputation_fill": {k: round(v, 3) for k, v in self.fill.items()},
                "scaler_mean": [round(v, 3) for v in self.scaler_mean],
                "scaler_scale": [round(v, 3) for v in self.scaler_scale]}

    def moments(self) -> dict:
        """Sufficient statistics for a pooled scaler: no patient row leaves, real rows only."""
        x = self.x_train.astype(np.float64)
        return {"sum": x.sum(axis=0).tolist(), "sum_sq": (x ** 2).sum(axis=0).tolist(),
                "n": len(x), "positives": int(self.y_train.sum())}

    def standardised(self, mean: list[float], scale: list[float]) -> Arrays:
        """z = (x - mean) / scale for (train + synthetic), val and test, with the given statistics."""
        m = np.asarray(mean, dtype=np.float32)
        s = np.asarray(scale, dtype=np.float32)
        x_fit = np.concatenate([self.x_train, self.x_synth.reshape(-1, self.x_train.shape[1])]).astype(np.float32)
        return (x_fit - m) / s, (self.x_val - m) / s, (self.x_test - m) / s
