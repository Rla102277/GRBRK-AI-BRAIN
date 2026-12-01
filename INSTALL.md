# Install GRBRK AI Brain on macOS

There is one installer, `scripts/install.py`. The Mac launcher installs any missing tools first, then runs it. Every path below ends in the same place, and running it again is safe.

## Option 1: one command (new Mac or first install)

Review [Install-GRBRK.command](Install-GRBRK.command), then paste this into Terminal:

```bash
curl -fL https://raw.githubusercontent.com/Rla102277/GRBRK-AI-BRAIN/main/Install-GRBRK.command -o ~/Downloads/Install-GRBRK.command && chmod +x ~/Downloads/Install-GRBRK.command && open -a Terminal ~/Downloads/Install-GRBRK.command
```

It asks before installing anything. It only installs what's missing: Homebrew, Git, a Python 3.11+ with SQLite FTS5 (it uses yours if you have one), Node.js (only for the skills), Obsidian and Cursor. It clones the repo to `~/Code/GRBRK-AI-BRAIN` (set `GRBRK_REPO` to change that), or updates a clean existing checkout, then runs the installer.

## Option 2: you already have Git and Python

```bash
mkdir -p ~/Code && cd ~/Code
git clone https://github.com/Rla102277/GRBRK-AI-BRAIN.git && cd GRBRK-AI-BRAIN
python3 scripts/install.py --dry-run    # see the plan, change nothing
python3 scripts/install.py
```

## Option 3: let Cursor do it

Open the repo in Cursor and type `/install-grbrk` in Agent chat. See [HOWTO-CURSOR.md](HOWTO-CURSOR.md).

## What the installer does

1. **Checks** Python 3.11+ with FTS5, and warns about other GRBRK checkouts on the machine (it never touches them).
2. **Backs up** your vaults to `~/Brain-backups/brain-preinstall-<time>.tar.gz` (notes only, no environments), and checksums every existing vault file.
3. **Installs the Brain CLI** into `~/Brain/.brain-venv`. If that environment already exists and works, it reuses it with the same Python, so an existing setup never breaks because the Mac has a newer Python.
4. **Creates or tops up the vaults** `~/Brain/Personal` and `~/Brain/Enterprise`. Missing template files are added and existing notes are never overwritten.
5. **Points each vault's Cursor workspace at the Brain MCP server**, read-only by default. Entries left by the original installer (`mcp_brain.py`, which always allowed writes) are migrated to the packaged server, and each `mcp.json` is backed up first. Other MCP entries in the file are kept.
6. **Asks whether Cursor may save notes in Personal.** The default is no. Enterprise stays read-only unless you pass `--enterprise-capture`.
7. **Optionally installs the skills**, the full AI build flow: design, design bake-off, engineering, judgment, writing and the factory line. It installs them into Claude Code, Codex, OpenCode, Gemini CLI and Cursor, plus two skills MCP servers. See [docs/skills.md](docs/skills.md).
8. **Verifies everything**:
   - existing notes are unchanged
   - each vault has its files
   - each Brain MCP server answers over stdio, search works, and `capture` is on or off as chosen
   - the skills, the skill rules and the skills MCP servers are in place

   It writes `~/Brain/INSTALL-REPORT.md`.

Nothing is deleted. Old environments that no longer work are renamed, not removed.

## Options

| Option | What it does |
| --- | --- |
| `--dry-run` | Show the plan, change nothing |
| `--yes` | Accept the defaults without asking (read-only Brain, skills on) |
| `--scope Personal` / `--scope Enterprise` | Set up one vault only. Use Enterprise only on an approved device |
| `--personal-capture` | Let Cursor save notes in Personal |
| `--enterprise-capture` | Let Cursor save notes in Enterprise (not recommended) |
| `--keep-legacy-mcp` | Don't migrate the original installer's MCP entries |
| `--replace-custom-mcp` | Replace a hand-made `brain` MCP entry with the packaged server |
| `--no-skills` | Brain only |
| `--data-skills` | Also install the 87 data engineering skills into the agents |
| `--skills-repo URL`, `--skills-dir PATH` | Use your own copy of the skills (defaults: IA-SKILS-MCP, `~/Code/skills-mcp`) |
| `--home PATH` | Brain home other than `~/Brain` (or set `BRAIN_HOME`) |
| `--no-backup`, `--backup-dir PATH` | Control the vault backup |

## After installing

1. In Obsidian, choose **Open folder as vault** twice: `~/Brain/Personal` and `~/Brain/Enterprise`.
2. In Cursor, open each of those folders as its own window (never the parent `~/Brain` folder), then restart Cursor.
3. Follow [the step-by-step how-to](docs/howto/README.md) and [HOWTO-CURSOR.md](HOWTO-CURSOR.md) to start using the Brain and the skills.

Azure DevOps stays manual: nothing is connected or pushed automatically. Keep vault data out of this public repository.

## Upgrading from the original installer

Run any option above against the same `~/Brain`. The installer backs up, migrates the old MCP entries to the read-only packaged server and keeps every note. The old `~/Brain/.venv`, `brain.py` and `mcp_brain.py` are left in place and are no longer used. Details: [docs/governance.md](docs/governance.md#migrate-from-the-original-installer).

## If something fails

Read `~/Brain/INSTALL-REPORT.md` and the Terminal output, fix the named problem, and run the installer again. To go back, extract the backup from `~/Brain-backups/` and restore the `*-mcp.json.*.bak` files there.
