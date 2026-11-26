import json

import numpy as np
import pytest

from hospital_fl.augment import cvae, fidelity, show, snap, store, synth
from hospital_fl.data.cleaner import clean
from hospital_fl.data.splitter import split
from hospital_fl.settings import features


@pytest.fixture
def real_split(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    df["cp"], df["restecg"], df["sex"], df["exang"] = 4, 0, 1, 0  # valid categories like a hospital file
    return split(df, cfg)


def test_cvae_fits_and_samples_the_right_shape(real_split, cfg):
    params = {**cfg["augment"]["cvae"], "epochs": 5}
    model, history = cvae.fit(real_split.x_train, real_split.y_train, params, seed=0)
    assert len(history) == 5 and cvae.sample(model, np.array([0.0, 1.0, 1.0]), seed=0).shape == (3, real_split.x_train.shape[1])


def test_generated_rows_are_valid_encodings(real_split, cfg):
    small = {**cfg, "augment": {**cfg["augment"], "ratio": 2.0, "cvae": {**cfg["augment"]["cvae"], "epochs": 5}}}
    x, y, info = synth.generate(real_split, small)
    names = features(cfg)
    assert len(y) == info["synthetic_rows"] == 2 * len(real_split.y_train) and set(y) <= {0.0, 1.0}
    cp = x[:, [names.index(f"cp_{v}") for v in (1, 2, 3, 4)]]
    assert (cp.sum(axis=1) == 1).all() and set(np.unique(cp)) <= {0.0, 1.0}
    for flag in [c for c in names if c.endswith("_missing")]:
        assert set(np.unique(x[:, names.index(flag)])) <= {0.0, 1.0}
    assert abs(y.mean() - real_split.prior) < 0.1  # same class balance as the real rows
    for col in cfg["data"]["missing_indicators"]:  # flagged -> holds the hospital's fill value
        flagged = x[:, names.index(f"{col}_missing")] == 1
        assert np.allclose(x[flagged, names.index(col)], real_split.fill[col])
    assert snap.kind(np.array([0.0, 1.0])) == "binary" and snap.kind(np.array([1.0, 2.0])) == "integer"
    for col in ("age", "trestbps", "oldpeak"):  # numeric columns only take values the hospital recorded
        assert set(np.unique(x[:, names.index(col)])) <= set(np.unique(real_split.x_train[:, names.index(col)]))


def test_extend_is_off_by_default_and_keeps_real_statistics(real_split, cfg):
    assert store.extend(real_split, "x", cfg) is real_split
    x_s = np.ones((4, real_split.x_train.shape[1]), dtype=np.float32) * 99
    bigger = real_split.with_synthetic(x_s, np.ones(4, dtype=np.float32))
    assert bigger.moments() == real_split.moments() and bigger.prior == real_split.prior
    x_fit, x_val, _ = bigger.standardised(bigger.scaler_mean, bigger.scaler_scale)
    assert len(x_fit) == len(bigger.y_fit) == len(real_split.y_train) + 4 and len(x_val) == len(real_split.y_val)
    assert bigger.summary()["synthetic_rows"] == 4 and bigger.summary()["train_rows"] == len(real_split.y_train)


def test_store_round_trip_and_split_guard(real_split, cfg, tmp_path):
    local = {**cfg, "augment": {**cfg["augment"], "dir": str(tmp_path), "enabled": True}}
    x, y = real_split.x_train[:3].copy(), real_split.y_train[:3].copy()
    store.save("demo", x, y, {"seed": cfg["seed"], "train_rows": len(real_split.y_train)}, local)
    assert json.loads((tmp_path / "demo.json").read_text())["train_rows"] == len(real_split.y_train)
    assert np.allclose(store.extend(real_split, "demo", local).x_synth, x)
    (tmp_path / "demo.json").write_text(json.dumps({"seed": 1, "train_rows": 5}))
    with pytest.raises(AssertionError):
        store.extend(real_split, "demo", local)


def test_fidelity_checks_and_readable_rows(real_split, cfg):
    x = real_split.x_train
    assert fidelity.copies(x, x[:2]) == 2 and fidelity.copies(x, x[:2] + 1) == 0
    assert fidelity.correlation_gap(x, x) == pytest.approx(0.0)
    assert 0.0 <= fidelity.detectability(x, x + np.random.default_rng(0).normal(size=x.shape), 0) <= 1.0
    assert show.readable(x[0], cfg)["cp"] == "asymptomatic" and show.readable(x[0], cfg)["sex"] == "male"
