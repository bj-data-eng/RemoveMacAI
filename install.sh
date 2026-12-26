#!/bin/bash
# entgeist: debloat macOS, starting with Apple Intelligence and its models.
#
#   curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash
#
# Undo everything later with the same line plus "-s revert":
#
#   curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash -s revert
#
# It downloads the latest release, checks its SHA-256, runs it from a temporary
# folder and deletes it afterwards. Nothing is installed.
#
# To install the app in Applications instead and open it:
#
#   curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash -s app
set -euo pipefail

self="curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash"
base="${ENTGEIST_URL:-https://github.com/bj-data-eng/entgeist/releases/latest/download}"
asset="entgeist-darwin-arm64.tar.gz"

if [ "$(uname -s)" != "Darwin" ]; then
  echo "entgeist is for macOS." >&2
  exit 1
fi
if [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" != "1" ]; then
  echo "Apple Intelligence only runs on Apple silicon Macs, so there is nothing to remove here." >&2
  exit 1
fi

tmp="$(mktemp -d)"
work=""
staged=""
committed=0
cleanup() {
  status=$?
  set +e
  trap - EXIT
  trap '' HUP INT TERM
  if [ -n "$work" ]; then
    if [ "$committed" = 0 ] && { [ -e "$work/entgeist.app" ] || [ -L "$work/entgeist.app" ]; }; then
      if ! { rm -rf "$dest/entgeist.app" && mv "$work/entgeist.app" "$dest/entgeist.app"; }; then
        echo "Could not restore the old app. It is saved at $work/entgeist.app." >&2
        rm -rf "$staged" "$tmp"
        exit 1
      fi
    fi
    rm -rf "$staged" "$work"
  fi
  rm -rf "$tmp"
  exit "$status"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# Downloads a release file and its checksum, and stops unless they match.
fetch() {
  curl -fsSL "$base/$1" -o "$tmp/$1"
  curl -fsSL "$base/$1.sha256" -o "$tmp/$1.sha256"
  expected="$(awk '{print $1}' "$tmp/$1.sha256")"
  actual="$(shasum -a 256 "$tmp/$1" | awk '{print $1}')"
  if [ "$expected" != "$actual" ]; then
    echo "The download does not match its checksum, so it was not used." >&2
    exit 1
  fi
}

app_running() {
  if pgrep -U "$(id -u)" -x entgeist >/dev/null; then
    return 0
  else
    result=$?
    if [ "$result" != 1 ]; then
      echo "Could not check whether entgeist is running." >&2
      exit "$result"
    fi
    return 1
  fi
}

if [ "${1:-}" = "app" ]; then
  fetch entgeist.zip
  ditto -x -k "$tmp/entgeist.zip" "$tmp/app"
  dest="${ENTGEIST_DEST:-/Applications}"
  if [ -z "${ENTGEIST_DEST:-}" ] && [ ! -w "$dest" ]; then
    dest="$HOME/Applications"
  fi
  mkdir -p "$dest"
  work="$(mktemp -d "$dest/.entgeist.XXXXXXXX")"
  staged="$work.app"
  ditto "$tmp/app/entgeist.app" "$staged"
  codesign --verify --strict "$staged"
  if app_running; then
    osascript -e 'tell application id "io.github.bj-data-eng.entgeist.app" to quit' || true
    remaining=30
    while app_running; do
      if [ "$remaining" = 0 ]; then
        echo "entgeist is still running. Quit it and run the installer again." >&2
        exit 1
      fi
      sleep 1
      remaining=$((remaining - 1))
    done
  fi
  if [ -e "$dest/entgeist.app" ] || [ -L "$dest/entgeist.app" ]; then
    mv "$dest/entgeist.app" "$work/entgeist.app"
  fi
  if ! mv "$staged" "$dest/entgeist.app"; then
    echo "Could not install the new app. Restoring the old app." >&2
    exit 1
  fi
  committed=1
  echo "Installed $dest/entgeist.app"
  open "$dest/entgeist.app"
  exit 0
fi

fetch "$asset"
tar -xzf "$tmp/$asset" -C "$tmp"

export ENTGEIST_UNDO="$self -s revert"
if (exec < /dev/tty) 2>/dev/null; then
  "$tmp/entgeist" "$@" < /dev/tty
else
  "$tmp/entgeist" "$@"
fi
