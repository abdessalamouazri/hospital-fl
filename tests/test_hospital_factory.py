import pytest

from hospital_fl.data.loader import load_hospital
from hospital_fl.fl.hospital import build_hospital, hospital_name
from hospital_fl.settings import ROOT, features


def test_hospital_name_from_deployment_or_simulation(cfg):
    assert hospital_name({"hospital": "va"}, cfg) == "va"
    assert hospital_name({"partition-id": 2, "num-partitions": 4}, cfg) == "switzerland"


@pytest.mark.parametrize("name", ["cleveland", "hungarian", "switzerland", "va", "tehran"])
def test_each_real_hospital_builds(name, cfg):
    if not (ROOT / cfg["data"]["raw_dir"] / f"{name}.data").exists():
        pytest.skip("raw data not downloaded")
    hospital = build_hospital(name)
    assert hospital.n_features == len(features(cfg))
    assert [a["step"] for a in hospital.audit] == ["drop_columns", "zero_to_missing", "binarise_target", "handle_gaps"]
    split = hospital.split
    rows = len(split.y_train) + len(split.y_val) + len(split.y_test)
    assert rows == hospital.audit[3]["rows"] == len(load_hospital(name, cfg))  # median strategy keeps every row
    assert split.x_test.shape[0] > 0 and split.x_val.shape[0] > 0
