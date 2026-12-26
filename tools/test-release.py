#!/usr/bin/env python3
"""Runs tools/release.py against a local Git remote and a stand-in for gh.

The stand-in keeps releases in a folder and follows gh's own rules: a release
starts as a draft, an existing file needs --clobber, and a missing release is
"release not found".
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().with_name("release.py")
ARCHIVES = ["entgeist-darwin-arm64.tar.gz", "entgeist.zip"]
GH = '''#!/usr/bin/env python3
import json, os, pathlib, shutil, sys
store = pathlib.Path(os.environ["GH_STORE"])
_, group, action, tag, *rest = sys.argv
assert group == "release" and rest[rest.index("--repo") + 1] == "bj-data-eng/entgeist", sys.argv
release = store / tag
state = release / "state.json"
if action == "create":
    assert "--draft" in rest and "--verify-tag" in rest
    (release / "files").mkdir(parents=True)
    state.write_text(json.dumps({"isDraft": True, "notes": rest[rest.index("--notes") + 1]}))
    sys.exit()
if not state.exists():
    sys.exit("release not found")
value = json.loads(state.read_text())
if action == "view":
    print(json.dumps({"isDraft": value["isDraft"]}))
elif action == "upload":
    for path in map(pathlib.Path, [a for a in rest if a.startswith("/")]):
        target = release / "files" / path.name
        if target.exists() and "--clobber" not in rest:
            sys.exit("asset already exists")
        shutil.copy(path, target)
        if os.environ.get("GH_DAMAGE") == path.name:
            target.write_bytes(b"damaged")
elif action == "download":
    for path in (release / "files").iterdir():
        shutil.copy(path, rest[rest.index("--dir") + 1])
elif action == "edit":
    assert "--draft=false" in rest
    value["isDraft"] = False
    state.write_text(json.dumps(value))
'''


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.area = Path(folder.name).resolve()
        self.work, self.store = self.area / "work", self.area / "store"
        self.store.mkdir()
        (self.area / "bin").mkdir()
        gh = self.area / "bin/gh"
        gh.write_text(GH)
        gh.chmod(0o755)
        self.env = dict(os.environ, GH_STORE=str(self.store), PATH=f"{gh.parent}{os.pathsep}{os.environ['PATH']}",
                        GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
        for role in ("AUTHOR", "COMMITTER"):
            self.env[f"GIT_{role}_NAME"], self.env[f"GIT_{role}_EMAIL"] = "Test", "test@example.com"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.area / "origin.git")], check=True, env=self.env)
        (self.work / "tools").mkdir(parents=True)
        (self.work / "Sources/entgeist").mkdir(parents=True)
        shutil.copy(TOOL, self.work / "tools/release.py")
        (self.work / "CHANGELOG.md").write_text("# Changelog\n\n## 2.0.1\n\n- Newer.\n\n## 2.0.0\n\n- New.\n\n## 1.0.0\n\n- Old.\n")
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", str(self.area / "origin.git"))
        self.set_version("2.0.0")
        self.artifacts = self.area / "artifacts"
        self.artifacts.mkdir()
        self.build("first build")

    def git(self, *arguments):
        return subprocess.run(["git", *arguments], cwd=self.work, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def set_version(self, version):
        (self.work / "Sources/entgeist/Commands.swift").write_text(f'import Foundation\n\nlet version = "{version}"\n')
        self.git("add", "-A")
        self.git("commit", "-qm", f"Set {version}")
        self.git("push", "-q", "origin", "main")

    def build(self, content):
        for name in ARCHIVES:
            data = f"{content} {name}".encode()
            (self.artifacts / name).write_bytes(data)
            (self.artifacts / f"{name}.sha256").write_text(f"{hashlib.sha256(data).hexdigest()}  {name}\n")

    def release(self, *arguments, **env):
        return subprocess.run([sys.executable, "-B", "tools/release.py", *arguments], cwd=self.work,
                              env=dict(self.env, **env), capture_output=True, text=True)

    def publish(self, version="2.0.0", **env):
        return self.release("publish", "--artifacts", str(self.artifacts), "--version", version, **env)

    def state(self, tag="v2.0.0"):
        return json.loads((self.store / tag / "state.json").read_text())

    def refused(self, result, reason):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)

    def test_preflight_prints_the_committed_version(self):
        result = self.release("preflight")
        self.assertEqual((result.returncode, result.stdout), (0, "2.0.0\n"), result.stderr)

    def test_a_release_is_public_with_all_files_and_its_tag_on_main(self):
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        head = self.git("rev-parse", "HEAD")
        self.assertIn(head, self.git("ls-remote", "origin", "refs/tags/v2.0.0^{}"))
        self.assertFalse(self.state()["isDraft"])
        self.assertEqual(self.state()["notes"], f"- New.\n\nBuilt from {head}.\n")
        for path in self.artifacts.iterdir():
            self.assertEqual((self.store / "v2.0.0/files" / path.name).read_bytes(), path.read_bytes())

    def test_a_released_version_is_refused_until_it_changes(self):
        self.publish()
        self.refused(self.release("preflight"), "already released")
        (self.work / "note").write_text("later change")
        self.git("add", "-A")
        self.git("commit", "-qm", "Later")
        self.git("push", "-q", "origin", "main")
        self.refused(self.release("preflight"), "tag of another commit")
        self.set_version("2.0.1")
        self.assertEqual(self.release("preflight").stdout, "2.0.1\n")

    def test_a_commit_that_is_not_main_is_refused(self):
        (self.work / "note").write_text("local")
        self.git("add", "-A")
        self.git("commit", "-qm", "Local")
        self.refused(self.release("preflight"), "not the current main")
        self.refused(self.publish(), "not the current main")

    def test_uncommitted_changes_are_refused(self):
        (self.work / "note").write_text("draft")
        self.refused(self.release("preflight"), "uncommitted changes")

    def test_a_version_that_is_not_three_numbers_is_refused(self):
        self.set_version("2.0")
        self.refused(self.release("preflight"), "must set one version")

    def test_a_version_without_release_notes_is_refused(self):
        self.set_version("3.0.0")
        self.refused(self.release("preflight"), 'no notes under "## 3.0.0"')

    def test_packages_of_another_version_are_refused(self):
        self.refused(self.publish("1.9.0"), "main sets 2.0.0")
        self.assertEqual(self.git("ls-remote", "--tags", "origin"), "")

    def test_a_wrong_checksum_or_a_missing_file_is_refused_before_the_tag(self):
        (self.artifacts / ARCHIVES[0]).write_bytes(b"changed")
        self.refused(self.publish(), "does not match its checksum")
        (self.artifacts / ARCHIVES[0]).unlink()
        self.refused(self.publish(), "must hold exactly")
        self.assertEqual(self.git("ls-remote", "--tags", "origin"), "")

    def test_a_damaged_upload_stays_a_draft_and_the_next_run_corrects_it(self):
        self.refused(self.publish(GH_DAMAGE=ARCHIVES[1]), "does not match its checksum")
        self.assertTrue(self.state()["isDraft"])
        self.build("second build")
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.state()["isDraft"])
        self.assertEqual((self.store / "v2.0.0/files" / ARCHIVES[1]).read_bytes(), (self.artifacts / ARCHIVES[1]).read_bytes())


if __name__ == "__main__":
    unittest.main()
