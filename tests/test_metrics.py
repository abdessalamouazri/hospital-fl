"""Evaluation metrics are computed the way the report claims."""
import math

import numpy as np

from hospital_fl.report import metrics
from hospital_fl.report.tables import fmt, table

Y = np.array([1, 1, 1, 0, 0, 0, 1, 0], dtype=np.float32)
P = np.array([0.9, 0.8, 0.4, 0.2, 0.6, 0.1, 0.7, 0.3])


def test_confusion_and_rates_at_default_threshold():
    s = metrics.summary(Y, P)
    assert (s["tp"], s["fn"], s["fp"], s["tn"]) == (3, 1, 1, 3)
    assert math.isclose(s["accuracy"], 6 / 8) and math.isclose(s["sensitivity"], 3 / 4)
    assert math.isclose(s["specificity"], 3 / 4) and math.isclose(s["precision"], 3 / 4)
    assert s["majority_baseline"] == 0.5 and s["n"] == 8


def test_auc_brier_and_log_loss_are_proper():
    s = metrics.summary(Y, P)
    assert 0.5 < s["auc"] <= 1.0
    assert math.isclose(s["brier"], float(np.mean((P - Y) ** 2)))
    perfect = metrics.summary(Y, Y.astype(float))
    assert perfect["brier"] == 0.0 and perfect["log_loss"] < 1e-5 and perfect["auc"] == 1.0


def test_calibration_error_is_zero_for_calibrated_bins():
    y = np.array([1, 0, 1, 0], dtype=np.float32)
    assert metrics.expected_calibration_error(y, np.array([0.5, 0.5, 0.5, 0.5])) == 0.0
    assert metrics.expected_calibration_error(y, np.array([0.95, 0.95, 0.95, 0.95])) > 0.4


def test_threshold_table_moves_sensitivity_the_right_way():
    rows = metrics.threshold_table(Y, P, thresholds=(0.3, 0.5, 0.7))
    sens = [r["sensitivity"] for r in rows]
    assert sens == sorted(sens, reverse=True)
    assert [r["threshold"] for r in rows] == [0.3, 0.5, 0.7]


def test_single_class_auc_is_nan_not_an_error():
    s = metrics.summary(np.ones(4, dtype=np.float32), np.array([0.6, 0.7, 0.8, 0.9]))
    assert math.isnan(s["auc"]) and math.isnan(s["specificity"]) and fmt(s["auc"]) == "–"


def test_markdown_table_formats_floats_and_ints():
    text = table([{"a": 1, "b": 0.12345}], ["a", "b"])
    assert text.splitlines()[2] == "| 1 | 0.123 |"
