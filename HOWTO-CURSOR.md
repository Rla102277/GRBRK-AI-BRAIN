# GRBRK AI BRAIN — Cursor HOWTO

## 1. Install and open

Install Cursor from https://cursor.com/download if it is not already installed. Clone the public system repository in Cursor using the command palette (Cmd+Shift+P on macOS, Ctrl+Shift+P on Windows), Git: Clone, and enter:

```text
https://github.com/Rla102277/GRBRK-AI-BRAIN.git
```

Choose a local folder, then open the cloned repository. Git must already be available for cloning; otherwise use the platform installer or download and extract the repository ZIP. Review installer source before execution.

## 2. Install through Cursor Agent

Open Agent chat in the cloned repository. Type `/install-grbrk` and select the project command if offered. If it is not offered, paste:

```text
Read .cursor/commands/install-grbrk.md, INSTALL.md and INSTALL-WINDOWS.md.
Detect my OS and installed dependencies. Install GRBRK using the supported
platform installer, with my approval for terminal actions. Preserve existing
vaults and settings. Verify the Personal and Enterprise vaults and Brain MCP.
Do not connect corporate Azure DevOps or transfer any knowledge automatically.
Report failures and the exact next steps.
```

Approve the terminal actions after reviewing them. Interactive installation prompts may require you to use Cursor's integrated terminal directly.

macOS terminal, from the cloned repository:

```bash
/bin/bash ./Install-GRBRK.command
```

Windows PowerShell terminal, from the cloned repository:

```powershell
.\Install-GRBRK.ps1
```

Do not bypass corporate execution policies. If prerequisites are already installed, use `python3 bootstrap.py` on macOS or `py -3.12 bootstrap.py` on Windows. Append `--dry-run` for a preview.

## 3. Open your brains

Open each as a separate Cursor window using File > Open Folder.

| Vault | macOS | Windows |
|---|---|---|
| Personal | ~/Brain/Personal | %USERPROFILE%\Brain\Personal |
| Enterprise | ~/Brain/Enterprise | %USERPROFILE%\Brain\Enterprise |

The default root can be changed with BRAIN_HOME. Do not open the parent Brain folder as a single workspace. Open the same two folders separately as vaults in Obsidian. Use Enterprise only on an approved corporate device with approved AI services. Local file storage does not guarantee local inference.

## 4. Verify MCP

Open Cursor Settings and locate MCP/Tools & Integrations (names may differ by version). Check that the brain server for the current workspace is enabled. Inspect .cursor/mcp.json if missing. Restart Cursor after setup. The server should expose recall and capture tools in the initial implementation. More commands are prompt workflows, not necessarily actual MCP tools.

Try in the Personal workspace:

```text
Use the Brain MCP recall tool to search for Brain. Cite the matching note paths.
Do not modify anything.
```

Terminal fallback on macOS:

```bash
~/Brain/.venv/bin/python ~/Brain/brain.py search Personal Brain
```

Windows PowerShell:

```powershell
& "$HOME\Brain\.venv\Scripts\python.exe" "$HOME\Brain\brain.py" search Personal Brain
```

## 5. Daily operation

Start each task with recall. Ask the agent to consult AGENTS.md and relevant notes before acting. Capture durable decisions and source references in Markdown. Review changes in Cursor and Obsidian.

| Command | Use |
|---|---|
| /think | Develop and challenge an idea |
| /recall | Search and cite existing knowledge |
| /capture | Save new knowledge with provenance |
| /reflect | Identify gaps and duplicates |
| /promote | Prepare a sanitized portable candidate |
| /work | Work within enterprise context |
| /spec | Write a specification and acceptance criteria |
| /execute | Propose authorized execution |
| /close | Record decisions, results and lessons |
| /audit | Review provenance and classifications |

If commands are unavailable, ask Agent to read the corresponding .cursor/commands file in the active vault and follow it. Never assume a command exists without checking.

## 6. Personal-to-enterprise promotion

Manually sanitize a note, check intellectual property rights and policy, then mark its frontmatter classification: portable. In an approved environment, stage it and review the resulting SHA-256 identifier.

macOS:

```bash
~/Brain/.venv/bin/python ~/Brain/brain.py stage 01-Prompts/MyPrompt.md
~/Brain/.venv/bin/python ~/Brain/brain.py publish HASH
```

Windows:

```powershell
& "$HOME\Brain\.venv\Scripts\python.exe" "$HOME\Brain\brain.py" stage 01-Prompts/MyPrompt.md
& "$HOME\Brain\.venv\Scripts\python.exe" "$HOME\Brain\brain.py" publish HASH
```

Replace HASH with the returned identifier. Review the full staged content in an interactive terminal and personally type the requested approval. This copies the candidate into the local Enterprise vault; it does not push to ADO. Basic checks are not DLP or a security boundary. Do not copy corporate information back to Personal.

## 7. Connect Azure DevOps (optional)

Only after company approval, from the Enterprise environment:

```bash
python3 ~/Brain/brain.py ado YOUR_ORG --remote "https://dev.azure.com/YOUR_ORG/YOUR_PROJECT/_git/EnterpriseBrain"
```

Windows equivalent:

```powershell
& "$HOME\Brain\.venv\Scripts\python.exe" "$HOME\Brain\brain.py" ado YOUR_ORG --remote "https://dev.azure.com/YOUR_ORG/YOUR_PROJECT/_git/EnterpriseBrain"
```

Replace placeholders. Authenticate using your organization's approved flow, restart Cursor and inspect available ADO tools. Use a reviewed branch and pull request for publishing. No automated corporate push is enabled by default.

## 8. Troubleshooting

- MCP fails: verify the Python interpreter path in the workspace .cursor/mcp.json, install the MCP dependency into the vault's virtual environment if authorized, and restart Cursor.
- Commands missing: ensure you opened the repository for /install-grbrk or the appropriate vault for daily commands. Use the corresponding Markdown instructions directly.
- Windows script blocked: contact your administrator; do not bypass policies.
- Git update blocked: resolve local modifications yourself; never discard existing knowledge.
- Obsidian starts without vaults: choose Open folder as vault for each folder.
- Search fails: check that Python includes SQLite FTS5 and the selected vault exists.
- Do not upload vaults, audit logs, secrets, corporate records or configuration containing sensitive details to this public GitHub repository.

## Implementation status

This guide targets the initial committed installer and cross-platform launcher. Windows execution, live ADO authentication, and Cursor MCP integration have not been independently validated end-to-end. Review the current repository before upgrading; back up customized tooling and vaults.
