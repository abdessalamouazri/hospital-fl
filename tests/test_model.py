import numpy as np
import torch
from flwr.app import ArrayRecord

from hospital_fl.model import trainer
from hospital_fl.model.mlp import build_model, describe, parameter_count


def test_forward_returns_one_logit_per_row(cfg):
    model = build_model(8, cfg)
    assert model(torch.zeros(5, 8)).shape == (5,)


def test_describe_counts_parameters(cfg):
    info = describe(build_model(8, cfg))
    assert info["parameters"] == parameter_count(8, cfg["model"]["hidden_units"])
    assert parameter_count(8, [16]) == 8 * 16 + 16 + 16 + 1 == 161
    assert parameter_count(8, []) == 9                      # logistic regression
    assert describe(build_model(8, {**cfg, "model": {"hidden_units": [16, 16], "dropout": 0.0}}))["parameters"] == 433


def test_state_dict_round_trips_through_flower(cfg):
    model = build_model(8, cfg)
    restored = build_model(8, cfg)
    restored.load_state_dict(ArrayRecord(model.state_dict()).to_torch_state_dict())
    for a, b in zip(model.parameters(), restored.parameters()):
        assert torch.equal(a, b)


def test_training_lowers_loss_on_separable_data(cfg):
    cfg = {**cfg, "train": {**cfg["train"], "local_epochs": 5, "proximal_mu": 0.0}}
    rng = np.random.default_rng(1)
    x = rng.normal(size=(200, 8)).astype(np.float32)
    y = (x[:, 0] > 0).astype(np.float32)
    model = build_model(8, cfg)
    before = trainer.evaluate(model, x, y)["loss"]
    trainer.train(model, x, y, cfg)
    after = trainer.evaluate(model, x, y)
    assert after["loss"] < before
    assert after["accuracy"] > 0.8
