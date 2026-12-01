Install or update GRBRK AI Brain on this machine.

1. Detect the OS. Read INSTALL.md (macOS) or INSTALL-WINDOWS.md (Windows).
2. If Git and a Python 3.11+ with SQLite FTS5 are already installed, run the unified installer from this repository's root: `python3 scripts/install.py --dry-run` (Windows: `py -3 scripts\install.py --dry-run`). Show me the plan.
3. Ask me two questions before the real run: may Cursor save notes in the Personal vault (default no), and should the skills be installed (default yes). Then run `scripts/install.py` with the matching flags (`--personal-capture`, `--no-skills`), plus `--yes` so it doesn't prompt.
4. If prerequisites are missing, tell me to run `Install-GRBRK.command` (macOS) or `Install-GRBRK.ps1` (Windows) in a real terminal, because they ask questions. Never bypass execution policies.
5. Report the result from `~/Brain/INSTALL-REPORT.md`: what ran, every check, warnings and anything that needs my decision. Report failures honestly with the exact next step.

Never overwrite notes, never delete anything, never connect Azure DevOps and never push or transfer knowledge.
