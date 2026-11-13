import pytest

from hospital_fl.data.loader import load_hospital
from hospital_fl.fl.hospital import build_hospital, hospital_name
from hospital_fl.settings import ROOT


def test_hospital_name_from_deployment_or_simulation(cfg):
    assert hospital_name({"hospital": "va"}, cfg) == "va"
    assert hospital_name({"partition-id": 2, "num-partitions": 4}, cfg) == "switzerland"


@pytest.mark.parametrize("name", ["cleveland", "hungarian", "switzerland", "va"])
def test_each_real_hospital_builds(name, cfg):
    if not (ROOT / cfg["data"]["raw_dir"] / f"{name}.data").exists():
        pytest.skip("raw data not downloaded")
    hospital = build_hospital(name)
    assert hospital.n_features == 8
    assert len(hospital.audit) == 3
    assert hospital.split.x_test.shape[0] > 0
    assert len(load_hospital(name, cfg)) >= hospital.audit[1]["rows_after"]
