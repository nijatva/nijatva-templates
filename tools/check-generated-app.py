#!/usr/bin/env python3
"""Catch the three things that broke every generated app today, at generation time.

    python3 check-generated-app.py .            # check the app in this directory
    python3 check-generated-app.py . --json

Exit 0 clean, 1 a problem, 2 a file it needs is missing.

The three checks are not hypothetical: each one cost a day.
  1. app/build.gradle.kts had the plugins block unclosed, so `android {` parsed inside it.
  2. defaultConfig { was missing, so its closing brace closed the plugins block instead.
     Both keep the brace COUNT balanced, which is why nothing caught them.
  3. `package in.nijatva.x` - `in` is a Kotlin hard keyword, so every Kotlin file failed on line 1.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

KOTLIN_KEYWORDS = {
    "as", "break", "class", "continue", "do", "else", "false", "for", "fun", "if", "in",
    "interface", "is", "null", "object", "package", "return", "super", "this", "throw",
    "true", "try", "typealias", "typeof", "val", "var", "when", "while",
}


def strip_jinja(text: str) -> str:
    text = re.sub(r"\{%.*?%\}", "", text, flags=re.S)
    return re.sub(r"\{\{.*?\}\}", "X", text)


def check_build_file(root: Path) -> list[str]:
    problems: list[str] = []
    build = root / "app" / "build.gradle.kts"
    if not build.is_file():
        return ["app/build.gradle.kts is missing"]

    text = build.read_text(encoding="utf-8", errors="replace")
    code = strip_jinja(text)

    if code.count("{") != code.count("}"):
        problems.append(
            f"app/build.gradle.kts: {code.count('{')} '{{' vs {code.count('}')} '}}'"
        )

    # The plugins block must close before `android {`, whatever the brace count says.
    plugins = re.search(r"\nplugins\s*\{", code)
    android = re.search(r"\nandroid\s*\{", code)
    if plugins and android:
        between = code[plugins.end():android.start()]
        if between.count("{") != between.count("}"):
            problems.append(
                "app/build.gradle.kts: the plugins block does not close before `android {`"
            )

    if android and "defaultConfig" not in code:
        problems.append(
            "app/build.gradle.kts: `defaultConfig {` is missing, so minSdk floats"
        )

    # minSdk must be inside defaultConfig, not directly under android.
    if android:
        after = code[android.end():]
        m = re.search(r"(?m)^\s*minSdk\s*=", after)
        d = re.search(r"defaultConfig\s*\{", after)
        if m and (not d or m.start() < d.start()):
            problems.append("app/build.gradle.kts: minSdk is outside defaultConfig")

    return problems


def check_kotlin_packages(root: Path) -> list[str]:
    problems: list[str] = []
    for f in root.rglob("*.kt"):
        try:
            first = f.read_text(encoding="utf-8", errors="replace").splitlines()[:1]
        except Exception:
            continue
        if not first:
            continue
        line = first[0].strip()
        if not line.startswith("package "):
            continue
        name = line[len("package "):].strip()
        # a backticked segment is fine; an unescaped keyword is not
        for segment in name.split("."):
            bare = segment.strip("`")
            if segment.startswith("`"):
                continue
            if bare in KOTLIN_KEYWORDS:
                problems.append(
                    f"{f.relative_to(root)}: package segment {bare!r} is a Kotlin keyword; "
                    f"escape it as `{bare}`"
                )
                break
    return problems


def check_manifest(root: Path) -> list[str]:
    manifest = root / "app" / "src" / "main" / "AndroidManifest.xml"
    if not manifest.is_file():
        return ["app/src/main/AndroidManifest.xml is missing"]
    text = manifest.read_text(encoding="utf-8", errors="replace")
    problems = []
    if "package=" in text:
        problems.append("AndroidManifest.xml: a package= attribute is set; use namespace in Gradle")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not (root / "app").is_dir():
        print(f"check-generated-app: no app/ under {root}", file=sys.stderr)
        return 2

    problems = check_build_file(root) + check_kotlin_packages(root) + check_manifest(root)

    if args.json:
        print(json.dumps({"root": str(root), "problems": problems}, indent=2))
    else:
        for p in problems:
            print(f"::error::{p}")
        print(f"check-generated-app: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
