#!/usr/bin/env python3
"""Render one case with copier and assert the generated app is shaped correctly.

    python3 tools/verify-template.py tests/cases/clock-compose.yml [--keep DIR]

Needs network: generation clones nijatva-design and resolves the suite/qa refs.
Exit 0 ok, 1 a failed assertion, 2 setup problem.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def expected_for(case: Path) -> dict[str, list[str]]:
    """Build the expected paths from the case file.

    The old version hardcoded in/nijatva/clock, so every case except clock-compose failed
    with "expected file missing" even when the render was correct.
    """
    data: dict[str, str] = {}
    for line in case.read_text().splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")

    prefix = data.get("package_prefix", "in.nijatva")
    slug = data.get("slug", "app")
    pkg = (prefix + "." + slug).replace(".", "/")

    return {
        "compose": [
            f"app/src/main/kotlin/{pkg}/MainActivity.kt",
            f"app/src/main/kotlin/{pkg}/ui/Theme.kt",
            f"app/src/main/kotlin/{pkg}/ui/PrivacyBanner.kt",
        ],
        "java-view": [
            f"app/src/main/java/{pkg}/MainActivity.java",
            f"app/src/main/java/{pkg}/ui/Theme.java",
            f"app/src/main/java/{pkg}/ui/PrivacyBanner.java",
            "app/src/main/res/layout/activity_main.xml",
        ],
    }
SHARED = [
    # copier.yml is the template config; copier does not copy it into the output.
    "settings.gradle.kts", "gradle.properties", "build.gradle.kts",
    "app/build.gradle.kts", "app/src/main/AndroidManifest.xml",
    "app/src/main/res/values/colors.xml", "app/src/main/res/values/dimens.xml",
    "app/src/main/res/values/nj_strings.xml", "app/src/main/res/values/strings.xml",
    "app/src/main/res/values-hi/nj_strings.xml",
    "app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml",
    "app/src/main/res/drawable/ic_launcher_foreground.xml",
    "docs/NIJATVA-SOURCES.lock.yml", "docs/WORDING.md", "docs/OWNERSHIP.md",
    "tools/check-design-sync.py", "tools/check-permissions.py", "tools/check-policy.sh",
    "policy/app-class-permissions.json", "gradle/wrapper/gradle-wrapper.jar",
    ".github/workflows/build.yml",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case", type=Path)
    ap.add_argument("--keep", type=Path)
    args = ap.parse_args()

    if shutil.which("copier") is None:
        print("verify-template: copier not installed (pipx install copier)", file=sys.stderr)
        return 2

    dst = args.keep or Path(tempfile.mkdtemp(prefix="nijatva-verify-"))
    if args.keep and args.keep.exists():
        shutil.rmtree(args.keep)

    r = subprocess.run(["copier", "copy", "--defaults", "--trust",
                        "--data-file", str(args.case), str(ROOT), str(dst)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:], file=sys.stderr)
        return 1

    ui = "compose"
    for line in args.case.read_text().splitlines():
        if line.startswith("ui_framework:"):
            ui = line.split(":", 1)[1].strip()
    expected = expected_for(args.case)[ui]
    missing = [p for p in SHARED + expected if not (dst / p).is_file()]
    stray = [p for p in ("compose", "java-view") if (dst / p).exists()]
    if missing or stray:
        for p in missing:
            print(f"::error::expected file missing: {p}")
        for p in stray:
            print(f"::error::variant directory left behind: {p}")
        return 1

    for script in (["python3", "tools/check-permissions.py", "--manifest",
                    "app/src/main/AndroidManifest.xml", "--class", "utility"],
                   ["bash", "tools/check-policy.sh"]):
        r = subprocess.run(script, cwd=dst, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:], file=sys.stderr)
            print(f"::error::generated app fails its own check: {' '.join(script)}")
            return 1

    print(f"verify-template: {args.case.name} renders and passes its own gates ({ui})")
    if not args.keep:
        shutil.rmtree(dst, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
