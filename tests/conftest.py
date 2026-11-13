import numpy as np
import pandas as pd
import pytest

from hospital_fl import settings


@pytest.fixture
def cfg() -> dict:
    return settings.load()


@pytest.fixture
def raw_frame(cfg) -> pd.DataFrame:
    """Synthetic frame shaped like a hospital file: 40 rows, some gaps."""
    rng = np.random.default_rng(0)
    df = pd.DataFrame(rng.normal(size=(40, 14)), columns=cfg["data"]["columns"])
    df["num"] = rng.integers(0, 5, size=40)
    df.loc[0, "age"] = np.nan        # should be dropped as a row
    df.loc[1, "ca"] = np.nan         # column is dropped, row survives
    return df
