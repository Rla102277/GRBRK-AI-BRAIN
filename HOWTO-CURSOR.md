# GRBRK AI Brain: how to use it with Cursor

Two vaults hold what you know: Personal and Enterprise, each its own Obsidian vault and its own Cursor window. The skills hold how the work gets done: design, bake-offs, engineering, judgment and writing. This guide covers getting both running in Cursor and using them every day. For every terminal command, step by step with sample output, see [docs/howto](docs/howto/README.md).

## 1. Get the repository

Install Cursor from https://cursor.com/download if needed. In Cursor, open the command palette (Cmd+Shift+P on macOS, Ctrl+Shift+P on Windows), choose **Git: Clone**, enter the URL below and pick `~/Code` as the folder:

```text
https://github.com/Rla102277/GRBRK-AI-BRAIN.git
```

Open the cloned `GRBRK-AI-BRAIN` folder. Already have a checkout? Run `git pull --ff-only` in it first.

## 2. Install

**Through Cursor Agent:** open Agent chat in the repository and type `/install-grbrk`. If the command isn't offered, paste:

```text
Read .cursor/commands/install-grbrk.md and follow it.
```

The agent shows you the plan first (`--dry-run`), asks whether Cursor may save notes in Personal and whether to install the skills, then runs the installer and reports every check. Review each terminal action before approving it.

**Or in the terminal**, from the repository:

```bash
python3 scripts/install.py            # macOS / Linux
py -3 scripts\install.py              # Windows
```

If Git, Python or Node is missing, use `Install-GRBRK.command` (macOS) or `Install-GRBRK.ps1` (Windows) in a real terminal instead; they ask before installing anything. Full details and options: [INSTALL.md](INSTALL.md), [INSTALL-WINDOWS.md](INSTALL-WINDOWS.md).

The installer backs up your vaults first, never overwrites notes, migrates settings from the original installer, and writes `~/Brain/INSTALL-REPORT.md`. Run it again any time; it only changes what's needed.

## 3. Open your brains

Open each vault as a **separate** Cursor window (File > Open Folder), and the same two folders as separate vaults in Obsidian (**Open folder as vault**). Never open the parent `Brain` folder as one workspace.

| Vault | macOS | Windows |
| --- | --- | --- |
| Personal | `~/Brain/Personal` | `%USERPROFILE%\Brain\Personal` |
| Enterprise | `~/Brain/Enterprise` | `%USERPROFILE%\Brain\Enterprise` |

Restart Cursor after installing. Use Enterprise only on an approved device with approved AI services. Local files don't mean local inference: Cursor can send note content to a model.

## 4. Check the MCP servers

Open Cursor Settings > MCP (the name varies by version). In each vault window you should see:

| Server | Tools | Notes |
| --- | --- | --- |
| `brain` | search, recall, classify, reflect, audit, bootstrap | Only this vault. Read-only by default |
| `brain` with capture on | the above plus capture, link (and promote in Personal) | Only if you chose it |
| `ia-skills` | find_skill, load_skill, read_skill_file, list_skills, list_packs, list_job_types | If you installed the skills |
| `ia-data-skills` | the same tools, for the data engineering skills | If you installed the skills |

Try this in the Personal window:

```text
Use the brain search tool to look for "Home". Cite the note paths. Don't change anything.
```

And this anywhere:

```text
Use ia-skills find_skill for "run a design bake-off on a landing page" and tell me which skill it picks.
```

To change capture later, rerun the installer with or without `--personal-capture`, or run:

```bash
~/Brain/.brain-venv/bin/brain --home ~/Brain cursor Personal --replace-brain --allow-capture   # on
~/Brain/.brain-venv/bin/brain --home ~/Brain cursor Personal --replace-brain                   # off
```

## 5. Daily use: the vaults

Start each task by searching the vault. Ask the agent to follow the vault's AGENTS.md and cite note paths. Capture durable decisions with their sources.

| Command | Vault | Use |
| --- | --- | --- |
| `/think` | Personal | Develop an idea from related notes, assumptions kept apart from facts |
| `/recall` | both | Search, then read only the relevant notes, with paths |
| `/capture` | both | Propose a note; it's saved only when you ask (and capture is on) |
| `/reflect` | both | Find duplicates and unclassified notes |
| `/spec` | both | Draft a specification with acceptance criteria |
| `/close` | both | Record outcomes, open items and links |
| `/audit` | both | Review Brain audit events |
| `/promote` | Personal | Prepare a portable note and stage it for review |
| `/work` | Enterprise | Work from Enterprise notes and approved Azure DevOps read tools |
| `/execute` | Enterprise | Draft a work-item proposal for your review |

If a command isn't offered, ask the agent to read the matching file in the vault's `.cursor/commands/` and follow it.

## 6. Daily use: the skills

The skill rules tell every agent to call `find_skill` before real work, load the best match and say which one it used. You can also name a skill directly or use it as a slash prompt. Full list: [docs/skills.md](docs/skills.md).

| You say | What runs |
| --- | --- |
| "Rework this site" / "audit this codebase first" | `code-audit`, then the design stack. As a tracked job: `job-site-rework` |
| "Run a bake-off on the home page" | `design-bakeoff`: five directions built by impeccable and design-taste-frontend, judged against the live page, blind A/B sheet, key in a separate file. You pick first, then open the key |
| "Build this feature" | Matt Pocock's flow (grill-me, to-spec, to-tickets), then TDD, debugging and verification. With Orca: `orchestration` and `delegate` workers |
| "This is getting too big" / "is it good enough to ship" | `one-action`, `ship-at-eighty` |
| "The requirements changed" / "this approach isn't working" | `replan`, `change-course` |
| "Write the recommendation" / "why is this stuck" | `make-the-call`, `read-the-room` |
| "Clean up this copy" | `humanizer` |
| Any data engineering task | the `ia-data-skills` server (dbt, SQL, modeling, pipelines, architecture docs) |
| "Start a job" / "what's next on JOB-0002" | `run-job`: stages, evidence and gates. Agents stop at every human gate |

The Brain and the skills stay separate: a skill never reads your vault unless you ask the agent to use both.

## 7. Personal to Enterprise: promote one note

Sanitize the note by hand, check IP and policy, and set `classification: portable` in its frontmatter. Then, in a terminal on an approved device:

```bash
export PATH="$HOME/Brain/.brain-venv/bin:$PATH"
brain stage 01-Prompts/MyPrompt.md          # prints the SHA-256 digest
brain review DIGEST
brain approve DIGEST
brain publish-local DIGEST                  # copies into the local Enterprise vault
```

Windows: use `$HOME\Brain\.brain-venv\Scripts\brain.exe`. Nothing goes to Azure DevOps here. Basic checks are not DLP. Never copy corporate information back to Personal.

## 8. Azure DevOps (optional)

Only after company approval, from the Enterprise environment. Follow [docs/azure-devops.md](docs/azure-devops.md). `brain ado pr DIGEST --organization ORG --project PROJECT --repository REPO` previews the destination without signing in. `--execute` asks for a second terminal approval and submits one file as a draft PR. Nothing is pushed automatically.

## 9. Troubleshooting

- **First stop:** `~/Brain/INSTALL-REPORT.md`, then run the installer again. It only fixes what's off.
- **Brain server missing in Cursor:** make sure you opened the vault folder itself, not `~/Brain`; check `.cursor/mcp.json` in the vault; restart Cursor.
- **The `brain` server shows capture when you didn't want it:** it's still on the original installer's entry. Run the installer; it migrates it.
- **Skills missing:** check Node.js is installed and the skills repo cloned to `~/Code/skills-mcp`. If the clone failed, you may need access to the skills repository. Rerun after fixing.
- **Agent ignores the skills:** restart the agent session; check `~/.claude/CLAUDE.md` has the `ia-skills` section.
- **Windows script blocked:** contact your administrator; don't bypass policies.
- **Search fails:** the Python in `~/Brain/.brain-venv` needs SQLite FTS5. Rerun the installer; it rebuilds a broken environment and keeps the old one aside.
- **Don't** upload vaults, audit logs, secrets or corporate records to this public repository.

## Status

The installer, the migration from the original installer and the skills install are tested on fresh and existing setups on Linux, and CI runs the install on macOS and Linux. The macOS launcher, Windows, live Azure DevOps authentication and Cursor's own MCP settings screen have not been tested end to end.
