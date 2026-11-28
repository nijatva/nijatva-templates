"""Render cases. Network required: generation clones nijatva-design.

    pytest -q tests/
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CASES = sorted((ROOT / "tests" / "cases").glob("*.yml"))


@pytest.mark.skipif(not CASES, reason="no cases")
@pytest.mark.parametrize("case", CASES, ids=[c.stem for c in CASES])
def test_case_renders(case):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "verify-template.py"), str(case)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
