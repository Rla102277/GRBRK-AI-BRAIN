# Windows and Cursor installation

Clone the repository with Git, or download and extract its ZIP. Double-click Install-GRBRK.cmd or run .\Install-GRBRK.ps1 from PowerShell. If execution policy prevents scripts, ask your administrator rather than bypassing corporate controls. WinGet installs missing dependencies after approval. Restart the terminal if PATH changes are not visible.

With Git, Python 3.12 and other prerequisites already installed, run `py -3.12 bootstrap.py` (preview: add `--dry-run`). The shared bootstrap reuses the original installer Python payload and preserves existing tooling files. On macOS use `python3 bootstrap.py` or the existing .command launcher.

In Cursor open the repository and invoke /install-grbrk, or ask Agent to follow .cursor/commands/install-grbrk.md. Review terminal actions before approving them.

Open Personal and Enterprise separately in Obsidian and Cursor under your home Brain directory. Corporate ADO configuration is manual. No automatic upload. Windows execution and package availability have not been validated on a real Windows machine.
