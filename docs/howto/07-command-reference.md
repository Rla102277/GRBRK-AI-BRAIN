# 7. Command reference

Every `brain` command. All take the global option `--home PATH` (default `~/Brain`, or `$BRAIN_HOME`), placed before the command: `brain --home /path search Personal x`.

`SCOPE` is `Personal` or `Enterprise`. Note paths are relative to the vault, use forward slashes and end in `.md`. `ID` is the full 64-character SHA-256 from `brain stage`.

## Setup

| Command | Does | Example output |
| --- | --- | --- |
| `brain init [--scope SCOPE]...` | Creates missing vault folders and template files. Never overwrites | `{"home": "/Users/you/Brain", "vaults": ["Personal", "Enterprise"]}` |
| `brain cursor SCOPE [--allow-capture] [--replace-brain]` | Writes the vault's `.cursor/mcp.json` Brain entry. `--allow-capture` turns on Cursor writes; `--replace-brain` replaces an existing entry and keeps others | `/Users/you/Brain/Personal/.cursor/mcp.json` |
| `brain mcp SCOPE [--allow-capture]` | Runs the Brain MCP server over stdio (Cursor starts this for you) | |

Rerunning `python3 scripts/install.py` does all of setup in one step.

## Get notes in

| Command | Does | Example |
| --- | --- | --- |
| `brain capture SCOPE "TITLE" [--classification C] < text` | New note from standard input. Personal: `05-Ideas/`. Enterprise: `04-Projects/`. Up to 256 KB. Default classification `unclassified` | `printf 'text' \| brain capture Personal "Weekly review ritual" --classification personal` → `05-Ideas/weekly-review-ritual-58d9ac11a913.md` |
| `brain link SCOPE FROM TO` | Adds `- [[TO]]` to the end of FROM, once | `brain link Personal 05-Ideas/a.md 01-Prompts/b.md` → `[[01-Prompts/b]]` |

Classifications: `unclassified`, `personal`, `enterprise`, `portable`, `restricted`.

## Find things

| Command | Does | Example |
| --- | --- | --- |
| `brain search SCOPE QUERY [--limit N]` | Full-text search, up to 50 results (default 20). Skips hidden folders and `restricted` notes | `brain search Personal '"meeting notes"'` |
| `brain recall SCOPE PATH` | Prints one note. Refuses `restricted` notes | `brain recall Personal 01-Prompts/Meeting-to-Decisions.md` |
| `brain classify SCOPE PATH` | Prints the note's classification | `personal` |

Search syntax (SQLite FTS5):

| You type | Finds |
| --- | --- |
| `decisions` | notes containing the word |
| `'"meeting notes"'` | the exact phrase (keep the single quotes around the double quotes in your shell) |
| `'decision*'` | words starting with `decision` |
| `'review AND checklist'`, `'prompt OR framework'`, `'review NOT code'` | boolean combinations |
| `'NEAR(flag rollback, 10)'` | both words within 10 words of each other |

## Keep it clean

| Command | Does |
| --- | --- |
| `brain reflect SCOPE` | Counts notes, lists unclassified notes and exact duplicate bodies (up to 50 each) |
| `brain audit SCOPE [--limit N]` | Local history, newest first, up to 200 (default 50): capture, link, stage, approve, reject, publish-local, ado-intent, ado-open, ado-failed |

## Promote (Personal to Enterprise)

| Command | Does | Needs |
| --- | --- | --- |
| `brain stage PATH` | Snapshots a Personal note and prints its ID | `classification: portable`, no links, no sensitive values, simple frontmatter |
| `brain review ID` | Shows the snapshot, its source and decision (`staged`, `approved`, `rejected`) | |
| `brain approve ID` | Shows the full snapshot; you type `APPROVE ID` | an interactive terminal |
| `brain reject ID` | Same, with `REJECT ID`. Rejected snapshots can't be approved | an interactive terminal |
| `brain publish-local ID` | Copies the approved snapshot to `Enterprise/01-Approved-Prompts/ID.md` | approval |

## Azure DevOps

| Command | Does |
| --- | --- |
| `brain ado pr ID --organization ORG --project PROJECT --repository REPO [--target BRANCH]` | Dry run: shows the repository, target, branch and path. Sends nothing |
| `... --execute` | Shows everything again, you type `SUBMIT ID`, then it pushes one file and opens a draft PR. Needs `az login`, a private project and an existing target branch |
| `brain ado mcp-example ORG --version X.Y.Z` | Prints a Cursor config entry for Microsoft's local Azure DevOps MCP server |

## Cursor tools (Brain MCP server)

| Tool | Always | Only with capture on |
| --- | --- | --- |
| `search`, `recall`, `classify`, `reflect`, `audit`, `bootstrap` | yes | |
| `capture`, `link` | | yes |
| `promote` (stages a note) | | yes, Personal only |

No Cursor tool can approve, reject, copy to Enterprise or push to Azure DevOps.

## Cursor commands (in the vault windows)

| Command | Personal | Enterprise |
| --- | --- | --- |
| `/think` | yes | |
| `/work` | | yes |
| `/recall`, `/capture`, `/reflect`, `/spec`, `/close`, `/audit` | yes | yes |
| `/promote` | yes | |
| `/execute` | | yes |

## Installer

`python3 scripts/install.py [options]`. See [INSTALL.md](../../INSTALL.md#options) for every option.
