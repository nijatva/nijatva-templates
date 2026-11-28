#!/usr/bin/env python3
"""Resolve the latest release tag of every pinned action to a commit SHA.

Maintainer tool. Needs network and `gh` (or GITHUB_TOKEN). Writes pins/actions.lock.yml.

    python3 tools/update-action-pins.py            # resolve, write
    python3 tools/update-action-pins.py --dry-run
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "pins" / "actions.lock.yml"
LINE = re.compile(r"^\s*([\w.-]+/[\w.-]+):\s*\{ tag: \"([^\"]+)\", sha: \"([0-9a-f]{40})\" \}$")


def gh(path: str) -> str:
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"update-action-pins: gh api {path} failed: {out.stderr.strip()[:200]}")
    return out.stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    lines = LOCK.read_text().splitlines()
    changed = 0
    for i, line in enumerate(lines):
        m = LINE.match(line)
        if not m:
            continue
        name = m.group(1)
        tag = json.loads(gh(f"repos/{name}/releases/latest")).get("tag_name") or m.group(2)
        sha = json.loads(gh(f"repos/{name}/commits/{tag}")).get("sha", "")
        if not re.fullmatch(r"[0-9a-f]{40}", sha or ""):
            print(f"update-action-pins: could not resolve {name}@{tag}", file=sys.stderr)
            return 2
        if (tag, sha) != (m.group(2), m.group(3)):
            lines[i] = f'  {name}: {{ tag: "{tag}", sha: "{sha}" }}'
            changed += 1
            print(f"{name}: {m.group(2)} -> {tag}")

    if not changed:
        print("update-action-pins: already current")
        return 0
    if args.dry_run:
        print(f"update-action-pins: {changed} change(s), not written (--dry-run)")
        return 0
    LOCK.write_text("\n".join(lines) + "\n")
    print(f"update-action-pins: {changed} change(s) written to pins/actions.lock.yml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
