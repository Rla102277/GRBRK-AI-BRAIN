# Install GRBRK AI Brain on Windows

The same installer as macOS, `scripts\install.py`, behind a PowerShell launcher.

## Option 1: launcher

Clone the repository (or download and extract its ZIP), then double-click `Install-GRBRK.cmd` or run `.\Install-GRBRK.ps1` in PowerShell. It asks before installing anything and uses WinGet only for what's missing: Git, Python 3.11+ (3.12 if none), Node.js LTS (for the skills), Obsidian and Cursor. It clones the repo to `%USERPROFILE%\Code\GRBRK-AI-BRAIN` (or `GRBRK_REPO`), or updates a clean checkout, then runs the installer. If execution policy blocks scripts, ask your administrator; don't bypass corporate controls.

## Option 2: you already have Git and Python

```powershell
py -3 scripts\install.py --dry-run
py -3 scripts\install.py
```

All options in [INSTALL.md](INSTALL.md#options) work the same.

## Differences on Windows

- The Brain, vault migration, backups, verification and report work the same.
- Skills: the two skills MCP servers are added to Cursor (and Claude Code if installed). Linking skill folders into every agent and writing the CLAUDE.md skill rules use bash, so they're skipped on Windows; the installer says so. Run them from WSL or Git Bash if you want them.

Open `Brain\Personal` and `Brain\Enterprise` separately in Obsidian and in Cursor, then restart Cursor. Azure DevOps setup is manual. Windows has not been tested on a real Windows machine yet; report problems with the output of `py -3 scripts\install.py --dry-run`.
