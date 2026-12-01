#!/bin/bash
# GRBRK AI Brain: one-step macOS installer.
# Installs only what's missing (asks first), gets the repo, then runs scripts/install.py,
# which sets up the Brain, migrates old settings, optionally installs the skills, verifies
# everything and writes ~/Brain/INSTALL-REPORT.md. Safe to run again.
set -euo pipefail
trap 'echo; echo "Installation stopped. Review the error above."; if [[ -t 0 ]]; then read -r -p "Press Enter to close " || true; fi' ERR
[[ "$(uname -s)" = Darwin ]] || { echo "macOS required"; exit 1; }

REPO="${GRBRK_REPO:-$HOME/Code/GRBRK-AI-BRAIN}"
URL="https://github.com/Rla102277/GRBRK-AI-BRAIN.git"

echo "GRBRK AI Brain: installs missing Mac tools, the Brain vaults and (optionally) the skills."
echo "Nothing is deleted. Your vaults are backed up first."
read -r -p "Continue? [y/N] " answer
[[ "$answer" = y || "$answer" = Y ]] || exit 0

confirm() { local a; read -r -p "$1 [y/N] " a; [[ "$a" = y || "$a" = Y ]]; }

# Homebrew (only if something is missing later)
load_brew() {
  command -v brew >/dev/null && return 0
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [[ -x "$b" ]] && { eval "$("$b" shellenv)"; return 0; }
  done
  return 1
}
need_brew() {
  load_brew && return 0
  confirm "Homebrew is needed to install missing tools. Install it?" || { echo "Install Homebrew from https://brew.sh and rerun."; exit 1; }
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  load_brew || { echo "Homebrew did not load; open a new Terminal and rerun."; exit 1; }
}

# Git
if ! command -v git >/dev/null || ! git --version >/dev/null 2>&1; then
  need_brew; brew install git
fi

# Python 3.11+ with SQLite FTS5: use one you already have before installing anything
PY=""
for c in "${BRAIN_PYTHON:-}" python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 \
         /opt/homebrew/bin/python3.14 /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11; do
  [[ -n "$c" ]] || continue
  if "$c" -c 'import sqlite3,sys; sqlite3.connect(":memory:").execute("create virtual table t using fts5(b)"); sys.exit(0 if sys.version_info>=(3,11) else 1)' >/dev/null 2>&1; then
    PY="$(command -v "$c" || echo "$c")"; break
  fi
done
if [[ -z "$PY" ]]; then
  echo "No Python 3.11+ with SQLite FTS5 found."
  need_brew; brew install python@3.12
  PY="$(brew --prefix python@3.12)/bin/python3.12"
fi
echo "Using Python: $PY"

# Node (only needed for the skills)
if ! command -v node >/dev/null; then
  if confirm "Node.js is needed for the skills (design, bake-off, engineering...). Install it?"; then
    need_brew; brew install node
  else
    echo "Skipping Node. The installer will set up the Brain and skip the skills."
  fi
fi

# Obsidian and Cursor
for app in Obsidian Cursor; do
  if [[ ! -d "/Applications/$app.app" && ! -d "$HOME/Applications/$app.app" ]]; then
    if confirm "$app isn't installed. Install it?"; then
      need_brew
      case "$app" in Obsidian) brew install --cask obsidian ;; Cursor) brew install --cask cursor ;; esac
    fi
  fi
done

# The repository: update a clean checkout, use a changed one as is, or clone
if [[ -d "$REPO/.git" ]]; then
  origin="$(git -C "$REPO" remote get-url origin 2>/dev/null || true)"
  shopt -s nocasematch
  if [[ "${origin%.git}" != "${URL%.git}" ]]; then
    echo "$REPO points at $origin, not GRBRK. Set GRBRK_REPO to another folder and rerun."; exit 1
  fi
  shopt -u nocasematch
  if [[ -z "$(git -C "$REPO" status --porcelain)" ]]; then
    git -C "$REPO" pull --ff-only --quiet origin main
  else
    echo "Note: $REPO has local changes; using it as is."
  fi
else
  mkdir -p "$(dirname "$REPO")"
  git clone --quiet "$URL" "$REPO"
fi

cd "$REPO"
"$PY" scripts/install.py "$@"

brain="${BRAIN_HOME:-$HOME/Brain}"
echo
echo "In Obsidian: Open folder as vault, once for $brain/Personal and once for $brain/Enterprise."
echo "In Cursor: open each of those folders as its own window, then restart Cursor."
open -a Obsidian 2>/dev/null || true
read -r -p "Installation finished. Press Enter to close. " || true
