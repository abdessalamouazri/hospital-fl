import numpy as np

from hospital_fl.data import encode
from hospital_fl.data.cleaner import clean
from hospital_fl.data.splitter import split
from hospital_fl.settings import features, raw_features


def test_three_way_split_and_local_scaling(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    data = split(df, cfg)
    assert len(data.y_train) + len(data.y_val) + len(data.y_test) == len(df)
    assert data.x_train.shape[1] == len(features(cfg)) == 17
    x_tr, x_va, x_te = data.standardised(data.scaler_mean, data.scaler_scale)
    assert np.allclose(x_tr.mean(axis=0), 0, atol=1e-5)
    assert x_tr.dtype == np.float32 and x_va.shape[0] == len(data.y_val) and x_te.shape == data.x_test.shape


def test_imputation_is_fitted_on_training_rows_only(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    data = split(df, cfg)
    assert set(data.fill) == set(raw_features(cfg))
    assert not np.isnan(data.x_train).any() and not np.isnan(data.x_test).any()
    train_rows = df.drop(index=0)  # row 0 has the gap; medians must come from observed train values
    assert min(train_rows["age"]) <= data.fill["age"] <= max(train_rows["age"])


def test_one_hot_columns_follow_feature_order(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    df["cp"] = 4
    x = encode.matrix(encode.impute(df, encode.medians(df, cfg)), cfg)
    names = features(cfg)
    assert x[:, names.index("cp_4")].all() and not x[:, names.index("cp_1")].any()
    assert names[-4:] == [f"{c}_missing" for c in cfg["data"]["missing_indicators"]]


def test_summary_exposes_scaler_prior_and_fill(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    summary = split(df, cfg).summary()
    assert set(summary) == {"train_rows", "synthetic_rows", "val_rows", "test_rows", "prior", "imputation_fill", "scaler_mean", "scaler_scale"}
    assert len(summary["scaler_mean"]) == len(features(cfg))
    assert 0 < summary["prior"] < 1


def test_moments_are_sums_not_rows(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    data = split(df, cfg)
    m = data.moments()
    assert m["n"] == len(data.y_train) and m["positives"] == int(data.y_train.sum())
    assert np.allclose(np.array(m["sum"]) / m["n"], data.scaler_mean, atol=1e-4)
