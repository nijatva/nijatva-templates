# nijatva-templates

A [Copier](https://copier.readthedocs.io) generator for Nijatva Android apps: a new app that is
**correct on its first commit** — signed release CI, policy gates, the suite's look, and no banned
dependency. It does not make an app *good*; it makes it start right.

Nijatva is a local-first Android ecosystem: no Google Play Services, no accounts, no ads, no
analytics, no cloud sync.

## Use it

```bash
pipx install copier
copier copy --vcs-ref v1.0.0 https://github.com/nijatva/nijatva-templates.git ./nijatva-clock
```

Generation needs `python3`, `git` and network (it clones `nijatva-design` at the ref you choose and
resolves the suite/qa refs). Set `GITHUB_ACTOR` and `GITHUB_TOKEN` (`read:packages`) before the first
`./gradlew` run, so `com.nijatva:signature` resolves from GitHub Packages.

## What the generated app gets

| Guarantee | Enforced by |
|---|---|
| signed `assembleRelease`, cert matches the pinned fingerprint | `.github/workflows/build.yml` + `tools/verify-signing.sh` |
| `no-gms-check` runs and passes | the plugin, wired to `preBuild` as well as `check` |
| njqa on the built APK | the `qa` job, `strict-index: false` |
| `targetSdk >= 34` | asserted at configuration time in `app/build.gradle.kts` |
| the privacy banner renders | both variants ship it |
| all five dependencies pinned | `docs/NIJATVA-SOURCES.lock.yml` |
| no banned SDK, no binary, no keystore | `tools/check-policy.sh` + `checkNoGms` |
| the suite's colours, strings and icon | `tools/check-design-sync.py` |

## What it does not do

No APK is built here (this repo has no JDK or Android SDK). It does not install or update anything on
a phone, it does not register the app in `nijatva-suite`, and it does not sync updates into generated
apps — that is `copier update`, run by a person. See `docs/OWNERSHIP.md` in a generated app.

## Repo layout

```
copier.yml          every question, default and validator
template/           everything that renders into the new app
  compose/          the 3 files that differ for Compose
  java-view/        the 4 files that differ for Java View
pins/               action tags -> commit SHAs, and the wrapper jar's digest
policy/             permission allow-lists and the banned-group list, generated from njqa
tools/              the template repo's own checks
tests/              render cases
```

Design notes: `docs/DESIGN.md` (the answer this repo implements, including the ten places the
repositories contradicted the original brief).

## Before the first commit of a generated app

`no-gms-check` must be published, or the generated app cannot resolve its plugin:

```bash
gh release create v0.1.0 --repo nijatva/no-gms-check
```

## Licence

Nijatva is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License as published by the Free Software Foundation, either version 3 of
the License, or (at your option) any later version.

It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
[LICENSE](LICENSE) file for the full text.
