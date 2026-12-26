# RemoveMacAI Repository Guide

Use `pisct:coordination` for delivery coordination and the smallest focused
`pisct:<skill>` for focused work. Follow user instructions and repository policy.
This guide supplies current repository facts; it does not grant mutation,
installation, commit, publication, or cross-repository authority.

## Repository Identity And Ownership

`RemoveMacAI` owns one Swift program for macOS that is both an app and the
`removemacai` command. It turns off Apple Intelligence, changes privacy and
interface settings, and cleans up storage. It is a modified copy of
`omlahore/RemoveMacAI`, which releases separately. Work there needs separate
authority.

| Fact | Authoritative source |
| --- | --- |
| Targets, language version, and minimum macOS | `Package.swift` |
| Released version | `version` in `Sources/removemacai/Commands.swift` |
| Commands and options | `Sources/removemacai/main.swift` |
| Settings and what each one changes | `Sources/removemacai/Tweaks.swift` |
| Apple Intelligence features and model sets | `Sources/removemacai/Catalog.swift` |
| Undo history | `Sources/removemacai/Engine.swift` |
| Background tasks | `Sources/removemacai/Maintenance.swift` |
| Apple asset service bridge | `Sources/UAF/` |
| Translations | `Localization/` |
| App bundle contents | `tools/build-app.sh` |
| Release contents and publication | `tools/release.py` |
| License and origin | `LICENSE`, `THIRD-PARTY-NOTICES.md` |

## Product Boundary

Every feature works without a license key. The program shows each change before
it applies it, and records the previous value first so Undo can restore it.
Storage clean-up moves files to the Trash; simulators and snapshots are the
documented exceptions. System Integrity Protection stays on.

`selftest` uses temporary folders and stand-ins. The commands `off`, `on`,
`apply`, `undo`, `revert`, `clean`, `background`, and `maintenance` with `on` or
`off` change the Mac they run on. Use `--dry-run` or `selftest` for checks.

## Backward Compatibility

`journal.json` and installed profiles from earlier versions stay readable, so
that Undo and `revert` still work. The profile and launch agent identifiers stay
the same for this reason. Command names, `maintenance.json`, and launch agent
arguments have no compatibility obligation.

## Administration

The tracker is GitHub issues in `bj-data-eng/RemoveMacAI`.

| Dimension | Labels |
| --- | --- |
| Review | `review-clean` records accepted required review for the issue's scope. |
| Scope | `not-planned` marks work considered and excluded from the product. |
| Priority | At most one of `P0`, `P1`, `P2`, `P3`, highest to lowest. |
| Kind | `requirement` and `source question`, alongside GitHub's default labels. |

Pull requests land by the `pisct:pull-requests` convention without differences.
The "default branch" ruleset requires the four checks of
`.github/workflows/pr-hygiene.yml`. `.github/hygiene/banned` lists the words that
those checks reject.

Keep drafts and captured output in the ignored `tmp/` folder.

## Generated Artifacts

`.build/` and `dist/` are generated and Git-ignored. The app pictures in
`docs/screens/` come from a debug build with `REMOVEMACAI_SNAPSHOTS`, as
`CONTRIBUTING.md` describes.

## Command Inventory

```sh
swift build -c release --arch arm64 -Xswiftc -warnings-as-errors
"$(swift build -c release --arch arm64 --show-bin-path)/removemacai" selftest
tools/build-app.sh
python3 -B tools/test-install.py
python3 -B tools/test-release.py
python3 -B tools/check-localization.py de
```

`tools/test-install.py` needs the bundle from `tools/build-app.sh`. Run
`tools/check-localization.py` for each language in `Localization/`. The CI and
Release workflows start by hand. `CONTRIBUTING.md` has the release procedure.
