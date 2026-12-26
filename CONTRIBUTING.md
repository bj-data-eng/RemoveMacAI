# Contributing

Build and run the self-test, which needs no Xcode project and touches nothing on the system:

```sh
swift build -c release
"$(swift build -c release --show-bin-path)/removemacai" selftest
```

Build the app with `tools/build-app.sh`, which puts `RemoveMacAI.app` in `.build`. A debug build can render every page to PNG without screen-recording permission:

```sh
swift build && REMOVEMACAI_SNAPSHOTS=/tmp/shots .build/debug/removemacai app
```

A new tweak goes in `Sources/removemacai/Tweaks.swift`. Check that macOS still reads its key before adding it, and say how you checked.

Translations live in `Localization/<language>.lproj`: `Localizable.strings` keyed by the English text in the code, and `Localizable.stringsdict` for counts. `tools/build-app.sh` copies them into the app. `tools/check-localization.py <language>` lists window text that has no translation yet; run it after changing any text the app shows.

Good first issues: please take one at a time so more people get a turn. Once your PR is merged you're welcome to pick up another.

Every change RemoveMacAI makes is shown before it happens and can be undone, and a new tweak has to keep that. A tweak that can break something people rely on stays out of the presets.

Keep one change per pull request, and say which macOS version and build you tested on. For a bug, the output of `removemacai status` and `sw_vers` helps most.

## Checks and releases

Pull requests run the text checks in `.github/workflows/pr-hygiene.yml`. The build checks run when you start them: open Actions, select CI, and choose Run workflow. These commands run the same checks on your Mac:

```sh
swift build -c release --arch arm64 -Xswiftc -warnings-as-errors
"$(swift build -c release --arch arm64 --show-bin-path)/removemacai" selftest
tools/build-app.sh
python3 -B tools/test-install.py
python3 -B tools/test-release.py
```

With Command Line Tools alone, the macOS 27 SDK has no SwiftUI macros. Install Xcode, or set `SDKROOT` to a macOS 26 SDK.

To publish a release:

1. In a pull request, set the new version in `Sources/removemacai/Commands.swift`. Add a section with the same number at the top of `CHANGELOG.md`. The release notes use that section.
2. Merge the pull request.
3. Open Actions and select Release. Choose Run workflow on `main`.

The workflow reads the version from the merged commit, builds and tests the app, and uploads the packages to a draft. It downloads the draft again and compares the checksums. Then it makes the release public with the tag `v` and the version. If that version is already released, the workflow stops before the build. If a run stops after it creates the draft, start Release again from the same commit.
