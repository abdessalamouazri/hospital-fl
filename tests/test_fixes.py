import copy
import math
from types import SimpleNamespace

import numpy as np

from hospital_fl.data.cleaner import clean
from hospital_fl.data.splitter import Split, split
from hospital_fl.fl import moments, scaling
from hospital_fl.model import trainer
from hospital_fl.model.mlp import build_model
from hospital_fl.settings import features


def _fake_hospital(raw_frame, cfg):
    return SimpleNamespace(name="x", split=split(clean(raw_frame, cfg)[0], cfg))


def _with_fixes(cfg, **fixes):
    return {**cfg, "fixes": {**cfg["fixes"], **fixes}}


def test_pool_matches_numpy_on_concatenated_data(cfg):
    rng = np.random.default_rng(0)
    parts = [rng.normal(loc=i, scale=i + 1, size=(30 + 10 * i, 3)).astype(np.float32) for i in range(3)]
    ys = [np.r_[np.ones(10), np.zeros(len(p) - 10)].astype(np.float32) for p in parts]
    splits = [Split(x, y, x[:1], y[:1], x[:1], y[:1], {}) for x, y in zip(parts, ys)]
    pooled = moments.pool([(f"h{i}", {**s.moments(), "local_mean": s.scaler_mean, "local_scale": s.scaler_scale})
                           for i, s in enumerate(splits)])
    everything = np.concatenate(parts)
    assert np.allclose(pooled["scaler_mean"], everything.mean(axis=0), atol=1e-3)
    assert np.allclose(pooled["scaler_scale"], everything.std(axis=0), atol=1e-3)
    assert math.isclose(pooled["global_prior"], 30 / len(everything))
    assert set(pooled["hospitals"]) == {"h0", "h1", "h2"}
    assert set(dict(moments.shared_config(pooled))) == {"scaler_mean", "scaler_scale", "global_prior"}


def test_scaler_choice_follows_config(raw_frame, cfg):
    hospital = _fake_hospital(raw_frame, cfg)
    width = len(features(cfg))
    shared = {"scaler_mean": [0.0] * width, "scaler_scale": [1.0] * width, "global_prior": 0.5}
    local_tr, _, _ = scaling.arrays(hospital, shared, _with_fixes(cfg, scaler="local"))
    global_tr, _, _ = scaling.arrays(hospital, shared, _with_fixes(cfg, scaler="global"))
    assert np.allclose(local_tr.mean(axis=0), 0, atol=1e-5)
    assert np.allclose(global_tr, hospital.split.x_train)


def test_prior_shift_is_bayes_in_logits(raw_frame, cfg):
    hospital = _fake_hospital(raw_frame, cfg)
    shared = {"global_prior": 0.5}
    assert scaling.prior_shift(hospital, shared, _with_fixes(cfg, prior_correction=False)) == 0.0
    shift = scaling.prior_shift(hospital, shared, _with_fixes(cfg, prior_correction=True))
    assert math.isclose(shift, scaling.logit(hospital.split.prior) - scaling.logit(0.5))


def test_proximal_term_keeps_weights_near_global_model(cfg):
    rng = np.random.default_rng(1)
    x = rng.normal(size=(200, 8)).astype(np.float32)
    y = (x[:, 0] > 0).astype(np.float32)
    moved = {}
    for mu in (0.0, 50.0):
        local_cfg = copy.deepcopy(cfg)
        local_cfg["train"]["proximal_mu"] = mu
        model = build_model(8, local_cfg)
        start = [p.detach().clone() for p in model.parameters()]
        trainer.train(model, x, y, local_cfg)
        moved[mu] = float(trainer.proximal_term(model, start, 2.0).detach())
    assert moved[50.0] < moved[0.0]
    assert float(trainer.proximal_term(model, list(model.parameters()), 1.0)) == 0.0
