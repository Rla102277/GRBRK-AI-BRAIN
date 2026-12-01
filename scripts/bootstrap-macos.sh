#!/usr/bin/env bash
# Kept for older instructions: installs the Brain only (no skills), unattended.
# Same as: python3 scripts/install.py --yes --no-skills [--home PATH] [--scope S] [--dry-run]
set -euo pipefail
repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
args=(--yes --no-skills)
while (($#)); do
  case "$1" in
    --home) args+=(--home "${2:?Missing home path}"); shift ;;
    --scope) args+=(--scope "${2:?Missing scope}"); shift ;;
    --dry-run) args+=(--dry-run) ;;
    --help) printf 'Usage: %s [--home PATH] [--scope Personal|Enterprise] [--dry-run]\n' "$0"; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; exit 2 ;;
  esac
  shift
done
exec "${BRAIN_PYTHON:-python3}" "$repo_dir/scripts/install.py" "${args[@]}"
