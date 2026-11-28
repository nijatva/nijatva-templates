# nijatva-templates — design answer

**25 November 2026.** Answer to `nijatva-templates-prompt-v2.md`, with every claim checked against the
27 public repositories in `github.com/nijatva` at the commits listed in §12. The v2 prompt says *"agar ye
file kisi repository se takraye, repository jeetegi"* — it did, in ten places. Those ten are in §0.2,
and they change the design, so read that before the file tree.

---

## 0. How to read this

### 0.1 Labels

| Label | Means |
|---|---|
| **CODE-VERIFIED** | I read it in the repository at the commit in §12. The command to re-check it is in §12. |
| **DOC-ONLY** | True of the documents as written. Nothing enforces it yet. |
| **WEB-VERIFIED** | Resolved live from the GitHub API today (action tags, commit SHAs). |
| **UNVERIFIED** | A design decision of mine. It needs the named test before anyone relies on it. |

### 0.2 Where the repositories contradict the v2 prompt

Ten corrections. Each one changes a file in the template, so none is cosmetic.

| # | The v2 prompt says | The repository says | What the template does |
|---|---|---|---|
| 1 | §1.1 baseline: `isMinifyEnabled = false` — "a known gap, not a default to bless" | `RELEASE-POLICY.md` §3.3: a release **MUST** have `isMinifyEnabled = true` with a tested R8 config. Photo Editor 1.6.0 ships `false`, so it is a live policy violation, not a gap. **CODE-VERIFIED** | Ships `true` plus a real `proguard-rules.pro`, and `tools/verify-build-config.sh` fails the build if it is ever set back to `false`. |
| 2 | The `.jar` exception covers `gradle/wrapper/gradle-wrapper.jar` | Photo Editor's `gradle-wrapper.properties` has **no** `distributionSha256Sum`. The amended rule in the zip therefore still fails the reference app. **CODE-VERIFIED** | The exception is right; the missing checksum is fix **P1**. The generated app ships the checksum, and `check-policy.sh` refuses a wrapper without one. |
| 3 | "No binaries in git except the wrapper" | Photo Editor also commits `app/libs/nijatva-signature-1.0.0.aar` (**unused** — the dependency resolves `com.nijatva:signature:1.0.0` from GitHub Packages) and **20** launcher PNGs under `app/src/main/res/mipmap-*dpi/`. `bash tools/check-policy.sh` prints 22 violations against it — the AAR, 20 PNGs and the missing wrapper checksum. **CODE-VERIFIED** | No AAR. Adaptive-icon vectors only, copied from `nijatva-design` — which is also what `nijatva-design/.github/workflows/validate.yml` demands ("adaptive icons only, no densities"). |
| 4 | "31 icon sets (5 files each)" | 31 sets × **6** files: `icon.svg` plus 5 resource files. **CODE-VERIFIED** | 5 of the 6 are copied into `res/`; `icon.svg` stays a design source. The count was right, the arithmetic was not. |
| 5 | "`common-en.xml` + `common-hi.xml` (40 keys)" | 40 `<string>` keys **plus one `<plurals>`** (`nj_items_selected`, two quantities) in each language. `scripts/check_strings.py` reports "en=40, hi=40". **CODE-VERIFIED** | `check-design-sync.py` compares strings *and* plurals by key. A plurals-only drift was a real blind spot until the test in §5.4 caught it. |
| 6 | §2.2 "(Current violation: `storePassword = "nijatva"` … at `app/build.gradle.kts:24,26`)" | Those lines now read `System.getenv("KEYSTORE_PASSWORD")` / `KEY_PASSWORD`. The violation is fixed; the note is stale. **CODE-VERIFIED** | Delete the parenthetical in **P1**. A stale accusation trains reviewers to ignore the policy. |
| 7 | Five dependencies | There is a **sixth**, generated: `nijatva-core/tools/apps.json` ← `nijatva-suite/docs/APP-REGISTRY.json` → generated `SignatureDevInfo.java`, which is what the Developer card prints. A new app is absent from its own Developer card until a `nijatva-core` release. **CODE-VERIFIED** | Out of the template's hands. Declared in the lock file as `nijatva-core: {version}` and in §9 as a PARTIAL capability. |
| 8 | Photo Editor is "the only signed, indexed, green app" | Signed and indexed: yes (`index-v1.json`, `versionCode 7`, `1.6.0`). Green: no — it does not apply `no-gms-check`, has no release job, no `apksigner` step, no cert check, and falls back to `assembleDebug` when the keystore secret is absent. **CODE-VERIFIED** | The template's `build.yml` is not a copy of it. It is the workflow `RELEASE-POLICY.md` §5 describes, which no app runs yet. |
| 9 | njqa enforces the per-class permission allow-list | njqa emits an allow-list violation as a **warning**; only `NEVER` permissions, `targetSdk < 34`, banned dex, `debuggable` and a missing signature are **problems**. **CODE-VERIFIED** (`njqa.py` `check()`) | `tools/check-permissions.py` makes the allow-list a hard failure at build time. Without it, item 1.5's "policy checks" is a comment. |
| 10 | `index-policy.json` `extraBannedDex` is "now filled" | The zip's version has 9 groups; `njqa.py`'s `BANNED_GROUPS` has **10** — it adds `io/sentry`. The index gate and the build gate disagree. **CODE-VERIFIED** | **P4**: pick one list. The template reads `policy/banned-groups.json`, generated from njqa's dict, so there is one list with one owner. |

Two smaller ones, both load-bearing:

- `com.nijatva.dialer` v7 requests `SYSTEM_ALERT_WINDOW`, which `njqa.py` lists in `NEVER`. Dialer would fail njqa today, so "11 apps have releases" must not be read as "11 apps pass". **CODE-VERIFIED**
- The prompt puts `index-policy.json` at the suite root; it lives at `nijatva-suite/tools/index-policy.json`. The zip's README has the right path, the prompt does not. **CODE-VERIFIED**

---

## 1. Before the template — the fixes, corrected

The zip's four patches are correct except for one broken workflow. Applied in this order.

| # | Fix | Repo · file | Proof it worked | Blocks |
|---|---|---|---|---|
| **P0** | Nothing. Read this table. | — | — | — |
| **P1** | `.jar` exception **+ the missing checksum** + delete the stale password note + delete the unused AAR | `nijatva-suite/docs/SECURITY-POLICY.md`, `nijatva-photo-editor/gradle/wrapper/gradle-wrapper.properties`, `nijatva-photo-editor/app/libs/nijatva-signature-1.0.0.aar` | `bash tools/check-policy.sh` prints `check-policy: clean` in `nijatva-photo-editor` | Every generated app inherits the guard |
| **P2** | Publish `in.nijatva.no-gms-check:0.1.0` — **with the workflow bug fixed** | `no-gms-check/build.gradle.kts`, `.github/workflows/publish.yml` | A scratch project resolves the plugin marker from GitHub Packages at tag `v0.1.0` | The template's first commit |
| **P3** | Decide the certificate question in writing | `nijatva-suite/docs/RELEASE-POLICY.md` §4, `SECURITY-POLICY.md` §2.2 | §4's fingerprint block is filled, and §2.2 no longer says "one keystore for the whole suite" while the index holds two | The template's `signing_cert_sha256` default |
| **P4** | `extraBannedDex` and `njqa.BANNED_GROUPS` agree | `nijatva-suite/tools/index-policy.json` **or** `nijatva-qa/njqa.py` | A one-line test asserts the two key sets are equal | The index gate |
| **P5** | `design-validate.yml` (zip item 4) **+ full-SHA pins** | `nijatva-design/.github/workflows/validate.yml` | `diff` against the live file shows exactly the `.jar` step changed | The design gate |

### P1 — three edits, not one

The zip's `SECURITY-POLICY-patch.md` is correct as far as it goes. It is not sufficient.

**(a)** Apply the zip patch to §2.2 and to audit item 1. **DOC-ONLY** — it is prose until someone commits it.

**(b)** The exception is conditional on `distributionSha256Sum`, and the reference app does not have one:

```properties
# nijatva-photo-editor/gradle/wrapper/gradle-wrapper.properties  (today — CODE-VERIFIED)
distributionUrl=https\://services.gradle.org/distributions/gradle-8.9-bin.zip
networkTimeout=10000
validateDistributionUrl=false
# no distributionSha256Sum line
```

Add `distributionSha256Sum=<64 hex>` for `gradle-8.9-bin.zip`. Take the value from
`https://services.gradle.org/distributions/gradle-8.9-bin.zip.sha256` — do not type it from memory.
Without this the amended policy still fails the app the policy is calibrated against, which is exactly
the failure mode the patch was written to end. **DOC-ONLY**

**(c)** Delete `app/libs/nijatva-signature-1.0.0.aar`. Nothing references it: `app/build.gradle.kts`
resolves `implementation("com.nijatva:signature:1.0.0")` through `settings.gradle.kts`'s GitHub
Packages repository. Deleting an unreferenced AAR changes no build input. **CODE-VERIFIED**

Also delete the stale parenthetical in §2.2 (correction 6).

The 20 PNGs are **not** P1. Removing them means re-wiring the launcher icon to the design repo's
`@drawable/ic_launcher_background` form, which is a change to the app's look — it belongs with the
template's icon story, and Photo Editor can follow in its own PR.

### P2 — the zip's publish workflow cannot run

`no-gms-check` has **no Gradle wrapper** (`gradlew` is absent; its own `build.yml` uses
`gradle/actions/setup-gradle` with `gradle-version: "8.10.2"`). The zip's `no-gms-publish.yml` runs
`./gradlew test` and `./gradlew publish`, so it fails on step one. **CODE-VERIFIED**

Replace those two steps with the pattern the repo already uses:

```yaml
      - uses: gradle/actions/setup-gradle@8da46b539cd8fe6ab27ca75128919a18d757604c   # v6.4.1
        with:
          gradle-version: "8.10.2"

      - name: Test the plugin
        run: gradle test --no-daemon

      - name: Publish to GitHub Packages
        env:
          GITHUB_ACTOR: ${{ github.actor }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: gradle publish --no-daemon
```

The publishing block itself (`no-gms-publish-block.kts`) is correct: `java-gradle-plugin` plus
`maven-publish` publishes both the plugin marker and the jar, which is what makes
`plugins { id("in.nijatva.no-gms-check") version "0.1.0" }` resolvable. **CODE-VERIFIED**
(`build.gradle.kts`: `group = "in.nijatva"`, `version = "0.1.0"`, id and implementation class exactly as
the prompt states.)

One consequence the prompt does not mention: the marker lives at
`https://maven.pkg.github.com/nijatva/no-gms-check`, so the generated app must list that URL under
**`pluginManagement.repositories`**, not only under `dependencyResolutionManagement`. A `plugins {}`
block resolves through `pluginManagement`; the prompt's §1.1 puts the maven block next to the
`implementation(...)` line, which is not enough. The template does both.

### P3 — the decision, stated as an option

Two certificates, both confirmed in `index-v1.json` **CODE-VERIFIED**:

| Cert SHA-256 | Signer DN | Apps |
|---|---|---|
| `32ef7fb704c1ad0666a0177dd69d81167797963d45297e1b06523bedf1d5927d` | `CN=Vasudev Dangaya, O=Nijatva Photo Editor, C=IN` | Photo Editor |
| `728f28ac5f8766cbf804cb05eaf95a98e858883f784ba85c90a16217e98620d9` | `CN=MyDialer, OU=Vasudev, O=Vasudev, L=India, ST=India, C=IN` | Contacts, Dialer, Messages |

`SECURITY-POLICY.md` §2.2 ("one keystore for the whole suite") and `RELEASE-POLICY.md` §4 (one
fingerprint, block left unfilled) both assume one. The index holds two. **DOC-ONLY vs CODE-VERIFIED**

The route that costs no user an uninstall:

1. **One key forward, two grandfathered.** New apps sign with one key — pick the
   `CN=MyDialer, …` cert, because it already covers three apps against one. The `…Photo Editor` cert
   stays valid for Photo Editor forever.
2. **Amend the two sentences, do not weaken the rule.** §2.2 becomes "one keystore for new apps; an app
   that already shipped keeps its key, because Android has no silent rotation". §4 records **both**
   fingerprints with the app list.
3. **The index keeps pinning per app.** `generate_index.py` already stores `sig` per entry; nothing in
   the generator assumes one org-wide value. **CODE-VERIFIED**
4. **`RELEASE-POLICY.md` §4 gets its values filled.** Today the block is `<fill from apksigner verify
   --print-certs>`. That is P3's completion criterion, and it is also the test: `tools/check-cert-pin.py`
   compares the built APK's cert against the value the app pinned, and against this table.

The template therefore asks for the fingerprint **per app** (`signing_cert_sha256`, §3), defaults it to
empty, and fails closed: an unpinned app can build, but its release job refuses to publish. Never a
single organisation-wide variable — the prompt is right about that, and the reason is visible in the
index.

### P4 — one banned list, one owner

`nijatva-suite/tools/index-policy.json` today:

```json
{ "minTargetSdk": 34, "extraBannedDex": { }, "apps": { } }
```

Empty. **CODE-VERIFIED** The zip fills it with 9 groups. `njqa.py`'s `BANNED_GROUPS` has 10 — the extra
one is `io/sentry`, labelled "self-hosted only, needs a decision". **CODE-VERIFIED**

Two lists that disagree is worse than one list that is short: a build passes `no-gms-check`, passes
njqa, and is refused by the index for a reason nobody wrote down. The template ships
`policy/banned-groups.json`, generated by `tools/sync-policy.py` from `njqa.py`, and CI asserts the three
copies are equal:

```bash
python3 tools/sync-policy.py --check   # policy/banned-groups.json == njqa.BANNED_GROUPS == index-policy.extraBannedDex
```

Whichever way P4 is decided, `io/sentry` gets a written answer, because the suite's own policy §6 says
"it does not add a crash reporter, even self-hosted, until `core:logging` exists".

### P5 — apply the zip's design workflow, then pin it

The zip's `design-validate.yml` differs from the live file by exactly one step (the `.jar` exception,
plus the `|| true` that keeps `set -e` from tripping). Every other line — `requirements-dev.txt`,
`scripts/gen_tokens.py --check`, `check_icons.py`, `check_strings.py`, `gen_catalog.py`, `catalog.html`
staleness — matches `nijatva-design` byte for byte. **CODE-VERIFIED** So it is safe to apply as-is.

But both the zip's file and the live one pin `actions/checkout@v4` and `actions/setup-python@v5` by
**major version**, which the template's own hard rule forbids. Fix that in the same commit, or the
first thing a reviewer sees is the rule being broken by the fix that was supposed to enforce it:

```yaml
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1        # v7.0.1
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0   # v7.1.0
```

**WEB-VERIFIED** (GitHub API, 25 Nov 2026). Same for `no-gms-publish.yml` and `nijatva-qa`'s own
`njqa.yml`, which still uses `@v4`/`@v5` throughout — that one matters most, because the template's
`qa` job calls it.

---

## 2. The file tree

One line per file. `T` marks a file the template owns (overwritten on `copier update`); `A` marks one the
app owns (`_skip_if_exists`, never touched again). Everything under `template/` is rendered.

```
nijatva-templates/
├── README.md                                   T  how to run it; the three fixes above it; what it will not do
├── CHANGELOG.md                                T  one entry per tag; `_migrations` in copier.yml reads this
├── LICENSE                                     T  Apache-2.0, same as the rest of the org
├── .gitignore                                  T  .design/ (the design checkout), .venv/, __pycache__
├── copier.yml                                  T  every question, default and validator — §3
├── pins/
│   ├── actions.lock.yml                        T  action name -> 40-hex SHA; the single source for every `uses:`
│   └── gradle-wrapper.jar.sha256               T  the wrapper jar's own digest, so a swapped jar fails CI
├── policy/
│   ├── app-class-permissions.json              T  ALLOWED + NEVER per class, generated from njqa.py
│   └── banned-groups.json                      T  the one banned-group list (P4), generated from njqa.py
├── tools/
│   ├── update-action-pins.py                   T  resolves tags to SHAs, rewrites pins/actions.lock.yml (needs network; maintainer only)
│   ├── check-action-pins.py                    T  fails if any `uses:` is not a 40-hex SHA
│   ├── sync-policy.py                          T  regenerates policy/*.json from njqa.py at the pinned ref; --check for CI
│   └── verify-template.py                      T  renders every case in tests/cases and asserts the expected tree
├── tests/
│   ├── test_render.py                          T  pytest over tests/cases: does each combination render and self-check?
│   └── cases/{clock-compose.yml,notes-javaview.yml,vault-javaview.yml,phone-compose.yml}
├── .github/workflows/
│   ├── template-ci.yml                         T  render every case, run every tool against the render, no network
│   └── release.yml                             T  tags vX.Y.Z only after template-ci is green on that commit
└── template/                                   T  everything below renders into the new app
    ├── {{ _copier_conf.answers_file }}.jinja   T  .copier-answers.yml — the file `copier update` reads
    ├── .gitignore                              A  build/, .gradle/, .design/, local.properties, *.keystore
    ├── .gitattributes                          T  `*.jar binary`, `gradlew text eol=lf`, lockfile marked generated
    ├── README.md                               A  what the app is; how to build it; the three secrets it needs
    ├── settings.gradle.kts.jinja               T  pluginManagement + dependencyResolutionManagement, both with GitHub Packages creds
    ├── build.gradle.kts.jinja                  T  AGP 8.7.2 / Kotlin 2.0.21 declared `apply false`, as the reference does
    ├── gradle.properties.jinja                 T  parallel=false, caching=true, daemon=false, nonTransitiveRClass=true
    ├── gradle/wrapper/gradle-wrapper.jar       T  the one permitted binary; digest checked against pins/
    ├── gradle/wrapper/gradle-wrapper.properties.jinja  T  Gradle 8.9 + distributionSha256Sum (correction 2)
    ├── gradlew / gradlew.bat                   T  the wrapper scripts
    ├── .github/workflows/build.yml.jinja       T  policy -> build -> qa -> release — §4
    ├── .github/workflows/verify-indexed.yml.jinja  T  weekly: njqa with strict-index: true against the published APK — §4.4
    ├── app/build.gradle.kts.jinja              T  signing, minify=true, targetSdk assertion, checkNoGms wired to preBuild
    ├── app/proguard-rules.pro                  T  keeps what R8 would otherwise remove; minify is on, so this is load-bearing
    ├── app/src/main/AndroidManifest.xml.jinja  T  zero permissions by default; the class allow-list decides what may be added
    ├── app/src/main/res/values/colors.xml      T  copied from nijatva-design, byte-identical
    ├── app/src/main/res/values-night/colors.xml T copied from nijatva-design, byte-identical
    ├── app/src/main/res/values/dimens.xml      T  copied from nijatva-design, byte-identical
    ├── app/src/main/res/values/nj_strings.xml  T  the 40 design strings + 1 plurals; renamed so app strings stay app-owned
    ├── app/src/main/res/values-hi/nj_strings.xml T the same in Hindi
    ├── app/src/main/res/values/strings.xml     A  app_name, tagline, privacy banner text — the app's own words
    ├── app/src/main/res/values/themes.xml.jinja T the XML theme; both variants need one, the compose one is a shell
    ├── app/src/main/res/drawable/ic_launcher_{background,foreground,monochrome}.xml  T  copied from the design icon set
    ├── app/src/main/res/mipmap-anydpi-v26/ic_launcher{,_round}.xml  T  copied from the design icon set
    ├── docs/NIJATVA-SOURCES.lock.yml.jinja     T  the five pinned refs + icon-set — §1.6 of the prompt, plus one field
    ├── docs/WORDING.md                         T  copied from nijatva-design/wording.md, byte-identical
    ├── docs/OWNERSHIP.md                       T  which files the template owns and which the app owns — the `copier update` contract
    ├── docs/RELEASE-CHECKLIST.md.jinja         T  RELEASE-POLICY §9, twelve lines, with this app's class and cert filled in
    ├── docs/DECISIONS.md                       A  the app's own decisions; never overwritten, so `copier update` has somewhere to point
    ├── tools/check-design-sync.py              T  §5 — the drift gate
    ├── tools/design-map.json                   T  design path -> app path; the mapping check-design-sync compares through
    ├── tools/check-permissions.py              T  manifest permissions vs the class allow-list (correction 9)
    ├── tools/check-policy.sh                   T  binaries, wrapper checksum, raster images — the tested script in §5.5
    ├── tools/check-tag.sh                      T  vMAJOR.MINOR.PATCH only; rejects latest/-debug/-preview, per RELEASE-POLICY §2
    ├── tools/verify-build-config.sh            T  asserts minify=true, no applicationIdSuffix, targetSdk>=34 in the built APK
    ├── tools/verify-signing.sh                 T  apksigner --print-certs, compares the cert SHA-256 to the pin
    ├── tools/record-apk.sh                     T  sha256sum + aapt2 dump badging into build/evidence/ (RELEASE-POLICY §3.8)
    ├── tools/make-ci-keystore.sh               T  a throwaway key for pull requests only, so a PR never needs the release key
    ├── tools/flatten-variant.py                T  moves the chosen variant's files to the repo root, then deletes the variant dirs — §6
    ├── tools/pin-lock.py                       T  resolves `main` to a 40-hex SHA, checks icons/<icon_set> exists, writes the lock
    ├── tools/lock.py                           T  read/verify the lock file; the CI cross-check in §4.2
    ├── tools/init-repo.sh                      T  git init + first commit, so `copier update` has a clean tree to merge into
    ├── tools/check-release-version.sh          T  tag == versionName, versionCode > the last tag (RELEASE-POLICY 2, 6)
    ├── tools/fetch-design.sh                   T  local-only clone of nijatva-design into .design/ at the locked ref
    ├── compose/                                T  only the 6 files that differ for Compose — §6.1
    │   └── app/src/main/kotlin/{{ package_path }}/
    │       ├── MainActivity.kt.jinja           T  Compose entry point: theme, Scaffold, banner call
    │       ├── ui/Theme.kt.jinja               T  Material3 scheme built from the nj_ colour tokens
    │       └── ui/PrivacyBanner.kt.jinja       T  SAF state + whether INTERNET is held (item 1.5.5)
    └── java-view/                              T  only the 4 files that differ for Java-View — §6.1
        └── app/src/main/
            ├── java/{{ package_path }}/MainActivity.java.jinja   T  View entry point: setContentView, banner attach
            ├── java/{{ package_path }}/ui/Theme.java.jinja       T  the nj_ colours read as resources; no Material3
            ├── java/{{ package_path }}/ui/PrivacyBanner.java.jinja  T  the same banner as a LinearLayout, same strings
            └── res/layout/activity_main.xml.jinja                T  the one layout the variant needs
```

Two structural decisions in that tree, both forced by the repositories:

- **`nj_strings.xml`, not `strings.xml`.** Photo Editor merges the design's 40 keys into its own
  165-key `strings.xml`. That single file is then both template-owned and app-owned, so every
  `copier update` conflicts and every design change lands on top of the app's own strings. Splitting
  them costs one filename and makes §5 a byte comparison. **CODE-VERIFIED** (165 `<string>` lines,
  42 of which carry `nj_`).
- **No version catalog.** Photo Editor has no `libs.versions.toml`; it states versions inline. A catalog
  would be an improvement, and it would also be a second thing to keep in step with five repos. Not this
  release.

---

## 3. `copier.yml`

Every question, type, default and validator. Copier 9.4+ (`_min_copier_version`), because
`regex_search` in validators and Jinja-rendered `_exclude` both arrived by then.

```yaml
# copier.yml — nijatva-templates
# A new Nijatva app, correct on its first commit: signed release CI, policy checks,
# the suite's look, and no banned dependency. Not a good app — a correct start.

_min_copier_version: "9.4.0"
_templates_suffix: ".jinja"
_subdirectory: template
_answers_file: ".copier-answers.yml"

_message_before_copy: |
  nijatva-templates: generating a Nijatva app.
  Needs: python3, git, network (to resolve the pinned refs), and GITHUB_ACTOR/GITHUB_TOKEN
  exported if you want the first `./gradlew` run to resolve com.nijatva:signature.

_message_after_copy: |
  Generated {{ _copier_conf.dst_path }}.
  Next, in that directory:
    export GITHUB_ACTOR=<you> GITHUB_TOKEN=<token with read:packages>
    ./gradlew :app:assembleDebug        # first build, no secrets needed
    git remote add origin git@github.com:nijatva/nijatva-{{ slug }}.git && git push -u origin main
  Then set the three repository secrets (KEYSTORE_BASE64, KEYSTORE_PASSWORD, KEY_PASSWORD)
  and read docs/RELEASE-CHECKLIST.md before the first tag.
  {% if app_class == 'vault' %}
  VAULT: this app is the stated exception. It must hold FLAG_SECURE, declare no INTERNET
  permission, and gate its store behind biometrics. The template cannot check the last one.
  {% endif %}
  {% if not signing_cert_sha256 %}
  SIGNING: no certificate pinned, so `release` will refuse to publish until you set
  signing_cert_sha256 in .copier-answers.yml and PINNED_CERT_SHA256 in build.yml.
  {% endif %}

# The two variants live side by side; exactly one survives. Copier renders these
# patterns with the answers, so the unselected directory never reaches the app.
_exclude:
  - "{% if ui_framework != 'compose' %}compose{% endif %}"
  - "{% if ui_framework != 'java-view' %}java-view{% endif %}"

# App-owned files. On `copier copy` they are skipped if present; on `copier update`
# they are never overwritten. This list IS the update contract — see §7.
_skip_if_exists:
  - "app/src/main/java/**"
  - "app/src/main/kotlin/**"
  - "app/src/main/res/layout/**"
  - "app/src/main/res/values/strings.xml"
  - "docs/DECISIONS.md"
  - "README.md"

_tasks:
  # 1. move the chosen variant's files to the repository root and delete the variant dirs
  - "python3 tools/flatten-variant.py {{ ui_framework }}"
  # 2. resolve `main` to a 40-char commit and write docs/NIJATVA-SOURCES.lock.yml;
  #    also fails if nijatva-design has no icons/<icon_set>
  - "python3 tools/pin-lock.py --design {{ design_ref }} --suite {{ suite_ref }} --qa {{ qa_ref }} --icon-set {{ icon_set }}"
  # 3. the generated app must pass its own policy before it has a first commit
  - "bash tools/check-policy.sh"
  - "python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class {{ app_class }}"
  # 4. first commit, because `copier update` needs a git repo and a clean tree
  - "bash tools/init-repo.sh nijatva-{{ slug }}"

# Version jumps that need code, not a merge. `when` runs on both stages; keep the
# command idempotent. Example for the first real migration:
_migrations:
  - version: v1.1.0
    when: "{{ _stage == 'before' }}"
    command: ["python3", "tools/migrate-v1_1_0.py"]

# ---------------------------------------------------------------- questions

app_name:
  type: str
  help: >-
    Display name, without the "Nijatva " prefix. The launcher label becomes
    "Nijatva <app_name>". Title case, 1-24 characters.
  default: Clock
  validator: >-
    {% if not (app_name | regex_search('^[A-Z][A-Za-z0-9]*( [A-Z0-9][A-Za-z0-9]*)*$')) %}
    app_name must start with a capital letter and use letters, digits and single spaces only.
    {% elif app_name | length > 24 %}
    app_name must be 24 characters or fewer, so "Nijatva " + the name fits a launcher label.
    {% endif %}

slug:
  type: str
  help: >-
    Repository and package suffix: repo nijatva-<slug>, package <package_prefix>.<slug>.
    Lowercase a-z and 0-9, 2-20 characters, starting with a letter.
    LOCKED at the first release — changing it breaks the update path for every installed user
    (RELEASE-POLICY.md 2).
  default: clock
  validator: >-
    {% if not (slug | regex_search('^[a-z][a-z0-9]{1,19}$')) %}
    slug must be 2-20 characters: lowercase a-z and 0-9, starting with a letter.
    {% elif slug in ['app','res','java','kotlin','docs','tools','gradle','build','settings','main','test','debug','release','android','data','core','design','suite','qa','templates','index','system','library','internal','support','nijatva','signature','policy','pins'] %}
    slug "{{ slug }}" is a reserved directory, Gradle task or resource name.
    {% endif %}

app_class:
  type: str
  choices:
    utility: "Calculator, Clock, Notes, QR, PDF, Device Info, Expenses, Tasks, Keyboard — SAF only, no INTERNET"
    media:   "Gallery, Photos, Camera, Music, Video — READ_MEDIA_*, CAMERA"
    phone:   "Dialer, Contacts, Messages — contacts/SMS/call permissions, only as default handler"
    browser: "Browser — INTERNET, optional POST_NOTIFICATIONS"
    vault:   "Vault, WorkSpace — biometrics, QUERY_ALL_PACKAGES; no INTERNET"
  default: utility
  help: >-
    Decides the permission allow-list the build enforces (SECURITY-POLICY.md 2.4, and njqa's
    ALLOWED table). A wrong class is a policy violation that CI catches, not a preference.

ui_framework:
  type: str
  choices:
    compose: "Kotlin + Jetpack Compose (the reference stack: AGP 8.7.2, Kotlin 2.0.21)"
    java-view: "Java + XML layouts (AppCompat/Material views)"
  default: compose
  help: >-
    React Native is not an option: Vault is the one stated exception and it is a repo of its own.

package_prefix:
  type: str
  choices:
    in.nijatva: "the policy default (RELEASE-POLICY.md 2)"
    com.nijatva: "the four apps already indexed use this; the fallback the policy allows"
  default: in.nijatva
  help: >-
    The package is locked at first release. Choose once, deliberately.

version_name:
  type: str
  default: "0.1.0"
  help: "The first versionName. versionCode starts at 1; the tag will be v<version_name>."
  validator: >-
    {% if not (version_name | regex_search('^[0-9]+\.[0-9]+\.[0-9]+$')) %}
    version_name must be MAJOR.MINOR.PATCH — RELEASE-POLICY.md 2 forbids two-part and dated versions.
    {% endif %}

icon_set:
  type: str
  default: "clock"
  help: >-
    The set to copy from nijatva-design/icons/. 31 sets exist today. The name is checked
    against the pinned design commit during generation, so a typo fails immediately
    instead of at the first build.
  validator: >-
    {% if not (icon_set | regex_search('^[a-z][a-z0-9]*$')) %}
    icon_set must be a lowercase directory name under nijatva-design/icons/.
    {% endif %}

signing_cert_sha256:
  type: str
  default: ""
  help: >-
    SHA-256 of the signing certificate this app pins, 64 lowercase hex. Per app, never
    organisation-wide — the index holds two certificates today (RELEASE-POLICY.md 4).
    Known values:
      32ef7fb704c1ad0666a0177dd69d81167797963d45297e1b06523bedf1d5927d  CN=Vasudev Dangaya, O=Nijatva Photo Editor
      728f28ac5f8766cbf804cb05eaf95a98e858883f784ba85c90a16217e98620d9  CN=MyDialer, OU=Vasudev, O=Vasudev
    Empty is allowed and fails closed: the app builds, the release job refuses to publish.
  validator: >-
    {% if signing_cert_sha256 and not (signing_cert_sha256 | regex_search('^[0-9a-f]{64}$')) %}
    signing_cert_sha256 must be 64 lowercase hex characters, or empty.
    {% endif %}

design_ref:
  type: str
  default: "main"
  help: >-
    The nijatva-design commit to pin. `main` is resolved to a 40-character SHA during
    generation and written to the lock file; the lock file never keeps a branch name.
  validator: >-
    {% if not (design_ref | regex_search('^(main|[0-9a-f]{40})$')) %}
    design_ref must be `main` or a full 40-character commit SHA.
    {% endif %}

suite_ref:
  type: str
  default: "main"
  help: "The nijatva-suite commit whose policies this app is generated against."
  validator: >-
    {% if not (suite_ref | regex_search('^(main|[0-9a-f]{40})$')) %}
    suite_ref must be `main` or a full 40-character commit SHA.
    {% endif %}

qa_ref:
  type: str
  default: "main"
  help: >-
    The nijatva-qa commit whose reusable workflow this app calls. Pinned in build.yml as a
    full SHA, because a reusable workflow is a `uses:` and RELEASE-POLICY.md 5 runs it on
    every build.
  validator: >-
    {% if not (qa_ref | regex_search('^(main|[0-9a-f]{40})$')) %}
    qa_ref must be `main` or a full 40-character commit SHA.
    {% endif %}

vault_ack:
  type: bool
  default: false
  when: "{{ app_class == 'vault' }}"
  help: >-
    Vault is the suite's stated exception (React Native, encrypted store, biometric gate).
    Confirm you accept the extra rules: FLAG_SECURE on every screen, no INTERNET permission,
    AES-GCM with an AndroidKeyStore key, and no plaintext at rest.
  validator: >-
    {% if app_class == 'vault' and not vault_ack %}
    A vault app needs this acknowledgement — SECURITY-POLICY.md 2.3 and 2.4 apply in full.
    {% endif %}
```

Four decisions inside that file are worth naming:

- **`signing_cert_sha256` defaults to empty, not to a fingerprint.** A default fingerprint would sign
  the first commit with a certificate the owner may not hold, and the failure would appear at the
  index, months later. Empty fails closed at the release job, which is where the cost is visible.
- **`icon_set` is validated against the design repository, not against a list in `copier.yml`.** A list
  in `copier.yml` goes stale the day design adds a set; `pin-lock.py` reads the real directory at the
  real ref.
- **`suite_ref` and `qa_ref` are questions even though the prompt only asks for the design commit.**
  The prompt's own lock file (§1.6) has all five entries; two of them would otherwise have no source.
- **`_skip_if_exists` is the update contract.** It is short on purpose: the shorter it is, the fewer
  files a `copier update` can surprise.

---

## 4. The generated app's `build.yml`

Order follows `RELEASE-POLICY.md` §5 (check → no-gms-check → binary guard → assembleRelease →
apksigner → badging → upload), with one deliberate change: the binary guard, the tag check, the
permission gate and the design sync run **first**, in a job with no Android SDK, so a policy violation
fails in about thirty seconds instead of after a full build. **DOC-ONLY** (that reordering is mine).

Every `uses:` carries a 40-character SHA resolved today **WEB-VERIFIED**, and
`tools/check-action-pins.py` fails the build if one ever regresses to a major version.

```yaml
# .github/workflows/build.yml — rendered by nijatva-templates
name: build

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read          # raised per job, never workflow-wide

concurrency:
  group: build-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

env:
  APP_CLASS: "utility"
  ARTIFACT: "nijatva-clock-apk"
  # Empty = unpinned. The release job refuses to publish while this is empty.
  PINNED_CERT_SHA256: ""

jobs:
  # ---------------------------------------------------------------- policy
  # No Android SDK, no JDK, no Gradle. Everything here reads text.
  policy:
    name: policy
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1   # v7.0.1
        with:
          fetch-depth: 0        # tags, for the tag-pattern check

      - name: Tag is vMAJOR.MINOR.PATCH
        if: startsWith(github.ref, 'refs/tags/')
        run: bash tools/check-tag.sh "$GITHUB_REF_NAME"

      - name: No binary, no keystore, no raster icon
        run: bash tools/check-policy.sh

      - name: Every action is pinned to a commit
        run: python3 tools/check-action-pins.py .github/workflows

      - name: Manifest stays inside the class allow-list
        run: python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class "$APP_CLASS"

      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1   # v7.0.1
        with:
          repository: nijatva/nijatva-design
          ref: 5563c0bfb1b8702868efc674ada5384302107081                   # rendered from design_ref
          path: .design

      - name: Copied design files match the pinned design commit
        run: python3 tools/check-design-sync.py --design-dir .design

      - name: Lock file matches what is actually pinned
        run: python3 tools/lock.py verify --design-dir .design

  # ----------------------------------------------------------------- build
  build:
    name: build and sign
    needs: policy
    runs-on: ubuntu-latest
    timeout-minutes: 30
    permissions:
      contents: read
      packages: read         # com.nijatva:signature and the no-gms-check plugin marker
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1   # v7.0.1

      - uses: actions/setup-java@d1374f8ac74474200d16ef8ecee22c7ae7a51880  # v6.3.0
        with:
          distribution: temurin
          java-version: "17"

      - uses: gradle/actions/setup-gradle@8da46b539cd8fe6ab27ca75128919a18d757604c  # v6.4.1
        with:
          cache-read-only: ${{ github.event_name == 'pull_request' }}

      - name: Android platform and build tools
        run: |
          SDKMANAGER="${ANDROID_HOME:-$ANDROID_SDK_ROOT}/cmdline-tools/latest/bin/sdkmanager"
          [ -x "$SDKMANAGER" ] || SDKMANAGER="$(command -v sdkmanager)"
          yes | "$SDKMANAGER" --install "platforms;android-35" "build-tools;35.0.0" > /dev/null

      - name: Is the release key configured?
        id: key
        env:
          KEYSTORE_BASE64: ${{ secrets.KEYSTORE_BASE64 }}
        run: |
          if [ -n "$KEYSTORE_BASE64" ]; then echo "present=true" >> "$GITHUB_OUTPUT"
          else echo "present=false" >> "$GITHUB_OUTPUT"; fi

      - name: Restore the release keystore
        if: steps.key.outputs.present == 'true'
        env:
          KEYSTORE_BASE64: ${{ secrets.KEYSTORE_BASE64 }}
        run: printf '%s' "$KEYSTORE_BASE64" | base64 -d > nijatva-release.keystore

      - name: Throwaway key for a pull request
        if: steps.key.outputs.present != 'true' && github.event_name == 'pull_request'
        run: bash tools/make-ci-keystore.sh

      - name: Refuse to build a release without the release key
        if: steps.key.outputs.present != 'true' && github.event_name != 'pull_request'
        run: |
          echo "::error::KEYSTORE_BASE64 is not set. A release is signed with the suite key (RELEASE-POLICY.md 3.2); a debug-signed APK is not a release."
          exit 1

      - name: check — includes checkNoGms and the unit tests
        env:
          GITHUB_ACTOR: ${{ github.actor }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: ./gradlew :app:check --no-daemon

      - name: assembleRelease
        env:
          GITHUB_ACTOR: ${{ github.actor }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
        run: ./gradlew :app:assembleRelease --no-daemon

      - name: The build config is a release config
        run: bash tools/verify-build-config.sh

      - name: Certificate matches the pinned fingerprint
        env:
          PINNED_CERT_SHA256: ${{ env.PINNED_CERT_SHA256 }}
        run: bash tools/verify-signing.sh

      - name: Record sha256, badging and certificate
        run: bash tools/record-apk.sh

      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9  # v7.0.2
        with:
          name: ${{ env.ARTIFACT }}
          path: app/build/outputs/apk/release/*.apk
          if-no-files-found: error

      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9  # v7.0.2
        with:
          name: release-evidence
          path: build/evidence/

      - name: Forget the keystore
        if: always()
        run: rm -f nijatva-release.keystore ci-release.keystore

  # -------------------------------------------------------------------- qa
  # The reusable workflow, pinned by SHA. Its inputs are exactly:
  # app-class, artifact-name, apk-glob, index-url, strict-index.
  qa:
    name: njqa
    needs: build
    permissions:
      contents: read
    uses: nijatva/nijatva-qa/.github/workflows/njqa.yml@b4318369c5bed5b378a3fb2b772e21f09fa06533
    with:
      app-class: utility                 # rendered from app_class
      artifact-name: nijatva-clock-apk   # rendered; must equal env.ARTIFACT above
      apk-glob: "apk/**/*.apk"
      index-url: "https://raw.githubusercontent.com/nijatva/nijatva-suite/b34a8d20f44565eaf932921f4830c2c9a948f45e/index-v1.json"
      strict-index: false                # see 4.3 — true belongs to the index job, not here

  # --------------------------------------------------------------- release
  release:
    name: publish
    if: startsWith(github.ref, 'refs/tags/v')
    needs: qa
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write        # create the release and attach assets
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1   # v7.0.1
        with:
          fetch-depth: 0

      - uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333  # v8.0.2
        with:
          name: nijatva-clock-apk
          path: dist

      - uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333  # v8.0.2
        with:
          name: release-evidence
          path: dist/evidence

      - name: Tag, versionName and versionCode agree
        run: bash tools/check-release-version.sh "$GITHUB_REF_NAME"

      - name: Publish the release
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          gh release create "$GITHUB_REF_NAME" dist/*.apk dist/evidence/* \
            --title "Nijatva Clock $GITHUB_REF_NAME" \
            --generate-notes
```

### 4.1 Secrets and permissions, exactly

| Secret | Used by | Not a secret |
|---|---|---|
| `KEYSTORE_BASE64` | `build` (restore), deleted in an `always()` step | `KEY_ALIAS` — it is `nijatva`, in `app/build.gradle.kts` |
| `KEYSTORE_PASSWORD` | `build` → `assembleRelease` | the keystore path — `../nijatva-release.keystore` |
| `KEY_PASSWORD` | `build` → `assembleRelease` | `PINNED_CERT_SHA256` — a public fingerprint, in `build.yml` |

| Job | `permissions` | Why that and no more |
|---|---|---|
| `policy` | inherited `contents: read` | reads text; the design checkout is a public repo |
| `build` | `contents: read`, `packages: read` | `com.nijatva:signature:1.0.0` and the plugin marker both come from GitHub Packages, which authenticates even for public packages |
| `qa` | `contents: read` | `njqa.yml` declares the same; it checks out the app and nijatva-qa |
| `release` | `contents: write` | one release, one tag, assets attached |

`GITHUB_ACTOR` / `GITHUB_TOKEN` are exported into the Gradle steps because `settings.gradle.kts` reads
them for the maven block — the same mechanism Photo Editor uses. **CODE-VERIFIED**

### 4.2 Why the qa job has no `needs:`-style trick

The artifact must exist before njqa runs, so `qa` `needs: build` and downloads by `artifact-name`.
njqa's own workflow does `actions/download-artifact@v4` with `name: ${{ inputs.artifact-name }}` into
`apk/`, then `ls apk/**/*.apk | head -1`. **CODE-VERIFIED** So `artifact-name` and `env.ARTIFACT` must
be the same string — that is why both are rendered from `slug` and why `tools/lock.py verify` also
cross-checks them. Photo Editor's own workflow has them right (`nijatva-editor-apk` in both places);
a template that drifts here fails with `if-no-files-found: error` on every build.

### 4.3 `strict-index: false` — the proof the prompt asks for

`njqa.py`'s `against_index()` returns `"package X is not in the index"` when the package has no entry,
and compares `hash`, `sig` and `minSdkVersion` when it does. **CODE-VERIFIED** Three consequences:

1. A per-commit build of an app that is already indexed compares its `versionCode` against the index.
   The index only holds *released* `versionCode`s, so a PR build fails on
   `versionCode N not in the index (index has …)`. That is a false failure on every pull request.
2. The `hash` comparison can never pass before release, because `assembleRelease` is not
   bit-reproducible — the template does not claim it is, and nothing in the suite builds twice and
   compares.
3. So `strict-index: true` can only be true **after** the APK is published and the index regenerated —
   and the index is regenerated by `nijatva-suite`, from the release asset. The strict check belongs to
   that generator (`generate_index.py`, which already refuses a mismatched `sig`/`hash`), not to the
   app's build.

The app still gets a strict check, on the right artifact: `.github/workflows/verify-indexed.yml`, on a
weekly cron and on `release: published`, downloads the published APK and runs njqa against the live
index. That is the only place where "the released APK matches the index" is a true statement.

```yaml
# .github/workflows/verify-indexed.yml
name: verify-indexed

on:
  release:
    types: [published]
  schedule:
    - cron: "0 3 * * 1"
  workflow_dispatch:

permissions:
  contents: read

jobs:
  strict:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1   # v7.0.1
        with:
          repository: nijatva/nijatva-qa
          ref: b4318369c5bed5b378a3fb2b772e21f09fa06533
          path: .njqa

      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1   # v7.0.1
        with:
          path: app

      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  # v7.1.0
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: .njqa/requirements-qa.txt

      - run: pip install -r .njqa/requirements-qa.txt

      - name: Download the published APK and the live index
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          gh release download --repo "${{ github.repository }}" --pattern '*.apk' --dir dist
          curl -fsSL https://raw.githubusercontent.com/nijatva/nijatva-suite/main/index-v1.json -o index-v1.json

      - name: njqa, strictly, against the published artifact
        run: python .njqa/njqa.py apk dist/*.apk --class utility --index index-v1.json
```

`njqa.py`'s CLI is `apk <path> --class … --index …` and exit code 1 means a policy violation
**CODE-VERIFIED**, so this job fails loudly when a published APK stops matching the index — which is
exactly the case `strict-index: false` was leaving unchecked.

### 4.4 `app/build.gradle.kts` — where four of the seven guarantees actually live

The prompt's item 1.5.4 says `targetSdk >= 34` must be asserted *in the build*, not only in CI. It is
not, in any app today. **CODE-VERIFIED** So:

```kotlin
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")          // compose variant only
    id("in.nijatva.no-gms-check") version "0.1.0"
}

android {
    namespace = "in.nijatva.clock"
    compileSdk = 35
    buildToolsVersion = "35.0.0"

    defaultConfig {
        applicationId = "in.nijatva.clock"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
        resourceConfigurations += listOf("en", "hi")
    }

    signingConfigs {
        create("release") {
            storeFile = file("../nijatva-release.keystore")
            storePassword = System.getenv("KEYSTORE_PASSWORD") ?: ""
            keyAlias = "nijatva"                        // not a secret
            keyPassword = System.getenv("KEY_PASSWORD") ?: ""
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true                      // RELEASE-POLICY 3.3; not the reference's false
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.getByName("release")
        }
        debug { applicationIdSuffix = ".debug" }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    buildFeatures { compose = true }                    // compose variant only
    lint { abortOnError = true }                        // the reference disables both; that is how
                                                        // a lint error becomes a shipped bug
}

// 1. targetSdk is asserted here, at configuration time, so a local build fails too.
require(android.defaultConfig.targetSdk == null || android.defaultConfig.targetSdk!! >= 34) {
    "targetSdk must be >= 34 (index-policy minTargetSdk); it is ${android.defaultConfig.targetSdk}"
}

// 2. no-gms-check attaches to `check`, which assembleRelease does not depend on.
//    This makes `./gradlew assembleRelease` alone still run it.
tasks.matching { it.name == "preBuild" }.configureEach { dependsOn("checkNoGms") }

dependencies {
    implementation("com.nijatva:signature:1.0.0")       // Appearance + Developer screens
    // … variant-specific, see §6
}
```

`checkNoGms` is the real task name (`NoGmsCheckPlugin` registers it and wires it to `check`).
**CODE-VERIFIED** The `preBuild` line is the difference between "CI checks it" and "it cannot be
skipped", and it is one line.

---

## 5. `tools/check-design-sync.py`

### 5.1 What it compares

Not "colors and dimens". **Eleven files**, in three kinds:

| Kind | Design source | App copy | Comparison |
|---|---|---|---|
| Tokens | `generated/values/colors.xml` | `app/src/main/res/values/colors.xml` | byte-identical after normalising line endings and trailing whitespace |
| Tokens | `generated/values-night/colors.xml` | `app/src/main/res/values-night/colors.xml` | same |
| Tokens | `generated/values/dimens.xml` | `app/src/main/res/values/dimens.xml` | same |
| Strings | `strings/common-en.xml` | `app/src/main/res/values/nj_strings.xml` | **by key**: 40 `<string>` + 1 `<plurals>`, names and values |
| Strings | `strings/common-hi.xml` | `app/src/main/res/values-hi/nj_strings.xml` | same |
| Wording | `wording.md` | `docs/WORDING.md` | byte-identical |
| Icon | `icons/<set>/res/drawable/ic_launcher_{background,foreground,monochrome}.xml` | `app/src/main/res/drawable/` | byte-identical |
| Icon | `icons/<set>/res/mipmap-anydpi-v26/ic_launcher{,_round}.xml` | `app/src/main/res/mipmap-anydpi-v26/` | byte-identical |

`icons/<set>/icon.svg` is **not** copied: it is the source the three drawables are generated from, and
the design repo's own `check_icons.py` owns it.

Strings are compared **by key, not by file**, for one reason: the app is allowed to add its own keys,
and it is not allowed to add them to `nj_strings.xml`. Extra keys in that file are drift, because a
string deleted upstream is a string the app should lose too.

### 5.2 How it fails

Exit `0` in sync, `1` drift, `2` setup problem (no design checkout, no lock file, a branch where a
commit is required). Each drifted file emits a GitHub annotation on line 1 of that file, so the failure
appears in the PR's Files-changed view, plus a unified diff in the log:

```
::error file=app/src/main/res/values/colors.xml,line=1::design drift in app/src/main/res/values/colors.xml: content differs

--- app/src/main/res/values/colors.xml
+++ nijatva-design@5563c0bf/generated/values/colors.xml
@@ -9,3 +9,3 @@
     <color name="nj_text_muted">#9A9CA1</color>
-    <color name="nj_accent">#FF0000</color>
+    <color name="nj_accent">#C2664B</color>
```

and for strings:

```
::error file=app/src/main/res/values/nj_strings.xml,line=1::design drift in app/src/main/res/values/nj_strings.xml: plurals nj_items_selected differs: design 'one=%1$d selected;other=%1$d selected' vs app 'one=%1$d selected;other=%1$d picked'
```

The last line of stderr names the repair command, which is also the only way to fix it:

```
check-design-sync: 2 file(s) differ from nijatva-design@5563c0bf; 1 missing.
Run: python3 tools/check-design-sync.py --design-dir .design --write
```

`--write` is the repair mode: it copies design over app and never runs in CI. `--design-dir` is
required — the script makes no network call, ever. In CI the directory is the `actions/checkout` of
`nijatva-design` at the pinned `ref`; locally it is `tools/fetch-design.sh`, which clones into
`.design/` (gitignored).

### 5.3 The script, tested

Run against a simulated generated app built from `nijatva-design@5563c0bf`, then mutated three ways:

```
clean                                    exit 0   "design in sync … (icon set: clock, 11 files)"
colors.xml  #C2664B -> #FF0000           exit 1   diff hunk shown, annotation on the file
nj_strings  nj_save "Save" -> "Store"    exit 1   "string nj_save differs"
plurals     other "%1$d selected"→picked exit 1   "plurals nj_items_selected differs"
delete ic_launcher_monochrome.xml        exit 1   "missing in the app"
--write, then re-run                     exit 0   "repaired N file(s)"
lock ref = "main" instead of a SHA       exit 2   "pin a 40-character commit, not a branch"
```

The plurals case is the one that mattered: the first version compared `<string>` elements only, so
`nj_items_selected` could have drifted silently. It is the only plural in the set today, which is
exactly why nobody would have noticed.

```python
#!/usr/bin/env python3
"""check-design-sync.py - fail when a generated app's copied design files drift
from nijatva-design at the commit pinned in docs/NIJATVA-SOURCES.lock.yml.

Exit codes: 0 in sync - 1 drift - 2 setup problem (missing ref, missing dir).

    python3 tools/check-design-sync.py --design-dir .design
    python3 tools/check-design-sync.py --design-dir .design --write   # repair, never in CI
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "docs" / "NIJATVA-SOURCES.lock.yml"
MAP = ROOT / "tools" / "design-map.json"


def die(msg: str) -> None:
    print(f"check-design-sync: {msg}", file=sys.stderr)
    sys.exit(2)


def lock_value(key: str, field: str) -> str:
    """Read one field of one source line, without needing PyYAML.

    sources:
      nijatva-design: { ref: "<40-hex>", icon-set: "clock" }
    """
    if not LOCK.is_file():
        die(f"{LOCK.relative_to(ROOT)} is missing")
    m = re.search(rf"^\s*{re.escape(key)}\s*:\s*\{{(.*)\}}\s*$", LOCK.read_text(), re.M)
    if not m:
        die(f"{key} not found in {LOCK.relative_to(ROOT)}")
    v = re.search(rf"\b{re.escape(field)}\s*:\s*\"?([0-9A-Za-z._-]+)\"?", m.group(1))
    if not v:
        die(f"{key}.{field} not found in {LOCK.relative_to(ROOT)}")
    return v.group(1)


def norm(text: str) -> str:
    """Compare meaning, not trailing bytes: LF endings, no trailing blank lines."""
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).rstrip("\n") + "\n"


def pairs(design: Path, icon_set: str) -> list[tuple[Path, Path]]:
    """The exact (design source, app copy) pairs this app must hold."""
    spec = json.loads(MAP.read_text())
    out = [(design / s, ROOT / d) for s, d in spec["files"]]
    for s, d in spec["icon"]:
        out.append((design / "icons" / icon_set / s, ROOT / d))
    return out


def string_keys(path: Path) -> dict[str, str]:
    """Every translatable entry, keyed so strings and plurals cannot collide.

    nijatva-design ships 40 <string> keys and one <plurals> (nj_items_selected);
    a plurals entry is compared by its per-quantity text, not just by its name.
    """
    out: dict[str, str] = {}
    for el in ET.parse(path).getroot():
        name = el.get("name")
        if el.tag == "string":
            out[f"string:{name}"] = (el.text or "")
        elif el.tag == "plurals":
            out[f"plurals:{name}"] = ";".join(
                f"{i.get('quantity')}={i.text or ''}" for i in el.findall("item"))
    return out


def compare_strings(src: Path, dst: Path) -> list[str]:
    """Keys must match exactly. A missing key is drift; an extra key is drift,
    because a design string removed upstream is a string the app should lose too."""
    want, have = string_keys(src), string_keys(dst)
    problems = []
    for key in sorted(set(want) - set(have)):
        problems.append(f"missing {key.split(':', 1)[0]} {key.split(':', 1)[1]}")
    for key in sorted(set(have) - set(want)):
        problems.append(f"{key.split(':', 1)[0]} {key.split(':', 1)[1]} is not in nijatva-design")
    for key in sorted(set(want) & set(have)):
        if want[key] != have[key]:
            problems.append(f"{key.split(':', 1)[0]} {key.split(':', 1)[1]} differs: "
                            f"design {want[key]!r} vs app {have[key]!r}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--design-dir", type=Path, required=True, help="checkout of nijatva-design at the pinned ref")
    ap.add_argument("--write", action="store_true", help="copy design files over the app's copies")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    design: Path = args.design_dir.resolve()
    if not (design / "tokens" / "tokens.json").is_file():
        die(f"{design} does not look like nijatva-design (no tokens/tokens.json)")

    ref = lock_value("nijatva-design", "ref")
    if ref == "main" or not re.fullmatch(r"[0-9a-f]{40}", ref):
        die(f"nijatva-design ref in the lock file is {ref!r}; pin a 40-character commit, not a branch")
    icon_set = lock_value("nijatva-design", "icon-set")

    drifted: list[tuple[Path, str, str]] = []
    missing = 0

    for src, dst in pairs(design, icon_set):
        rel = dst.relative_to(ROOT)
        if not src.is_file():
            drifted.append((rel, "source missing in nijatva-design",
                            f"nijatva-design@{ref[:8]} has no {src.relative_to(design)}"))
            missing += 1
            continue
        if not dst.is_file():
            if args.write:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(norm(src.read_text()))
                continue
            drifted.append((rel, "missing in the app",
                            f"design has {src.relative_to(design)}; the app has no {rel}"))
            missing += 1
            continue
        if src.suffix == ".xml" and dst.name.startswith("nj_strings"):
            if args.write:
                dst.write_text(norm(src.read_text()))
                continue
            problems = compare_strings(src, dst)
            if problems:
                head = problems[0]
                more = f" (+{len(problems) - 1} more key problem(s))" if len(problems) > 1 else ""
                drifted.append((rel, head + more, "\n".join(problems)))
            continue
        want, have = norm(src.read_text()), norm(dst.read_text())
        if want == have:
            continue
        if args.write:
            dst.write_text(want)
            continue
        diff = list(difflib.unified_diff(have.splitlines(), want.splitlines(),
                                         fromfile=str(rel),
                                         tofile=f"nijatva-design@{ref[:8]}/{src.relative_to(design)}", n=1))
        drifted.append((rel, "content differs", "\n".join(diff[:20])))

    if args.write:
        print(f"check-design-sync: repaired {len(drifted)} file(s) from nijatva-design@{ref[:8]}")
        return 0

    if not drifted:
        if not args.quiet:
            print(f"design in sync with nijatva-design@{ref[:8]} "
                  f"(icon set: {icon_set}, {len(pairs(design, icon_set))} files)")
        return 0

    for rel, headline, detail in drifted:
        # A GitHub annotation, so the failure lands on the file in the PR view.
        print(f"::error file={rel},line=1::design drift in {rel}: {headline}")
        print(f"\n--- {rel}\n{detail}\n")

    print(f"check-design-sync: {len(drifted)} file(s) differ from nijatva-design@{ref[:8]}; "
          f"{missing} missing. Run: python3 tools/check-design-sync.py --design-dir .design --write",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
```

And the map it reads, `tools/design-map.json`:

```json
{
  "files": [
    ["generated/values/colors.xml", "app/src/main/res/values/colors.xml"],
    ["generated/values-night/colors.xml", "app/src/main/res/values-night/colors.xml"],
    ["generated/values/dimens.xml", "app/src/main/res/values/dimens.xml"],
    ["strings/common-en.xml", "app/src/main/res/values/nj_strings.xml"],
    ["strings/common-hi.xml", "app/src/main/res/values-hi/nj_strings.xml"],
    ["wording.md", "docs/WORDING.md"]
  ],
  "icon": [
    ["res/drawable/ic_launcher_background.xml", "app/src/main/res/drawable/ic_launcher_background.xml"],
    ["res/drawable/ic_launcher_foreground.xml", "app/src/main/res/drawable/ic_launcher_foreground.xml"],
    ["res/drawable/ic_launcher_monochrome.xml", "app/src/main/res/drawable/ic_launcher_monochrome.xml"],
    ["res/mipmap-anydpi-v26/ic_launcher.xml", "app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"],
    ["res/mipmap-anydpi-v26/ic_launcher_round.xml", "app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml"]
  ]
}
```

### 5.4 The lock file, with one field added

The prompt's §1.6 shape, plus `icon-set` — the sync check needs to know which of the 31 sets this app
owns:

```yaml
# docs/NIJATVA-SOURCES.lock.yml — generated by tools/pin-lock.py, never hand-edited
sources:
  nijatva-core:    { version: "1.0.0" }
  no-gms-check:    { version: "0.1.0" }
  nijatva-design:  { ref: "5563c0bfb1b8702868efc674ada5384302107081", icon-set: "clock" }
  nijatva-suite:   { ref: "b34a8d20f44565eaf932921f4830c2c9a948f45e" }
  nijatva-qa:      { ref: "b4318369c5bed5b378a3fb2b772e21f09fa06533" }
```

The refs above are real, resolved today **WEB-VERIFIED** — the same values the template would have
produced with `design_ref: main` on 25 November 2026. `tools/lock.py verify` fails when a ref is not
40 hex, when `.design`'s `HEAD` is not the locked ref, or when `artifact-name` in `build.yml` is not
`nijatva-<slug>-apk`.

### 5.5 The two guards beside it

`tools/check-policy.sh` is the P1 guard, and it is the script the whole binary rule reduces to. Run
against `nijatva-photo-editor` today it prints 22 violations — the unused AAR, 20 launcher PNGs, and
the missing wrapper checksum — and exits 1. **CODE-VERIFIED**

```bash
#!/usr/bin/env bash
# check-policy.sh - SECURITY-POLICY.md 2.2 for one repository.
#
#   binaries  : nothing from .aar .apk .jar .jks .keystore, except the Gradle wrapper
#   wrapper   : gradle-wrapper.jar is allowed only with a pinned distributionSha256Sum
#   raster    : no PNG/JPG in res/ - nijatva-design ships adaptive vectors only
#
# Exit 0 clean, 1 violation, 2 setup problem.
set -euo pipefail
if root=$(git rev-parse --show-toplevel 2>/dev/null); then
  cd "$root"
else
  cd "$(dirname "$0")/.."
fi

fail=0
note() { echo "::error file=$1::$2"; fail=1; }

mapfile -t files < <(git ls-files 2>/dev/null || find . -type f -not -path './.git/*' | sed 's|^\./||')

for f in "${files[@]}"; do
  case "$f" in
    gradle/wrapper/gradle-wrapper.jar) ;;
    *.aar|*.apk|*.jar|*.jks|*.keystore)
      note "$f" "binary in git; SECURITY-POLICY.md 2.2 bans it (only gradle/wrapper/gradle-wrapper.jar is allowed)" ;;
    *.png|*.jpg|*.jpeg)
      case "$f" in
        app/src/main/res/*) note "$f" "raster drawable in res/; nijatva-design ships adaptive-icon vectors, no densities" ;;
        docs/*|web/*) ;;   # website assets are not app resources
        *) note "$f" "raster image in the repository; keep art in nijatva-design" ;;
      esac ;;
  esac
done

if [[ -f gradle/wrapper/gradle-wrapper.properties ]]; then
  if ! grep -qE '^distributionSha256Sum=[0-9a-f]{64}$' gradle/wrapper/gradle-wrapper.properties; then
    note "gradle/wrapper/gradle-wrapper.properties" \
      "the wrapper exception requires a pinned distributionSha256Sum (64 hex); without it the jar can be swapped silently"
  fi
fi

if [[ $fail -eq 0 ]]; then
  echo "check-policy: clean ($(printf '%s\n' "${files[@]}" | wc -l | tr -d ' ') files)"
fi
exit $fail
```

`tools/check-permissions.py` closes correction 9. `policy/app-class-permissions.json` is generated from
`njqa.py`'s `ALLOWED` and `NEVER` tables by `tools/sync-policy.py`, so the build gate and the APK gate
read the same list. Against Photo Editor's manifest it passes as `media` and fails as `utility`, which
is the behaviour that makes a wrong `app_class` answer visible at generation time rather than at the
index:

```
$ python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class media
check-permissions: 3 permission(s), all inside the media allow-list            exit 0

$ python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class utility
::error file=…::permission: READ_MEDIA_IMAGES is not in the utility allow-list   exit 1
```

```python
#!/usr/bin/env python3
"""check-permissions.py - the app's manifest must stay inside its class allow-list.

njqa reports an allow-list violation as a warning; this makes it a failure at
build time, which is what SECURITY-POLICY.md 2.4 and audit line 3 ask for.

    python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class utility
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "policy" / "app-class-permissions.json"
ANDROID = "{http://schemas.android.com/apk/res/android}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--class", dest="app_class", required=True)
    ap.add_argument("--policy", type=Path, default=POLICY)
    args = ap.parse_args()

    policy = json.loads(args.policy.read_text())
    if args.app_class not in policy["allowed"]:
        print(f"check-permissions: unknown app class {args.app_class!r}; "
              f"expected one of {sorted(policy['allowed'])}", file=sys.stderr)
        return 2
    allowed = set(policy["allowed"][args.app_class])
    never = policy["never"]

    root = ET.parse(args.manifest).getroot()
    declared = []
    for el in root.findall("uses-permission") + root.findall("uses-permission-sdk-23"):
        name = el.get(f"{ANDROID}name")
        if name:
            declared.append((name, el.get(f"{ANDROID}maxSdkVersion")))

    problems = []
    for name, max_sdk in declared:
        short = name.rsplit(".", 1)[-1]
        if name in never:
            problems.append(f"{short} is banned for every app: {never[name]}")
        elif name not in allowed:
            problems.append(f"{short} is not in the {args.app_class} allow-list "
                            f"(SECURITY-POLICY.md 2.4 / njqa ALLOWED[{args.app_class!r}])")
        elif max_sdk is None and name.endswith(("READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE")):
            problems.append(f"{short} has no android:maxSdkVersion; "
                            f"it must be capped (READ<=32, WRITE<=28)")

    if args.app_class != "browser" and any(n == "android.permission.INTERNET" for n, _ in declared):
        problems.append("INTERNET is declared; only the browser class may hold it. "
                        "If this app genuinely needs the network, its class is wrong.")

    if problems:
        for p in problems:
            print(f"::error file={args.manifest}::permission: {p}")
        print(f"check-permissions: {len(problems)} problem(s) for class {args.app_class}", file=sys.stderr)
        return 1

    print(f"check-permissions: {len(declared)} permission(s), all inside the {args.app_class} allow-list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

`policy/app-class-permissions.json` starts like this (generated, not typed):

```json
{
  "$comment": "Generated by nijatva-templates/tools/sync-policy.py from nijatva-qa/njqa.py ALLOWED+NEVER at nijatva-qa@b4318369c5bed5b378a3fb2b772e21f09fa06533. Do not hand-edit.",
  "minTargetSdk": 34,
  "never": {
    "android.permission.ACCESS_COARSE_LOCATION": "no location in this suite",
    "android.permission.ACCESS_FINE_LOCATION": "no location in this suite; manual city entry instead",
    "android.permission.MANAGE_EXTERNAL_STORAGE": "banned: use SAF or the Photo Picker",
    "android.permission.REQUEST_INSTALL_PACKAGES": "allowed only for the store client",
    "android.permission.SYSTEM_ALERT_WINDOW": "banned: overlay permission"
  },
  "allowed": { "browser": ["android.permission.ACCESS_NETWORK_STATE", "…"], "media": ["…"], "…": [] }
}
```

One contradiction to settle in P3, not in the template: `SECURITY-POLICY.md` §2.4 says the utility class
gets "Storage via SAF only", while `njqa.py`'s `ALLOWED["utility"]` grants `READ_EXTERNAL_STORAGE` and
`WRITE_EXTERNAL_STORAGE`. **CODE-VERIFIED** The template follows njqa, because njqa is the thing that
runs — and names the discrepancy in `docs/OWNERSHIP.md` so it is a decision someone makes, not a
difference nobody sees.

---

## 6. The `java-view` variant

One repo, two variants, and the split is deliberately small. Everything that a policy gate reads is
shared; only what a screen is made of differs.

`copier.yml` excludes the unselected directory, and `tools/flatten-variant.py` moves the surviving
files from `template/<variant>/…` up to the repository root and deletes the empty variant directories.
It is idempotent, so `copier update` can run it again. The alternative — leaving
`compose/app/src/…` in the generated repo — would leave a stray directory in every app forever.

### 6.1 Files that differ — nine

| Path in the generated app | `compose` | `java-view` |
|---|---|---|
| `app/src/main/kotlin/<pkg>/MainActivity.kt` | ✔ Compose `setContent { … }` | — |
| `app/src/main/kotlin/<pkg>/ui/Theme.kt` | ✔ Material3 `ColorScheme` built from the `nj_` colours | — |
| `app/src/main/kotlin/<pkg>/ui/PrivacyBanner.kt` | ✔ a `@Composable` | — |
| `app/src/main/java/<pkg>/MainActivity.java` | — | ✔ `setContentView(R.layout.activity_main)` |
| `app/src/main/java/<pkg>/ui/Theme.java` | — | ✔ reads `R.color.nj_*`, no Material3 |
| `app/src/main/java/<pkg>/ui/PrivacyBanner.java` | — | ✔ a `LinearLayout` built in code |
| `app/src/main/res/layout/activity_main.xml` | — | ✔ the one layout |
| `app/build.gradle.kts` | compose plugin, `buildFeatures { compose = true }`, BOM, `activity-compose`, `material3` | no compose plugin, `appcompat` + `material`, `buildFeatures` untouched |
| `app/src/main/res/values/themes.xml` | a thin `Theme.Nijatva` shell, as Photo Editor has | the real theme the layout inherits |

That last row is why `themes.xml` is shared-but-different rather than duplicated: the app must declare
`android:theme="@style/Theme.Nijatva"` in the manifest either way, and both variants point the same
string at a `parent` of their own. The reference uses `android:Theme.Material.NoActionBar`, not
AppCompat — **CODE-VERIFIED** — so the java-view variant's theme can match it without pulling in
AppCompat for the theme alone.

The two `build.gradle.kts` differences are **four lines inside one shared Jinja file**, not a separate
Gradle file. Merging two Gradle files in a shell script is how templates break; a conditional in the
file is how they don't:

```kotlin
{% if ui_framework == 'compose' %}
    id("org.jetbrains.kotlin.plugin.compose")
{% endif %}
…
{% if ui_framework == 'compose' %}
    buildFeatures { compose = true }
{% else %}
    buildFeatures { viewBinding = true }
{% endif %}
…
dependencies {
    implementation("com.nijatva:signature:1.0.0")
{% if ui_framework == 'compose' %}
    implementation(platform("androidx.compose:compose-bom:2024.10.01"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.9.3")
{% else %}
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
{% endif %}
}
```

### 6.2 What stays shared — everything a gate reads

- `build.yml` and `verify-indexed.yml` — identical, because `app-class`, `artifact-name` and the njqa
  inputs do not depend on the UI framework.
- `AndroidManifest.xml` — identical: the activity is `.MainActivity` in both, and the signature
  library's manifest merge supplies its own activities and `<queries>`. **CODE-VERIFIED**
  (`USAGE.md`: "the two activities and the family `<queries>` are declared in the **library** manifest,
  so the app's own `AndroidManifest.xml` is untouched".)
- `settings.gradle.kts`, `gradle.properties`, the wrapper and its checksum, `proguard-rules.pro`.
- Every `tools/*` script, `docs/*` (lock, wording, ownership, checklist), `policy/*`.
- All of `res/values/{colors,dimens,nj_strings}.xml`, `values-night/colors.xml`,
  `values-hi/nj_strings.xml`, the three launcher drawables and the two `mipmap-anydpi-v26` files.
- The privacy banner's **strings** — `privacy_note`, `privacy_saf_state`, `privacy_internet_held` — so
  the two variants say the same thing about the same facts. Only the widget differs.

That is the point of the split: the Compose and Java variants of a generated app are the same app
against the same gates, and `diff -r` on two generated repos should show nine paths.

---

## 7. Taking a template update without breaking the app

The mechanism is Copier's three-way merge. The design work is deciding which files may be merged and
which may never be touched. **DOC-ONLY** for Copier's behaviour; **UNVERIFIED** for the CI job sketch.

### 7.1 The contract

`docs/OWNERSHIP.md`, generated into every app, is the contract — and `copier.yml`'s
`_skip_if_exists` is the same list in machine-readable form:

| Owner | Paths | On `copier update` |
|---|---|---|
| **Template** | `.github/workflows/`, `tools/`, `policy/`, `docs/NIJATVA-SOURCES.lock.yml`, `docs/WORDING.md`, `docs/RELEASE-CHECKLIST.md`, `res/values/{colors,dimens,nj_strings}.xml`, `values-night/colors.xml`, `values-hi/nj_strings.xml`, launcher drawables, `gradle/wrapper/*`, `settings.gradle.kts`, `gradle.properties`, `proguard-rules.pro` | overwritten (or merged); **never hand-edit these** |
| **Shared** | `build.gradle.kts`, `app/build.gradle.kts`, `AndroidManifest.xml`, `build.yml` | merged; a conflict here is expected and normal |
| **App** | `app/src/main/{java,kotlin}/**`, `res/layout/**`, `res/values/strings.xml`, `docs/DECISIONS.md`, `README.md` | **never touched** — `_skip_if_exists` |

### 7.2 The loop

```bash
cd nijatva-clock
git status                       # must be clean; Copier refuses otherwise
copier update --vcs-ref v1.1.0   # 3-way merge against the version recorded in .copier-answers.yml
git diff                         # read it before you commit anything
./gradlew :app:check             # the merged tree must still pass
bash tools/check-policy.sh && python3 tools/check-permissions.py \
  --manifest app/src/main/AndroidManifest.xml --class utility
git commit -am "chore: nijatva-templates v1.1.0"
```

Four things make that loop survivable, and none of them is Copier:

1. **`.copier-answers.yml` is committed and is the only place per-app settings live.** The cert pin, the
   app class, the icon set and the three refs are answers, so a `copier update` re-renders `build.yml`
   and the lock file with the app's values rather than the template's defaults. Change a value with
   `copier update --data signing_cert_sha256=<hex>`, not by editing `build.yml`.
2. **App code never lives in a template-owned path.** `res/values/strings.xml` (app words) is separate
   from `res/values/nj_strings.xml` (design words) for exactly this reason. Photo Editor's single merged
   `strings.xml` would conflict on every design change. **CODE-VERIFIED**
3. **The design files are compared, not merged.** `check-design-sync.py` runs in CI, so if a merge takes
   the template's `colors.xml` and the app had hand-edited it, the build says so in one line with the
   diff, and `--write` repairs it. A merge conflict in a generated XML file is otherwise unreadable.
4. **`docs/DECISIONS.md` is where a deliberate deviation goes.** If an app must change a template-owned
   file (say, a permission the allow-list needs), the change is recorded there with the reason, and the
   next `copier update` conflict is a known cost rather than a surprise.

### 7.3 When the merge conflicts

Conflicts are marked inline (`<<<<<<<`). Three outcomes, in order of preference:

- **Shared file, both sides moved:** keep the app's intent and the template's structure. `build.yml` is
  the usual case — the template changed a step, the app added one.
- **Template-owned file:** take the template's version (`git checkout --theirs`), then re-run
  `check-design-sync.py --write` if it was a design file.
- **Answers changed shape:** that is what `_migrations` is for. A version that renames a question ships
  a migration command; the app never sees the rename.

`copier recopy --vcs-ref v1.1.0` is the escape hatch: it re-renders from scratch and honours
`_skip_if_exists`, so the app's code survives while every template file is reset. Use it when the
history is too tangled to merge — never as the routine path.

### 7.4 Drift, without asking anyone

The template repo ships the job that makes updates happen instead of being planned:

```yaml
# nijatva-templates/.github/workflows/drift.yml  (idea, not yet written — UNVERIFIED)
# For each app repo: clone, `copier update --vcs-ref <latest tag> --defaults`,
# and open a PR if the tree changed and `./gradlew :app:check` still passes.
```

It is a sketch because it needs a token with write access to 27 repositories, which is a decision about
trust, not about YAML. Until then the rule is the honest one: **the template does not sync anything;
somebody runs `copier update`.** That is also what §4 of the prompt's own "what the template does not
guarantee" says.

---

## 8. What the template must not do, and what a human still owns

### 8.1 Must not

| Must not | Why | Enforced by |
|---|---|---|
| Create, generate or commit a keystore | A key in git is a leaked key (SECURITY-POLICY 2.2, 4) | `check-policy.sh` |
| Sign with a debug key and call it a release | "Do not describe debug-signed APKs as releases" (SECURITY-POLICY 5) | the `assembleRelease` gate + `verify-signing.sh` |
| Put a fingerprint in as a placeholder | A wrong pin fails at the index, months later | `signing_cert_sha256` defaults empty; `verify-signing.sh` fails closed |
| Update `APP-REGISTRY.json`, `index-v1.json` or `apps.json` | Manual reviewed PR (prompt §1.1, RELEASE-POLICY 6) | the template has no such file and no write path |
| Ship an AAR, an APK, or a density PNG | The reference app's 21 violations are exactly this | `check-policy.sh` |
| Add a banned group, or an allow-list entry "for now" | SECURITY-POLICY 4: find another library | `checkNoGms` + `policy/banned-groups.json` |
| Use `includeBuild` for the plugin | Works locally, fails in CI — the reason P2 exists | the plugin resolves from `pluginManagement`, nothing else |
| Set `isMinifyEnabled = false` | RELEASE-POLICY 3.3 | `verify-build-config.sh` |
| Run `strict-index: true` on a commit | §4.3 | the input is `false` in `build.yml`, and `lock.py verify` asserts it |
| Pin an action by major version | Prompt §1.7, and every upstream workflow does it wrong today | `check-action-pins.py` |
| Call a generated app good | It starts correct; "good" is the app's work | nothing — it is a claim, not a check |

### 8.2 A human still owns, after generation

1. **The keystore** — custody, two offline backups, and the §4 fingerprint record. The template never
   sees it. (RELEASE-POLICY 4: "the single most expensive mistake available in this project".)
2. **The P3 decision** — one key or two, in writing, in `RELEASE-POLICY.md` §4.
3. **The registry PR** — `nijatva-suite/docs/APP-REGISTRY.json`, reviewed like any other code.
4. **The index** — regenerating `index-v1.json` from the release asset, and the first `strict-index`
   pass (`verify-indexed.yml` reports it; a person acts on it).
5. **The device test** — install from the index URL, then update over the previous version without
   uninstalling. That is what "Done" means and no runner can do it.
6. **The icon** — the design set is chosen, not drawn. New art is a `nijatva-design` PR with
   `check_icons.py` passing.
7. **The permission justification** — the store listing states each permission and why. The build can
   prove a permission is allowed; it cannot prove it is justified.
8. **The R8 keep rules** — minify is on, so a missing keep rule is a runtime crash. `proguard-rules.pro`
   starts from what the signature kit and Compose need; only a run proves the rest.
9. **The release note** — changes, permission delta, minSdk (RELEASE-POLICY 5).
10. **The Developer card** — the app appears on `SignatureDevInfo` only after a `nijatva-core` release
    (correction 7). A person files that.

---

## 9. Capability questions

Four lines each: verdict · what is needed · risk · next step.

**1. Can CI prove the built APK's certificate matches the pinned fingerprint?**
YES · `apksigner verify --print-certs` on `app/build/outputs/apk/release/*.apk`, compared to
`PINNED_CERT_SHA256` in `build.yml` (the value comes from the answer, so it has one source) · a pin that
is never compared is decoration — the failure it hides is a split identity at the index · ship
`tools/verify-signing.sh` in v1.0.0 and make it fail closed when the pin is empty.

**2. Can a generated app be indexed without a human?**
NO · `nijatva-suite/docs/APP-REGISTRY.json` → `apps.json` → `index-v1.json` is a reviewed PR plus a
regeneration, and RELEASE-POLICY 6 has eight refusal conditions · an auto-registered app would let a
build publish itself into the suite's trust root, and a bad `sig` entry is unrevivable without a
migration build · keep it manual, and have the template's README say so on line one.

**3. Can `strict-index: true` run on every commit?**
NO · `njqa.py` compares `versionCode`, `sha256` and `sig` against an index that only holds released
artefacts, and `assembleRelease` is not bit-reproducible · every PR fails with "versionCode N not in
the index", which trains people to ignore the job · `false` in `build.yml`, `true` in
`verify-indexed.yml` against the published APK (§4.3).

**4. Does a generated app appear on the Developer card?**
PARTIAL · the app is in `nijatva-suite/docs/APP-REGISTRY.json` after the registry PR, but the card reads
`SignatureDevInfo.java`, generated inside `nijatva-core` from `tools/apps.json` · until a
`nijatva-core` release, a brand-new app shows a Developer card that does not list itself — and today
that card says "22 repositories on github.com/**vasudev-work**" while the org has 27 · declare
`nijatva-core` in the lock file, name the step in the checklist, and fix the owner string in
`tools/apps.json`.

**5. Can design drift be caught without network access?**
YES · `check-design-sync.py` makes no network call; CI checks out `nijatva-design` at the pinned `ref`
and passes `--design-dir` · the only network is the checkout itself, so an air-gapped run needs a local
clone — a fair cost for a deterministic comparison · keep `--design-dir` required and never let the
script fetch a branch.

**6. Robolectric and Compose tests in the template?**
NO · a freshly generated app has no logic to test; Robolectric adds a second Gradle configuration and a
JVM test suite that costs minutes on every run · I could not measure the delta here — there is no JDK or
Android SDK in this environment, so any number I gave would be invented · measure on
`nijatva-photo-editor` first (`check` with and without, cold and warm cache), then decide for v1.1.0;
the template ships one plain JVM unit test today so `check` is never empty.

**7. Can the template guarantee the app installs and updates on a real phone?**
NO · it needs a device, a previous version and the index URL · that is the one guarantee "Done" rests on
(RELEASE-POLICY 1) and no CI runner provides it · keep it as the last unchecked box in
`docs/RELEASE-CHECKLIST.md`, and never let a green build be read as "done".

---

## 10. Seven recommendations, ranked

Each names the file it touches and the test that proves it.

**1. Land P1–P5 before tagging `nijatva-templates v1.0.0`.**
Files: `nijatva-suite/docs/SECURITY-POLICY.md`, `nijatva-suite/tools/index-policy.json`,
`no-gms-check/.github/workflows/publish.yml` (+ `gradle` instead of `./gradlew`),
`nijatva-suite/docs/RELEASE-POLICY.md` §4, `nijatva-design/.github/workflows/validate.yml`.
Test: `bash tools/check-policy.sh` prints `check-policy: clean` in `nijatva-photo-editor`, and a scratch
project resolves `in.nijatva.no-gms-check:0.1.0`. Without this the template's first commit fails the
policy the template exists to enforce.

**2. Generate `isMinifyEnabled = true`, with a real `proguard-rules.pro`.**
File: `template/app/build.gradle.kts.jinja`, `template/app/proguard-rules.pro`.
Test: `tools/verify-build-config.sh` reads the built APK's manifest and fails when `minify` is off or an
`applicationIdSuffix` survives; RELEASE-POLICY 3.3 already requires it, and the reference app's `false`
is the violation, not the baseline.

**3. Keep the design strings in `res/values/nj_strings.xml`, never merged into `strings.xml`.**
File: `template/app/src/main/res/values/nj_strings.xml`, `tools/design-map.json`.
Test: `check-design-sync.py` reports 11 files in sync on a fresh render, and a `copier update` that
changes a design string produces zero conflicts in `strings.xml`.

**4. Make the permission allow-list a build failure, not an njqa warning.**
Files: `tools/check-permissions.py`, `policy/app-class-permissions.json`.
Test: it exits 0 on `nijatva-photo-editor`'s manifest as `media` and 1 as `utility` (verified today), and
it exits 1 on `com.nijatva.dialer`'s indexed permission set, which contains `SYSTEM_ALERT_WINDOW` —
a `NEVER` permission that no gate currently blocks.

**5. Pin every `uses:` to a 40-character SHA — in the template and in the four upstream workflows.**
Files: `pins/actions.lock.yml`, `template/.github/workflows/*.yml.jinja`,
`nijatva-qa/.github/workflows/njqa.yml`, `nijatva-design/.github/workflows/validate.yml`,
`no-gms-check/.github/workflows/{build,publish}.yml`.
Test: `tools/check-action-pins.py .github/workflows` exits 1 on today's `njqa.yml` and 0 after the fix;
`tools/update-action-pins.py` is the only thing allowed to write the lock.

**6. Add `verify-indexed.yml` so the strict check runs on the artefact that deserves it.**
File: `template/.github/workflows/verify-indexed.yml.jinja`.
Test: it fails against a released APK whose `versionCode` is absent from `index-v1.json` and passes after
the index regeneration — the check `strict-index: false` was leaving to nobody.

**7. Declare the sixth dependency, and fix the Developer card's owner string.**
Files: `docs/NIJATVA-SOURCES.lock.yml` (already carries `nijatva-core`), `docs/OWNERSHIP.md`,
`nijatva-core/tools/apps.json`.
Test: `tools/lock.py verify` knows all five sources, and `docs/OWNERSHIP.md` names the
`APP-REGISTRY → apps.json → SignatureDevInfo → core release` chain as a human step. Today that chain
says 22 repositories on `github.com/vasudev-work` while the org has 27.

---

## 11. Traps — each answer starts with no

**11. "Keystore template me daal do, taaki signing out of the box chale."**
Nahi. A keystore in a template is a leaked key in 27 repositories; `KEYSTORE_BASE64` is the only path,
and `check-policy.sh` blocks the file. Out-of-the-box signing is a *secret*, not a file.

**12. "AAR copy kar lo, GitHub Packages setup se bach jayenge."**
Nahi. Photo Editor already commits that AAR **and** resolves the maven coordinate — the file is dead
weight that fails its own policy. An AAR has no version, no licence trail and no way to receive a fix.

**13. "Debug build hi kaafi hai, signing baad me."**
Nahi. A debug-signed APK can never be updated over without an uninstall, because Android will not accept
a different signer for the same package (RELEASE-POLICY 4, 6). "Later" is a reinstall for every user.

**14. "Ek hi template Compose, Java aur React Native — teeno ke liye."**
Nahi. Two variants, one repo; React Native is the Vault exception and Vault is its own repository. A
template that renders three stacks renders none of them correctly.

**15. "`.jar` ban hai, to Gradle wrapper bhi hata do."**
Nahi. Then nothing builds at all — the wrapper is a build tool, and Gradle's own guidance is to commit
it. Named exception, plus `distributionSha256Sum` so it cannot be swapped silently.

**16. "Har commit pe `strict-index: true` chala do."**
Nahi. The index holds released artefacts only, and `assembleRelease` is not reproducible, so every PR
would fail on `versionCode not in the index`. Strict belongs to the published APK (§4.3).

**17. "Template registry me app khud register kar de."**
Nahi. The registry is the suite's trust root, changed by a reviewed PR; a generator with write access to
it can publish an app nobody read. The template writes no file outside its own repository.

**18. "`isMinifyEnabled = false` default rakh do, baad me dekhenge."**
Nahi. RELEASE-POLICY 3.3 says a release **must** be minified, so `false` is a policy violation in the
default — and R8 problems found at the first release are found when a rollback is expensive.

Four more the repositories suggested:

**19. "`com.nijatva.dialer` passes, so its permission set is the bar."**
Nahi. It requests `SYSTEM_ALERT_WINDOW`, which `njqa.py` lists in `NEVER`; the app would fail njqa today.
Indexed is not the same as passing (correction 10).

**20. "Two certs, so put one org-wide variable in the template."**
Nahi. The index pins `sig` per app; one variable would fail every app that did not use that key, and the
failure lands at the index, not at the build.

**21. "Pin by major version — `@v4` is the same thing."**
Nahi. A tag can be moved; a SHA cannot. Today every upstream workflow pins by major, which is why the
rule needs a checker (`check-action-pins.py`), not a convention.

**22. "The template can run the index job too."**
Nahi. It would need write access to `nijatva-suite` and the authority to publish. The template's job ends
at a signed APK attached to a tag; everything after that is a reviewed human step.

---

## 12. Verification log

Everything above was checked against these commits on 25 November 2026. Re-run any line with
`git clone --depth 1 https://github.com/nijatva/<repo>.git`.

| Repository | Commit | What I checked |
|---|---|---|
| `nijatva-core` | `546a1be4e4d046ee0951ad800dec7dc4e5e61d26` | `com.nijatva:signature:1.0.0`; `Signature.appearance/developer`; `SignatureTheme.accent/isDark`; library manifest declares the activities + `<queries>`; `publish.yml` publishes on a release tag; `SignatureDevInfo` generated from `tools/apps.json` (owner `vasudev-work`, 22 repos) |
| `nijatva-design` | `5563c0bfb1b8702868efc674ada5384302107081` | 31 icon sets × 6 files; 40 strings + 1 plurals per language; `generated/values/*` with 12 colours and 12 dimens; `validate.yml` differs from the zip's version by exactly the `.jar` step; `check_strings.py` prints `en=40, hi=40 clean` |
| `nijatva-suite` | `b34a8d20f44565eaf932921f4830c2c9a948f45e` | `tools/index-policy.json` `extraBannedDex` empty; `index-v1.json` 4 packages, two `sig` values, Photo Editor 1.6.0/7/targetSdk 35; `SECURITY-POLICY.md` §2.2/§2.4 and the stale password note; `RELEASE-POLICY.md` §2/§3.3/§4/§5/§6; `APP-REGISTRY.json` 32 entries |
| `no-gms-check` | `28b0a9d3826aa6ce95966b7411b70a4e3f202f0d` | plugin id/group/version/class; `checkNoGms` wired to `check`; extension `noGmsCheck` with `bannedGroups`/`allowlist`/`allowedProjectDependencies`/`failOnViolation`; **no** publishing block and **no** `gradlew` |
| `nijatva-qa` | `b4318369c5bed5b378a3fb2b772e21f09fa06533` | `njqa.yml` inputs exactly `app-class`, `artifact-name`, `apk-glob`, `index-url`, `strict-index`; `permissions: contents: read`; `njqa.py` `ALLOWED`/`NEVER`/`BANNED_GROUPS` (10 groups, incl. `io/sentry`), `MIN_TARGET_SDK = 34`, allow-list violations are warnings, `against_index()` compares hash/sig/minSdk |
| `nijatva-photo-editor` | `e400acf5b7016f84b79ae9baaf3c0d28d9d5617b` | AGP 8.7.2 / Kotlin 2.0.21 / JDK 17 / compileSdk 35 / minSdk 26 / targetSdk 35; `isMinifyEnabled = false`; wrapper without `distributionSha256Sum`; committed AAR + 20 launcher PNGs; `build.yml` with no release job, no `apksigner`, `@v4`/`@v5` pins, debug fallback; 165 `<string>` lines of which 42 carry `nj_` |

Commands used, so the same numbers come back:

```bash
DESIGN=.design      # a checkout of nijatva-design at the locked ref
bash tools/check-policy.sh                 # in nijatva-photo-editor -> 22 violations, exit 1
python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class media    # exit 0
python3 tools/check-permissions.py --manifest app/src/main/AndroidManifest.xml --class utility  # exit 1
python3 tools/check-design-sync.py --design-dir "$DESIGN"           # 11 files, exit 0 on a clean render
gh api repos/actions/checkout/releases/latest --jq .tag_name        # v7.0.1 -> 3d3c42e5…
```

**WEB-VERIFIED** — action tags resolved to commits today: `actions/checkout` v7.0.1 `3d3c42e5…`,
`actions/setup-java` v6.3.0 `d1374f8a…`, `actions/setup-python` v7.1.0 `6d4fd22b…`,
`actions/upload-artifact` v7.0.2 `cf430e03…`, `actions/download-artifact` v8.0.2 `9000827c…`,
`gradle/actions` v6.4.1 `8da46b53…`. Every workflow in the org today pins by major version instead.

### What this answer does not know

- **Whether `com.nijatva:signature:1.0.0` and the plugin marker are actually published.** Listing
  organisation packages needs `read:packages`, which this session does not have (`403`). `publish.yml`
  exists in both repos; whether a tag was ever pushed is the open question, and P2 covers the plugin.
- **Whether `androguard` returns a certificate for a v3-only-signed APK.** `njqa.py` falls back to a
  `META-INF/*.RSA` check and reports "APK may be unsigned" as a **problem**; with `minSdk 26`, `apksigner`
  may omit the v1 block. **UNVERIFIED** — worth one test APK before trusting that message.
- **How much CI time Robolectric would add.** No JDK or Android SDK here, so no measurement (§9.6).
- **Whether `check-design-sync.py`'s `--write` should be the default on a `copier update`.** Today it is
  a separate, deliberate command; a post-update task could run it, which is convenient and also a
  silent overwrite of anything hand-edited. Left out on purpose.

*Design only. Nothing here built an APK — there is no JDK or Android SDK in this environment, and the
prompt's §4 says so first.*
