"""Project rule: no Python file may exceed 70 lines."""
from pathlib import Path

from hospital_fl.settings import ROOT

LIMIT = 70
SCAN = ["hospital_fl", "tests", "scripts"]


def test_no_file_exceeds_line_limit():
    offenders = {
        str(p.relative_to(ROOT)): n
        for folder in SCAN
        for p in (ROOT / folder).rglob("*.py")
        if (n := len(p.read_text(encoding="utf-8").splitlines())) > LIMIT
    }
    assert offenders == {}
