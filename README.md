# GRBRK AI Brain

**New here? Start with the [step-by-step how-to](docs/howto/README.md):** setup, getting notes into the Personal and Enterprise brains, promoting a note, pushing it to Azure DevOps, and using each brain to the fullest, with real commands and sample output.

Use Obsidian to edit local Markdown, Cursor to work with one vault at a time, and Azure DevOps to review individual portable notes for enterprise use. This repository contains the application and generic templates.

## Install

**macOS:** [INSTALL.md](INSTALL.md). One command, or from a checkout:

```bash
mkdir -p ~/Code && cd ~/Code
git clone https://github.com/Rla102277/GRBRK-AI-BRAIN.git && cd GRBRK-AI-BRAIN
python3 scripts/install.py --dry-run
python3 scripts/install.py
```

**Windows:** [INSTALL-WINDOWS.md](INSTALL-WINDOWS.md). **From Cursor:** type `/install-grbrk` in Agent chat ([HOWTO-CURSOR.md](HOWTO-CURSOR.md)).

The one installer:
- backs up your vaults and installs the `brain` CLI
- creates or tops up the Personal and Enterprise vaults
- points each Cursor workspace at the Brain MCP server, read-only by default, and migrates the original installer's settings
- optionally installs the [skills](docs/skills.md), the full AI build flow, into Claude Code, Codex, OpenCode, Gemini CLI and Cursor
- verifies it all and writes `~/Brain/INSTALL-REPORT.md`

Running it again is safe.

After installing, open `~/Brain/Personal` and `~/Brain/Enterprise` as separate Obsidian vaults and separate Cursor windows, then restart Cursor. Use Enterprise only on an organization-approved device and account. Follow the [Azure DevOps setup guide](docs/azure-devops.md) to connect Repos, Boards and Wiki or to submit a reviewed draft pull request.

## Use the brain

With the installed brain executable on your path (`export PATH="$HOME/Brain/.brain-venv/bin:$PATH"`):

    brain search Personal '"architecture review"'
    printf 'Summarize assumptions and make them testable.\n' | brain capture Personal "Review checklist"
    brain reflect Personal
    brain audit Personal

Search accepts SQLite FTS5 expressions. The Brain MCP connection defaults to read-only note access with a fixed vault scope. To let Cursor capture notes, link existing notes and, in Personal, stage a portable candidate, explicitly configure the workspace with --allow-capture. Cursor can send returned note content to a model. Use only approved clients and workspaces.

## Promote one note

Create a standalone, sanitized Markdown note with classification: portable in its frontmatter. Use a plain scalar classification and include the version and provenance appropriate for the note.

    brain stage 01-Prompts/Example.md
    brain review CANDIDATE_SHA256
    brain approve CANDIDATE_SHA256
    brain publish-local CANDIDATE_SHA256
    brain ado pr CANDIDATE_SHA256 --organization EXAMPLE --project EXAMPLE --repository EXAMPLE

The last command previews the Azure DevOps destination without signing in. With --execute it shows the full content and destination, asks for a second terminal approval, and submits one file as a draft PR in a verified private project. Review and merge the PR through your organization's Azure DevOps policies.

- [Step-by-step how-to](docs/howto/README.md)
- [Skills: the AI build flow](docs/skills.md)
- [Architecture and data model](docs/architecture.md)
- [Azure DevOps setup and recovery](docs/azure-devops.md)
- [Governance and legacy migration](docs/governance.md)
- [Security and vulnerability reporting](SECURITY.md)
- [Roadmap](docs/roadmap.md)

## Develop

    uv sync --locked --no-editable --extra mcp
    uv run --locked --no-editable --extra mcp python3 -m unittest discover -s tests -v
    uv run --locked --no-editable ruff check
    uv run --locked --no-editable ruff format --check
    uv build

Use synthetic fixtures. Keep live vaults, runtime state, client configuration and enterprise details outside this public checkout.
