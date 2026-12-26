#!/usr/bin/env python3
"""Runs install.sh against a disk image of the built app.

Everything happens in a temporary folder. Stand-ins replace the commands that
would touch the Mac, and some make a step fail. After every run, no disk image
may stay mounted and no temporary folder may stay behind.
"""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from release import make_image

root = Path(__file__).resolve().parents[1]
app = root / ".build/entgeist.app"
assert app.is_dir(), "Run tools/build-app.sh first"

STANDINS = {
    "sysctl": 'test "$*" = "-n hw.optional.arm64" || exit 1\nprintf "1\\n"\n',
    "open": 'printf "%s\\n" "$@" > "$TEST_AREA/opened"\n',
    "osascript": 'printf "quit\\n" >> "$TEST_AREA/quit"\n',
    "sleep": "exit 0\n",
    "pgrep": "exit 1\n",
    "mktemp": 'if [ "$*" = -d ]; then set -- -d "$TEST_AREA/tmp.XXXXXXXX"; fi\nexec /usr/bin/mktemp "$@"\n',
}
FAIL_FROM_IMAGE = 'case "$1" in */image/entgeist.app) %s ;; esac\nexec /usr/bin/ditto "$@"\n'
FAIL_MOVE = """case "${1##*/}" in
  .entgeist.*.app) exit 1 ;;
esac
if [ "$TEST_CASE" = rollback ]; then
  case "$1" in */.entgeist.*/entgeist.app) exit 1 ;; esac
fi
exec /bin/mv "$@"
"""
FAILURES = {
    "checksum": {},
    "signature": {"codesign": "exit 1\n"},
    "copy": {"ditto": FAIL_FROM_IMAGE % "exit 1"},
    "interrupted": {"ditto": FAIL_FROM_IMAGE % 'kill -TERM "$PPID"; exit 0'},
}
APP_CASES = {
    "fresh": {}, "replace": {}, **FAILURES,
    "running": {"pgrep": "exit 0\n"}, "process-error": {"pgrep": "exit 2\n"},
    "move": {"mv": FAIL_MOVE}, "rollback": {"mv": FAIL_MOVE}, "symlink": {"mv": FAIL_MOVE},
}

with tempfile.TemporaryDirectory(prefix="entgeist-installer-") as directory:
    scratch = Path(directory).resolve()
    release = scratch / "release"
    release.mkdir()
    image = release / "entgeist.dmg"
    make_image(app, image)
    checksum = hashlib.sha256(image.read_bytes()).hexdigest()

    def install(name, case, standins, argument, **env):
        area = scratch / name
        (area / "bin").mkdir(parents=True, exist_ok=True)
        (release / "entgeist.dmg.sha256").write_text(("0" * 64 if case == "checksum" else checksum) + "  entgeist.dmg\n")
        for tool, script in {**STANDINS, **standins}.items():
            executable = area / "bin" / tool
            executable.write_text("#!/bin/bash\n" + script)
            executable.chmod(0o755)
        result = subprocess.run(
            ["/bin/bash", str(root / "install.sh"), argument], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=45,
            env=dict(os.environ, PATH=f"{area / 'bin'}{os.pathsep}{os.environ['PATH']}", ENTGEIST_URL=release.as_uri(),
                     TEST_AREA=str(area), TEST_CASE=case, **env))
        mounted = [line for line in subprocess.run(["/sbin/mount"], capture_output=True, text=True, check=True).stdout.splitlines()
                   if str(area) in line]
        for line in mounted:
            subprocess.run(["/usr/bin/hdiutil", "detach", "-force", "-quiet", line.split(" on ")[1].rsplit(" (", 1)[0]])
        assert not mounted, (name, "an image stayed mounted")
        assert not list(area.glob("tmp.*")), (name, "a temporary folder stayed")
        if case == "interrupted":
            assert result.returncode == 143, (name, result.returncode, result.stderr)
        return area, result

    for case, standins in APP_CASES.items():
        dest = scratch / case / "Applications"
        dest.mkdir(parents=True)
        old = dest / "entgeist.app"
        if case == "symlink":
            target = scratch / case / "old-app"
            target.mkdir()
            (target / "old").write_text("previous app")
            old.symlink_to(target, target_is_directory=True)
        elif case != "fresh":
            old.mkdir()
            (old / "old").write_text("previous app")
        area, result = install(case, case, standins, "app", ENTGEIST_DEST=str(dest))
        success = case in ["fresh", "replace"]
        assert (result.returncode == 0) == success, (case, result.stdout, result.stderr)
        assert (area / "opened").exists() == success, case
        if success:
            assert not (old / "old").exists(), case
            subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(old)], check=True)
        elif case == "rollback":
            backups = list(dest.glob(".entgeist.*/entgeist.app/old"))
            assert len(backups) == 1 and backups[0].read_text() == "previous app", case
            assert "Could not restore the old app" in result.stderr, case
        else:
            assert (old / "old").read_text() == "previous app", case
            assert not list(dest.glob(".entgeist.*")), case
        if case == "symlink":
            assert old.is_symlink(), case
        assert (area / "quit").exists() == (case == "running"), case
        print("pass installer " + case)

    version = subprocess.run([str(app / "Contents/MacOS/entgeist"), "--version"], capture_output=True, text=True, check=True).stdout
    for case, standins in {"runs": {}, **FAILURES}.items():
        area, result = install("command-" + case, case, standins, "version")
        assert (result.returncode == 0) == (case == "runs"), (case, result.stdout, result.stderr)
        assert result.stdout == (version if case == "runs" else ""), (case, result.stdout)
        print("pass installer command " + case)
print(f"{len(APP_CASES) + 1 + len(FAILURES)} installer tests passed")
