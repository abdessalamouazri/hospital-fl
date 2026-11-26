"""QR round trip, logit attributions, and the monitor's run summaries (no Streamlit needed)."""
import math

import numpy as np
import pytest

from hospital_fl.model import explain
from hospital_fl.model.mlp import build_model
from hospital_fl.ui import events, frames, qr

PATIENT = {"age": 63.0, "sex": 1.0, "cp": 4.0, "trestbps": 140.0, "restecg": 0.0}   # exercise test not done


def test_qr_round_trip_through_a_png_image(cfg):
    data = qr.payload(PATIENT, "va")
    url = qr.link(data, cfg["ui"]["client_url"])
    text = qr.decode(qr.png(url))
    assert text == url
    hospital, patient = qr.split(qr.parse(text))
    assert hospital == "va" and patient == PATIENT


def test_parser_accepts_link_token_and_json():
    data = qr.payload(PATIENT, "tehran")
    assert qr.parse(qr.to_token(data)) == data
    assert qr.parse('{"v": 1, "hospital": "tehran", "age": 63.0}')["hospital"] == "tehran"
    with pytest.raises(AssertionError):
        qr.parse('{"hello": "world"}')


def test_contributions_add_up_to_the_logit_for_logistic_regression(cfg):
    cfg = {**cfg, "model": {**cfg["model"], "hidden_units": []}}
    model = build_model(5, cfg)
    z = np.array([1.0, -2.0, 0.5, 0.0, 3.0], dtype=np.float32)
    explained = explain.contributions(model, z, list("abcde"))
    assert math.isclose(sum(r["contribution"] for r in explained["rows"]) + explained["bias"], explained["logit"], abs_tol=1e-5)
    assert explained["rows"][0]["input"] in "abcde" and explained["rows"] == sorted(explained["rows"], key=lambda r: -abs(r["contribution"]))
    assert {t["direction"] for t in explain.top(explained, 5)} <= {"towards disease", "towards healthy"}


def _server_events():
    cfg = {"train": {"rounds": 20, "patience": 3}}
    return [
        {"time": "2026-11-15T10:00:00+00:00", "run_id": 1, "event": "run_started", "config": cfg, "expected_clients": 5,
         "features": list(range(17)), "model": {"parameters": 18}},
        {"time": "2026-11-15T10:00:10+00:00", "run_id": 1, "event": "round_trained", "round": 1, "clients": 5, "train_loss": 0.6},
        {"time": "2026-11-15T10:00:20+00:00", "run_id": 1, "event": "round_evaluated", "round": 1, "clients": 5, "best_round": 1,
         "loss": 0.55, "accuracy": 0.8, "val_loss": 0.5, "val_accuracy": 0.79},
        {"time": "2026-11-15T10:00:30+00:00", "run_id": 1, "event": "run_finished", "final_metrics": {"accuracy": 0.8, "loss": 0.55},
         "best_round": 1, "rounds_run": 4},
        {"time": "2026-11-15T11:00:00+00:00", "run_id": 2, "event": "run_started", "config": cfg, "expected_clients": 5,
         "features": list(range(17)), "model": {"parameters": 18}},
    ]


def test_run_summaries_newest_first_with_status():
    runs = events.runs(_server_events())
    assert [r["run_id"] for r in runs] == [2, 1]
    done, live = runs[1], runs[0]
    assert done["finished"] and done["rounds"] == 4 and done["best_round"] == 1 and done["accuracy"] == 0.8
    assert events.status(done).startswith("stopped early") and events.status(live).startswith("running")
    table = frames.rounds(events.for_run(_server_events(), 1))
    assert list(table["round"]) == [1] and float(table["train_loss"][0]) == 0.6 and float(table["val_loss"][0]) == 0.5
