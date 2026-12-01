# 8. Troubleshooting

Find the message you got, then do what the right column says. Every message here is real `brain` output.

## Notes and search

| Message | Why | Fix |
| --- | --- | --- |
| `Choose an existing Markdown note outside the publishing queue.` | The path is wrong, doesn't end in `.md`, or points into the old `10-Publish-Queue` | Use the path relative to the vault, like `01-Prompts/Name.md`. Copy it from `brain search` output |
| `Use a relative path within the selected vault.` | The path starts with `/` or contains `..` | Drop the vault folder and anything above it |
| `Hidden paths and control characters are disallowed.` | A folder or file name starts with `.` | Use a normal folder |
| `Restricted notes are excluded from retrieval.` | The note is `classification: restricted` | Working as intended. Change the classification in Obsidian if it shouldn't be hidden |
| `Invalid FTS5 expression. Try a quoted phrase.` | Stray quotes or symbols in the search | Wrap the phrase: `brain search Personal '"exact words"'` |
| `Use a nonempty search up to 512 characters and a limit of 1–50.` | Empty search or `--limit` over 50 | Shorten it or lower the limit |
| `This Python installation needs SQLite FTS5.` | The Python in `.brain-venv` lacks full-text search | Rerun `python3 scripts/install.py` with a Python from python.org or Homebrew |
| `Supply a title of 1–160 characters.` | Empty or very long `capture` title | Give it a short title in quotes |
| `Markdown exceeds the 256 KiB limit.` | The note is too big | Split it into smaller notes |
| `Markdown must be UTF-8.` | The file was saved in another encoding | Re-save it as UTF-8 |
| `Choose a different note with a valid Obsidian link path.` | Linking a note to itself, or a name with `[ ] | # \` | Pick a different target, or rename the note |
| `Personal vault is missing. Run brain init.` | The vault folder isn't under the Brain home | `brain init`, or check `--home` / `BRAIN_HOME` |
| `Audit limit must be 1–200.` | `--limit` too high | Use 200 or less |

## Promotion

| Message | Why | Fix |
| --- | --- | --- |
| `Use a standalone, sanitized note with classification: portable.` | The note isn't marked portable | Set `classification: portable` after cleaning it up ([guide 4](04-promote.md#step-1-make-the-note-portable)) |
| `Remove potential sensitive values before staging.` | It has an email, password, token, key, or text like `secret:` | Remove the value. Don't just mask it |
| `Remove links, embeds, and HTML before staging.` | `[[links]]`, `[text](url)`, images, URLs or HTML | Write it out in plain text |
| `Use unique, plain scalar frontmatter fields for portable Markdown.` | A field appears twice, or a value starts with a quote, bracket or symbol | One `name: value` per line, plain values |
| `Remove hidden control characters before review.` | Invisible characters pasted in from somewhere | Retype the affected lines, or paste as plain text |
| `Use the full 64-character SHA-256 candidate ID.` | The ID was cut short | Copy the whole ID from `brain stage` |
| `Unknown candidate. Stage it first.` | That ID was never staged here | Run `brain stage` on the note |
| `Approval requires an interactive terminal.` | Run by a script, an agent, or with piped input | Run it yourself in Terminal |
| `Candidate was not approved.` | The typed phrase didn't match | Type `APPROVE` and the full ID exactly |
| `Candidate was rejected. Edit the note and stage a new snapshot.` | That snapshot was rejected | Change the note, stage again, approve the new ID |
| `Approve the exact candidate in a terminal before copying.` | `publish-local` before `approve` | Run `brain approve ID` first |
| `Destination already exists with different content.` | Someone changed the copy in `01-Approved-Prompts` | Don't edit promoted notes. Restore it or promote a new version |

## Azure DevOps

| Message | Why | Fix |
| --- | --- | --- |
| `Approve the candidate before opening a pull request.` | The note wasn't approved | Do [guide 4](04-promote.md) first |
| `Run brain publish-local and verify the enterprise copy.` | Approved but not copied, or the copy was changed | `brain publish-local ID` |
| `Sign in with Azure CLI for the approved tenant first.` | No Azure CLI or no sign-in | Install Azure CLI and run `az login --tenant <tenant>` |
| `Publish only to a verified private Azure DevOps project.` | The project is public or the name is wrong | Use the private project |
| `Repository is unavailable in the selected private project.` | Wrong repository name, or it's disabled | Check the name in Azure DevOps |
| `Target branch does not exist.` | The `--target` branch isn't there | Create it, or pick another with `--target` |
| `Azure DevOps returned HTTP 401` / `403` | Expired sign-in or missing permission | `az login` again; ask your admin for branch and PR rights on the repo |
| `Use a valid Azure DevOps organization name.` | Typo, or you used the full URL | Just the name: `contoso`, not `https://dev.azure.com/contoso` |
| `Azure DevOps submission was not approved.` | The typed `SUBMIT` phrase didn't match | Type `SUBMIT` and the full ID exactly |
| A timeout or network error midway | The connection dropped | Check Azure DevOps, then rerun the same command; it reuses its own branch or PR |

## Cursor and the installer

| Symptom | Fix |
| --- | --- |
| No `brain` server in Cursor | Open the vault folder itself (`~/Brain/Personal`), not `~/Brain`. Restart Cursor. Check the vault's `.cursor/mcp.json` |
| `capture` shows up when you didn't want it | You're still on the original installer's entry. Rerun `python3 scripts/install.py` to migrate |
| `capture` is missing when you want it | Rerun the installer with `--personal-capture`, or `brain cursor Personal --replace-brain --allow-capture`, then restart Cursor |
| `/capture` in a project window wrote to the repo, not the vault | Project windows don't have the Brain. Use `brain capture` from there ([guide 2](02-personal-brain.md#way-4-from-another-projects-cursor-window)) |
| Skills don't show up | Check Node.js is installed and `~/Code/skills-mcp` exists. If the clone failed you may need access to the skills repository. Rerun the installer |
| Agent ignores the skills | Restart the agent session. Check `~/.claude/CLAUDE.md` has the `ia-skills` section |
| Anything else | Read `~/Brain/INSTALL-REPORT.md`, fix what it names, rerun the installer. Backups are in `~/Brain-backups/` |

Still stuck? Run the failing command again and keep the exact message. Every `brain` error is meant to tell you the next step.
