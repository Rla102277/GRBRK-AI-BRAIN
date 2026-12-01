#!/usr/bin/env bash
set -euo pipefail
umask 077

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
brain_home="${BRAIN_HOME:-$HOME/Brain}"
brain_python="${BRAIN_PYTHON:-python3}"
dry_run=0
scope=""
while (($#)); do
  case "$1" in
    --home) brain_home="${2:?Missing home path}"; shift ;;
    --scope) scope="${2:?Missing scope}"; shift ;;
    --dry-run) dry_run=1 ;;
    --help)
      printf 'Usage: %s [--home PATH] [--scope Personal|Enterprise] [--dry-run]\n' "$0"
      exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; exit 2 ;;
  esac
  shift
done
case "$scope" in
  ''|Personal|Enterprise) ;;
  *) printf 'Choose Personal or Enterprise.\n' >&2; exit 2 ;;
esac
brain_home="$("$brain_python" -c '
import pathlib,sys
home = pathlib.Path(sys.argv[1]).expanduser().resolve()
repo = pathlib.Path(sys.argv[2]).resolve()
if home.is_relative_to(repo) or home == pathlib.Path.home().resolve():
    sys.exit("Choose a dedicated Brain home outside the source checkout.")
print(home)
' "$brain_home" "$repo_dir")"
if ((dry_run)); then
  printf 'Would install Brain and initialize %s under %s\n' "${scope:-Personal and Enterprise}" "$brain_home"
  exit 0
fi
"$brain_python" -c 'import sqlite3,sys; assert sys.version_info >= (3,11), "Python 3.11+ required"; sqlite3.connect(":memory:").execute("create virtual table t using fts5(body)")'
venv="$brain_home/.brain-venv"
if [[ -L "$venv" ]]; then
  printf 'Refusing a symbolic-link environment.\n' >&2
  exit 1
fi
"$brain_python" -m venv "$venv"
PIP_USER=0 "$venv/bin/python3" -m pip install "$repo_dir[mcp]"
if [[ -n "$scope" ]]; then
  "$venv/bin/brain" --home "$brain_home" init --scope "$scope"
else
  "$venv/bin/brain" --home "$brain_home" init
fi
printf 'Brain CLI: %s/bin/brain\n' "$venv"
