#!/bin/bash
set -euo pipefail
trap 'echo "Installation stopped. Review the error above."; if [[ -t 0 ]]; then read -r -p "Press Enter to close " || true; fi' ERR
[[ "$(uname -s)" = Darwin ]] || { echo "macOS required"; exit 1; }
echo "GRBRK AI BRAIN — installs missing Mac dependencies and creates local vaults."
read -r -p "Continue? [y/N] " answer
[[ "$answer" = y || "$answer" = Y ]] || exit 0
if ! command -v brew >/dev/null; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [[ -x "$b" ]]; then eval "$("$b" shellenv)"; break; fi
  done
fi
if ! command -v brew >/dev/null; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [[ -x "$b" ]]; then eval "$("$b" shellenv)"; break; fi
  done
fi
brew list --formula git >/dev/null 2>&1 || brew install git
brew list --formula python@3.12 >/dev/null 2>&1 || brew install python@3.12
export PATH="$(brew --prefix python@3.12)/libexec/bin:$PATH"
command -v npx >/dev/null || brew install node
for app in Obsidian Cursor; do
  if [[ ! -d "/Applications/$app.app" && ! -d "$HOME/Applications/$app.app" ]]; then
    case "$app" in Obsidian) brew install --cask obsidian;; Cursor) brew install --cask cursor;; esac
  fi
done
repo="$HOME/GRBRK-AI-BRAIN"
url=https://github.com/Rla102277/GRBRK-AI-BRAIN.git
if [[ -e "$repo" ]]; then
  [[ "$(git -C "$repo" remote get-url origin)" = "$url" ]] || { echo "Unexpected repository origin; stopping."; exit 1; }
  [[ -z "$(git -C "$repo" status --porcelain)" ]] || { echo "Repository has local changes; stopping."; exit 1; }
  git -C "$repo" pull --ff-only origin main
else
  git clone "$url" "$repo"
fi
cd "$repo"
/bin/bash ./install-hybrid-brain.sh
brain="${BRAIN_HOME:-$HOME/Brain}"
echo "In Obsidian, choose Open folder as vault: $brain/Personal and $brain/Enterprise separately."
echo "Connect ADO only on an approved corporate device; no automatic connection or push."
open -a Obsidian || true
open -a Cursor "$brain/Personal" || true
read -r -p "Installation finished. Press Enter to close. " || true
