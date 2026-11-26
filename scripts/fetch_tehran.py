"""Download the Tehran cohort (Z-Alizadeh Sani, UCI id 412) and write it as a
fifth hospital file, data/raw/tehran.data, in the same 14-column format as the
four UCI files. The column mapping is config.yaml -> sources.tehran; the audit
of what the mapping produced is printed and saved to reports/tehran_mapping.json.

    python scripts/fetch_tehran.py
"""
import io
import json
import urllib.request
import zipfile

import pandas as pd

from hospital_fl import settings
from hospital_fl.data.adapters import adapt, audit
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.settings import ROOT

NAME = "tehran"


def download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def read_source(source: dict) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(download(source["url"]))) as archive:
        with archive.open(source["file"]) as sheet:
            return pd.read_excel(sheet, engine="openpyxl")


def main() -> None:
    cfg = settings.load()
    source = cfg["sources"][NAME]
    frame = adapt(read_source(source), source, cfg)
    out_dir = ROOT / cfg["data"]["raw_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(out_dir / f"{NAME}.data", header=False, index=False, na_rep=cfg["data"]["missing_marker"])
    report = audit(frame, source, cfg)
    (REPORTS_DIR / f"{NAME}_mapping.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"wrote {out_dir / f'{NAME}.data'}")


if __name__ == "__main__":
    main()
