"""Read one hospital's raw UCI file into a DataFrame. No cleaning here."""
import pandas as pd

from hospital_fl.settings import ROOT


def load_hospital(name: str, cfg: dict) -> pd.DataFrame:
    """Return the raw rows of one hospital with the configured column names."""
    data = cfg["data"]
    path = ROOT / data["raw_dir"] / f"{name}.data"
    return pd.read_csv(
        path,
        header=None,
        names=data["columns"],
        na_values=[data["missing_marker"]],
    )
