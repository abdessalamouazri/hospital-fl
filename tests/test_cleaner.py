import copy

import numpy as np

from hospital_fl.data.cleaner import PIPELINE, clean


def test_pipeline_has_four_documented_steps():
    assert [s.__name__ for s in PIPELINE] == [
        "drop_columns", "zero_to_missing", "binarise_target", "handle_gaps"]


def test_median_strategy_keeps_gap_rows_and_flags_them(raw_frame, cfg):
    df, audit = clean(raw_frame, cfg)
    for col in cfg["data"]["drop_columns"]:
        assert col not in df.columns
    assert len(df) == 40                                  # nothing dropped
    assert audit[3]["strategy"] == "median" and audit[3]["gaps"] == {"age": 1}
    for col in cfg["data"]["missing_indicators"]:
        assert set(df[f"{col}_missing"].unique()) <= {0.0, 1.0}
    assert np.isnan(df.loc[0, "age"])                     # filled later, on train stats


def test_drop_strategy_reproduces_old_behaviour(raw_frame, cfg):
    cfg = copy.deepcopy(cfg)
    cfg["impute"]["strategy"] = "drop"
    df, audit = clean(raw_frame, cfg)
    assert len(df) == 39                                  # only row 0 removed
    assert audit[3] == {"step": "handle_gaps", "strategy": "drop", "rows_before": 40, "rows_after": 39}


def test_zero_blood_pressure_becomes_a_gap(raw_frame, cfg):
    raw_frame.loc[2, "trestbps"] = 0
    df, audit = clean(raw_frame, cfg)
    assert audit[1]["zeros_marked_missing"]["trestbps"] == 1
    assert np.isnan(df.loc[2, "trestbps"]) and df.loc[2, "trestbps_missing"] == 1.0


def test_target_is_binary(raw_frame, cfg):
    df, audit = clean(raw_frame, cfg)
    assert set(df["num"].unique()) <= {0, 1}
    assert audit[2]["positives"] == int((raw_frame["num"] > 0).sum())
