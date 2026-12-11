# nijatva-templates — CI fix

## Root cause
`njqa.py` was refactored: the old `BANNED_GROUPS` was split into `ALWAYS_BANNED` and
`BANNED_FOR_NONE` (Play Services became conditionally allowed). `tools/sync-policy.py`
still asked for `BANNED_GROUPS`, so the policy job failed with "BANNED_GROUPS not found"
— which is why it has been red since 1 December.

The second failure was the empty `gradle_distribution_sha256`, so a rendered project's
wrapper had no `distributionSha256Sum`.

## What changed (6 files)
| File | Change |
|---|---|
| `tools/sync-policy.py` | reads `ALWAYS_BANNED` + `BANNED_FOR_NONE`; keeps `groups` merged for older consumers, adds `alwaysBanned` and `bannedForNone` |
| `policy/banned-groups.json` | regenerated from njqa |
| `policy/app-class-permissions.json` | regenerated from njqa |
| `template/policy/*.json` | same two files, copied |
| `copier.yml` | `gradle_distribution_sha256` default pinned to the gradle-8.9 checksum |

## Push
```powershell
cd $HOME; git clone https://github.com/nijatva/nijatva-templates.git tpl
cd tpl; git pull
Copy-Item $HOME\Downloads\tplfix\* $HOME\tpl\ -Recurse -Force
git status --short
git add -A; git commit -m "policy: follow the njqa BANNED_GROUPS split, pin the wrapper checksum"; git push
```

## Expected
- "policy is generated, not typed" → pass (0 stale files)
- "render clock-compose" / "render notes-javaview" → the wrapper now has a checksum, so the
  wrapper exception is gone. These jobs still need network (they clone nijatva-design), so a
  different failure is possible — read the job log if so.

## Local verification already done
```
python3 tools/sync-policy.py --njqa ../nijatva-qa --check   → 0 stale file(s), exit 0
wrapper render                                              → distributionSha256Sum=d725d707...cecab
all four policy JSON files                                  → valid JSON
```
