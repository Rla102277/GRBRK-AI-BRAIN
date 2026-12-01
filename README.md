# GRBRK AI Brain

Use Obsidian to edit local Markdown, Cursor to work with one vault at a time, and Azure DevOps to review individual portable notes for enterprise use. This repository contains the application and generic templates.

## Get started on macOS

Requires Python 3.11 or newer with SQLite FTS5. Install Obsidian and Cursor separately. Use an organization-approved device and account for enterprise work.

    ./scripts/bootstrap-macos.sh --dry-run
    ./scripts/bootstrap-macos.sh --scope Personal
    "$HOME/Brain/.brain-venv/bin/brain" cursor Personal

Open ~/Brain/Personal as its own Obsidian vault and Cursor workspace. Start at Home.md. Enable Obsidian's Templates core plugin to insert the bundled templates. On a device approved for both vaults, run the bootstrap without a scope and configure Cursor for Enterprise separately. Set BRAIN_HOME or pass --home to use a dedicated location outside this checkout.

The bootstrap installs the CLI and MCP support and adds missing template files. It leaves existing files in place. The original install-hybrid-brain.sh is preserved for historical reference. See the migration notes before connecting a legacy vault.

## Use the brain

With the installed brain executable on your path:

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
