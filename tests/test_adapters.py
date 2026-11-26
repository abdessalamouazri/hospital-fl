"""The Tehran mapping: every UCI column accounted for, codes as documented in config.yaml."""
import numpy as np
import pandas as pd
import pytest

from hospital_fl.data.adapters import adapt, audit
from hospital_fl.data.cleaner import clean


@pytest.fixture
def tehran_rows() -> pd.DataFrame:
    """Three source rows shaped like the Z-Alizadeh Sani sheet (only the columns the rules use)."""
    return pd.DataFrame({
        "Age": [53, 67, 44], "Sex": ["Male", "Fmale", "Male"], "BP": [110, 140, 120], "FBS": [90, 130, 120],
        "Typical Chest Pain": [1, 0, 0], "Atypical": ["N", "Y", "N"], "Nonanginal": ["N", "N", "N"],
        "Exertional CP": ["N", "N", "N"], "LVH": ["N", "Y", "N"],
        "St Elevation": [0, 0, 0], "St Depression": [1, 1, 0], "Tinversion": [0, 0, 0],
        "Cath": ["Cad", "Cad", "Normal"],
    })


def test_mapping_follows_the_configured_rules(tehran_rows, cfg):
    out = adapt(tehran_rows, cfg["sources"]["tehran"], cfg)
    assert list(out.columns) == cfg["data"]["columns"]
    assert out["age"].tolist() == [53, 67, 44] and out["trestbps"].tolist() == [110, 140, 120]
    assert out["sex"].tolist() == [1, 0, 1] and out["num"].tolist() == [1, 1, 0]
    assert out["cp"].tolist() == [1, 2, 4]                 # typical, atypical, none of the flags -> asymptomatic
    assert out["restecg"].tolist() == [1, 2, 0]            # ST depression -> 1; LVH wins over ST depression -> 2
    assert out["fbs"].tolist() == [0, 1, 0]                # strictly above 120
    for col in cfg["sources"]["tehran"]["unavailable"]:
        assert out[col].isna().all()


def test_unmapped_column_is_an_error(tehran_rows, cfg):
    source = {k: v for k, v in cfg["sources"]["tehran"].items() if k != "copy"}   # age, trestbps missing
    with pytest.raises(KeyError):
        adapt(tehran_rows, source, cfg)


def test_adapted_rows_survive_cleaning_with_flags(tehran_rows, cfg):
    out = adapt(tehran_rows, cfg["sources"]["tehran"], cfg)
    df, _ = clean(out, cfg)
    assert len(df) == 3
    assert df["thalach_missing"].tolist() == [1.0, 1.0, 1.0] and df["exang_missing"].tolist() == [1.0, 1.0, 1.0]
    assert df["trestbps_missing"].tolist() == [0.0, 0.0, 0.0]
    assert np.isnan(df["thalach"]).all()                   # filled later from impute.fallback


def test_audit_counts(tehran_rows, cfg):
    out = adapt(tehran_rows, cfg["sources"]["tehran"], cfg)
    report = audit(out, cfg["sources"]["tehran"], cfg)
    assert report["rows"] == 3 and report["positives"] == 2
    assert report["cp"] == {"1": 1, "2": 1, "4": 1} and "exang" in report["unavailable"]
