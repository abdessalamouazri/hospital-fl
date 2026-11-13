import numpy as np

from hospital_fl.data.cleaner import clean
from hospital_fl.data.splitter import split
from hospital_fl.settings import features


def test_split_sizes_and_scaling(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    data = split(df, cfg)
    assert len(data.y_train) + len(data.y_test) == len(df)
    assert data.x_train.shape[1] == len(features(cfg))
    assert np.allclose(data.x_train.mean(axis=0), 0, atol=1e-5)
    assert data.x_train.dtype == np.float32


def test_summary_exposes_scaler_parameters(raw_frame, cfg):
    df, _ = clean(raw_frame, cfg)
    summary = split(df, cfg).summary()
    assert set(summary) == {"train_rows", "test_rows", "scaler_mean", "scaler_scale"}
    assert len(summary["scaler_mean"]) == len(features(cfg))
