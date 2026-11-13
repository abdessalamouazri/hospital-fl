"""Write reports/data_profile.md: missing ratio per column per hospital.

This is the evidence behind `drop_columns` in config.yaml.
"""
import pandas as pd

from hospital_fl import settings
from hospital_fl.data.loader import load_hospital
from hospital_fl.report.bus_factory import REPORTS_DIR


def profile(cfg: dict) -> pd.DataFrame:
    rows = {}
    for name in cfg["data"]["hospitals"]:
        df = load_hospital(name, cfg)
        missing = df.isna().mean()
        missing["chol"] = ((df["chol"].isna()) | (df["chol"] == 0)).mean()
        rows[name] = missing.round(2)
        rows[name]["rows"] = len(df)
    return pd.DataFrame(rows)


def main() -> None:
    cfg = settings.load()
    table = profile(cfg)
    REPORTS_DIR.mkdir(exist_ok=True)
    text = "# Missing-value ratio per column per hospital\n\n"
    text += "chol counts 0 as missing (cholesterol of 0 is not physiological).\n\n"
    text += table.to_markdown() + "\n"
    (REPORTS_DIR / "data_profile.md").write_text(text, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
