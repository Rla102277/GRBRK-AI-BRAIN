# GRBRK AI Brain

Use Obsidian to edit local Markdown, Cursor to work with one vault at a time, and Azure DevOps to review individual portable notes for enterprise use. This repository contains the application and generic templates.

## Install on macOS

### 1. Check what you need

Open Terminal and check that Git and Python 3.11 or newer are available. Python needs SQLite FTS5. Install [Obsidian](https://obsidian.md/download) and [Cursor](https://cursor.com/download) to use the vault and its MCP connection.

```bash
git --version
python3 --version
```

If macOS prompts you to install the command line developer tools, finish the installation and rerun the checks. If Python is missing or too old and you use [Homebrew](https://brew.sh/), run these commands in the same Terminal window:

```bash
brew install python@3.14
export BRAIN_PYTHON="$(brew --prefix python@3.14)/bin/python3.14"
"$BRAIN_PYTHON" --version
```

### 2. Download and install

```bash
mkdir -p "$HOME/Documents/projects/code" &&
cd "$HOME/Documents/projects/code" &&
git clone https://github.com/Rla102277/GRBRK-AI-BRAIN.git &&
cd GRBRK-AI-BRAIN
```

If you already cloned the repository, open that checkout and run `git pull --ff-only` to get the latest version. If you used the original installer, read the [migration notes](docs/governance.md#migrate-from-the-original-installer) before connecting an existing vault.

Preview the installation, then run it after confirming the destination. The example installs the CLI, MCP support, and the Personal vault under `~/Brain`. The bootstrap preserves existing vault files.

```bash
export BRAIN_HOME="$HOME/Brain"
./scripts/bootstrap-macos.sh --home "$BRAIN_HOME" --scope Personal --dry-run
./scripts/bootstrap-macos.sh --home "$BRAIN_HOME" --scope Personal
export PATH="$BRAIN_HOME/.brain-venv/bin:$PATH"
brain --help
brain search Personal Knowledge
```

To install elsewhere, replace `$HOME/Brain` in the first line with a dedicated folder outside the source checkout. Use the vault paths under that folder in the following steps. In a new Terminal window, repeat the `BRAIN_HOME` and `PATH` exports to use the short `brain` command.

### 3. Open the Personal vault

1. In Obsidian, choose **Open folder as vault**, select `~/Brain/Personal`, and open `Home.md`. To use the bundled note templates, enable the **Templates** core plugin.
2. In Terminal, run `brain cursor Personal`. In Cursor, open `~/Brain/Personal` as its own workspace, reload an existing window if needed, and check that the **brain** MCP server appears in settings.

### 4. Set up Enterprise when needed

Use an organization-approved device and account. Run the same bootstrap commands with `--scope Enterprise`, then run `brain cursor Enterprise` and open `~/Brain/Enterprise` in a separate Obsidian vault and Cursor workspace. To use local promotion on that device, initialize both vaults under the same Brain home. Follow the [Azure DevOps setup guide](docs/azure-devops.md) to connect Repos, Boards, and Wiki or submit a reviewed draft pull request.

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
