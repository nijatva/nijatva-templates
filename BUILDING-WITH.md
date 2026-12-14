# Starting a new app with nijatva-templates

This repository is the **project template**. A new app starts here, so it is born consistent instead
of being made consistent later.

## Making a new app

```bash
pip install copier
copier copy gh:nijatva/nijatva-templates ./nijatva-myapp
```

Answer the questions: app slug, class, the certificate SHA-256, the Gradle distribution SHA-256.

The `signing_cert_sha256` question is the one people skip. Without it the app builds but `release`
refuses to publish — by design, because an unpinned app can be replaced by anything.

## What the template gives you

```
.github/workflows/build.yml     policy, build and sign, njqa, publish
.github/workflows/verify-indexed.yml
app/lint.xml                    the shared lint config
app/proguard-rules.pro          minify rules, already correct
policy/app-class-permissions.json
tools/check-permissions.py
tools/verify-build-config.sh
tools/verify-signing.sh
```

Plus a working screen, the privacy banner, and Hindi strings.

## The ten traps it already handles

Every one of these has broken a build in this suite:

```
1. package `in`.nijatva.x      in is a Kotlin keyword, backticks required
2. unclosed plugins { }        brace count stays balanced, the file still fails
3. missing defaultConfig { }   same
4. proguard-rules.pro as plain jinja    renderer only processes .jinja
5. .github never copied        cp -r source/* skips dotfiles
6. colour literals             tokens only
7. aapt2 quotes                targetSdkVersion:'35'
8. ?attr/ in a vector          needs the library that defines it
9. private const val           unreadable from an extension outside the object
10. remember vs rememberSaveable   rotation
```

`tools/check-generated-app.py` checks the first five on a generated app before it is pushed.

## The rule

**Never hand-edit a generated app to fix a template bug.** Fix the template, regenerate. A fix that
lives in one app is a fix the next app will not have.
