# Changelog

## v1.0.0 — 2026-11-28

First release.

- Copier generator with two variants: `compose` and `java-view`.
- Generated app is correct on its first commit: policy job (binaries, tag, permissions, design sync,
  action pins), build job (check + `assembleRelease` + `apksigner` + badging), `qa` job (njqa),
  `release` job on a `v*` tag.
- `tools/check-design-sync.py` compares 11 design files by byte and by key, including plurals.
- `tools/check-permissions.py` turns njqa's allow-list warning into a build failure.
- `tools/check-policy.sh` implements SECURITY-POLICY 2.2 with the Gradle-wrapper exception and a
  pinned `distributionSha256Sum`.
- `isMinifyEnabled = true` by default, with `proguard-rules.pro` and a check that fails if it regresses.
- `verify-indexed.yml`: njqa with `strict-index: true` against the *published* APK, weekly.
