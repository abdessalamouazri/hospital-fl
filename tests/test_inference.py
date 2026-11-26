"""The inference bundle round-trips and the predictor explains its number."""
import copy
import math

from hospital_fl.model import bundle
from hospital_fl.model.inference import Predictor
from hospital_fl.model.mlp import build_model, parameter_count
from hospital_fl.settings import features

PATIENT = dict(age=63, sex=1, cp=4, trestbps=140, restecg=0, thalach=150, exang=0, oldpeak=1.0)


def _pooled(cfg):
    width = len(features(cfg))
    mean = {f: 0.0 for f in features(cfg)} | {"age": 50.0, "thalach": 140.0, "trestbps": 130.0}
    scale = {f: 1.0 for f in features(cfg)} | {"age": 9.0, "thalach": 25.0, "trestbps": 18.0}
    stats = lambda m: {"scaler_mean": [m.get(f, 0.0) for f in features(cfg)], "scaler_scale": [scale[f] for f in features(cfg)]}  # noqa: E731
    return {**stats(mean), "global_prior": 0.54, "train_rows": 679, "hospitals": {
        "cleveland": {"train_rows": 242, "prior": 0.46, **stats({**mean, "age": 54.0})},
        "va": {"train_rows": 112, "prior": 0.79, **stats({**mean, "age": 59.0})}}, "width": width}


def _predictor(tmp_path, cfg):
    model = build_model(len(features(cfg)), cfg)
    bundle.save(tmp_path, model, _pooled(cfg), cfg)
    return Predictor.load(tmp_path, cfg)


def test_bundle_round_trip_and_card_contents(tmp_path, cfg):
    predictor = _predictor(tmp_path, cfg)
    assert predictor.card["features"] == features(cfg)
    assert predictor.card["model"]["parameters"] == parameter_count(len(features(cfg)), cfg["model"]["hidden_units"])
    assert predictor.card["encoding"]["impute"] == cfg["impute"]["strategy"]
    assert set(predictor.card["hospitals"]) == {"cleveland", "va"}
    assert (tmp_path / bundle.WEIGHTS).exists() and (tmp_path / bundle.CARD).exists()


def test_prediction_is_transparent_and_consistent(tmp_path, cfg):
    cfg = copy.deepcopy(cfg)
    cfg["fixes"].update(scaler="global", prior_correction=True)
    result = _predictor(tmp_path, cfg).predict(PATIENT, "va")
    assert set(result["z"]) == set(features(cfg))
    assert math.isclose(result["z"]["thalach"], (150 - 140) / 25, abs_tol=1e-3)
    assert result["z"]["cp_4"] == 1.0 and result["z"]["cp_1"] == 0.0 and result["z"]["thalach_missing"] == 0.0
    assert math.isclose(result["logit"], result["logit_raw"] + result["prior_shift"])
    assert 0 < result["probability"] < 1
    assert result["label"] == ("disease" if result["logit"] > 0 else "no disease")


def test_prior_correction_raises_logit_where_disease_is_common(tmp_path, cfg):
    cfg = copy.deepcopy(cfg)
    cfg["fixes"].update(scaler="global", prior_correction=True)
    predictor = _predictor(tmp_path, cfg)
    va, cle = predictor.predict(PATIENT, "va"), predictor.predict(PATIENT, "cleveland")
    assert va["logit_raw"] == cle["logit_raw"]          # same z everywhere with the pooled scaler
    assert va["prior_shift"] > 0 > cle["prior_shift"]
    assert va["probability"] > cle["probability"]


def test_local_scaler_gives_different_z_per_hospital(tmp_path, cfg):
    cfg = copy.deepcopy(cfg)
    cfg["fixes"].update(scaler="local", prior_correction=False)
    predictor = _predictor(tmp_path, cfg)
    va, cle = predictor.predict(PATIENT, "va"), predictor.predict(PATIENT, "cleveland")
    assert va["z"]["age"] != cle["z"]["age"]
    assert va["prior_shift"] == cle["prior_shift"] == 0.0
