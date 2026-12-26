#!/usr/bin/env python3
"""Checks, packages and publishes a release of the committed version.

  tools/release.py preflight                       print the version main would release
  tools/release.py package --output DIR            package .build/entgeist.app
  tools/release.py publish --artifacts DIR --version X.Y.Z

The version is the one in Sources/entgeist/Commands.swift. The Release
workflow runs all three. preflight and publish need a clean checkout of the
commit that main points at.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "bj-data-eng/entgeist"
VERSION_FILE = "Sources/entgeist/Commands.swift"
CLI = "entgeist-darwin-arm64.tar.gz"
APP = "entgeist.zip"
ASSETS = [CLI, CLI + ".sha256", APP, APP + ".sha256"]


class ReleaseError(Exception):
    pass


def attempt(*arguments):
    return subprocess.run(arguments, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)


def run(*arguments):
    result = attempt(*arguments)
    if result.returncode:
        raise ReleaseError(f"{' '.join(arguments[:3])} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def committed_version():
    found = re.findall(r'^let version = "(.*)"$', run("git", "show", f"HEAD:{VERSION_FILE}"), re.M)
    if len(found) != 1 or not re.fullmatch(r"(0|[1-9]\d*)(\.(0|[1-9]\d*)){2}", found[0]):
        raise ReleaseError(f"{VERSION_FILE} must set one version such as 1.2.3")
    return found[0]


def remote_commit(reference):
    """The commit a branch or tag on GitHub points at, or None."""
    rows = [row.split() for row in run("git", "ls-remote", "origin", reference, reference + "^{}").splitlines()]
    found = {name: commit for commit, name in rows}
    return found.get(reference + "^{}", found.get(reference))


def require_main():
    if run("git", "status", "--porcelain", "--untracked-files=all"):
        raise ReleaseError("the checkout has uncommitted changes")
    head = run("git", "rev-parse", "HEAD")
    if remote_commit("refs/heads/main") != head:
        raise ReleaseError("this commit is not the current main")
    return head


def preflight():
    head, version = require_main(), committed_version()
    tagged = remote_commit(f"refs/tags/v{version}")
    if tagged not in (None, head):
        raise ReleaseError(f"v{version} is the tag of another commit. Set a new version in {VERSION_FILE}")
    release = view(f"v{version}")
    if release and not release["isDraft"]:
        raise ReleaseError(f"v{version} is already released. Set a new version in {VERSION_FILE}")
    notes(version, head)
    return version


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package(output):
    app = ROOT / ".build/entgeist.app"
    binary = app / "Contents/MacOS/entgeist"
    built, version = run(str(binary), "--version"), committed_version()
    if built != version:
        raise ReleaseError(f"the app is version {built}, and the commit sets {version}")
    output.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as directory:
        stage = Path(directory)
        run("cp", str(binary), str(stage / "entgeist"))
        # Outside the bundle, the bundle's signature is not valid.
        run("codesign", "--force", "--sign", "-", str(stage / "entgeist"))
        run("codesign", "--verify", "--strict", str(stage / "entgeist"))
        run("cp", "LICENSE", "THIRD-PARTY-NOTICES.md", directory)
        run("/usr/bin/env", "COPYFILE_DISABLE=1", "tar", "-czf", str(output / CLI), "-C", directory,
            "entgeist", "LICENSE", "THIRD-PARTY-NOTICES.md")
    run("ditto", "-c", "-k", "--keepParent", str(app), str(output / APP))
    for name in (CLI, APP):
        (output / (name + ".sha256")).write_text(f"{digest(output / name)}  {name}\n")


def check_assets(folder):
    if sorted(path.name for path in folder.iterdir()) != sorted(ASSETS):
        raise ReleaseError(f"{folder} must hold exactly: {', '.join(ASSETS)}")
    for name in (CLI, APP):
        if (folder / (name + ".sha256")).read_text() != f"{digest(folder / name)}  {name}\n":
            raise ReleaseError(f"{name} does not match its checksum")


def view(tag):
    result = attempt("gh", "release", "view", tag, "--repo", REPOSITORY, "--json", "isDraft")
    if result.returncode == 0:
        return json.loads(result.stdout)
    if "not found" in result.stderr.lower():
        return None
    raise ReleaseError(f"cannot read the release {tag}: {result.stderr.strip()}")


def notes(version, commit):
    section = re.search(rf"^## {re.escape(version)}\n(.*?)(?=^## |\Z)", (ROOT / "CHANGELOG.md").read_text(), re.M | re.S)
    if not section or not section.group(1).strip():
        raise ReleaseError(f"CHANGELOG.md has no notes under \"## {version}\"")
    return f"{section.group(1).strip()}\n\nBuilt from {commit}.\n"


def publish(folder, version):
    check_assets(folder)
    if preflight() != version:
        raise ReleaseError(f"the packages are version {version}, and main sets {committed_version()}")
    head, tag = run("git", "rev-parse", "HEAD"), f"v{version}"
    if remote_commit(f"refs/tags/{tag}") is None:
        run("git", "tag", "--force", "-a", tag, head, "-m", f"entgeist {version}")
        run("git", "push", "origin", f"refs/tags/{tag}")
    if view(tag) is None:
        run("gh", "release", "create", tag, "--repo", REPOSITORY, "--draft", "--verify-tag",
            "--title", tag, "--notes", notes(version, head))
    # A draft can hold files from a run that stopped, so these replace them.
    run("gh", "release", "upload", tag, "--repo", REPOSITORY, "--clobber", *[str(folder / name) for name in ASSETS])
    with tempfile.TemporaryDirectory() as directory:
        run("gh", "release", "download", tag, "--repo", REPOSITORY, "--dir", directory)
        uploaded = Path(directory)
        check_assets(uploaded)
        if any(digest(uploaded / name) != digest(folder / name) for name in ASSETS):
            raise ReleaseError("the uploaded files differ from the built files. The release is still a draft")
    require_main()
    run("gh", "release", "edit", tag, "--repo", REPOSITORY, "--draft=false", "--latest")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("preflight")
    commands.add_parser("package").add_argument("--output", type=Path, required=True)
    publishing = commands.add_parser("publish")
    publishing.add_argument("--artifacts", type=Path, required=True)
    publishing.add_argument("--version", required=True)
    options = parser.parse_args()
    try:
        if options.command == "preflight":
            print(preflight())
        elif options.command == "package":
            package(options.output.resolve())
        else:
            publish(options.artifacts.resolve(), options.version)
    except (ReleaseError, OSError, subprocess.TimeoutExpired) as error:
        sys.exit(f"release: {error}")


if __name__ == "__main__":
    main()
