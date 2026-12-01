# Skills: the AI build flow

The Brain holds what you know. The skills hold how the work gets done. The installer can add both. The skills come from the [IA-SKILS-MCP](https://github.com/Rla102277/IA-SKILS-MCP) repository, cloned to `~/Code/skills-mcp`.

> IA-SKILS-MCP may be private. If the clone fails, the installer says so, finishes the Brain anyway, and you can ask the owner for access or point `--skills-repo` at your own copy.

## What gets installed

| Where | What |
| --- | --- |
| `~/.agents/skills/` | 66 skills, linked into Claude Code, Codex, OpenCode, Gemini CLI and Cursor. Skills you already have from elsewhere (for example `npx skills`) are left alone; this repo's own skills are refreshed on every run |
| `~/.claude/CLAUDE.md` (and Codex, OpenCode, Gemini instruction files if present) | The skill rules: which skill to use for which kind of work, between `ia-skills` markers. Other sections are kept |
| `~/.cursor/mcp.json` and Claude Code | Two MCP servers: `ia-skills` (the 66 skills) and `ia-data-skills` (87 data engineering skills), with `find_skill`, `load_skill`, `list_job_types` and friends |

## The packs

| Pack | Skills | Use it for |
| --- | --- | --- |
| design | design-bakeoff, impeccable, design-taste-frontend, ui-ux-pro-max, frontend-design, emil-design-eng, vercel-react-best-practices, vercel-composition-patterns, web-design-guidelines, webapp-testing, jury, awwwards, accessibility-review, design-critique, design-handoff, design-system, research-synthesis, user-research, ux-copy | Any screen, page or app, from direction to polish to browser test |
| engineering | orchestration, orca-cli, test-driven-development, systematic-debugging, verification-before-completion, requesting/receiving-code-review, security-and-hardening, supabase, Matt Pocock's planning and review skills (grill-me, to-spec, to-tickets, wayfinder, handoff, code-review, pr, retro and more) | Building with discipline, alone or with Orca workers |
| judgment | one-action, ship-at-eighty, replan, change-course, make-the-call, read-the-room | The calls that decide whether work lands |
| writing | humanizer | Any prose before it goes out |
| meta | code-audit, skill-creator | Auditing a codebase first, making new skills |
| factory | run-job | Tracked work with gates: site-rework, bake-off, writing, new-skill |
| data (separate server) | The Data Engineering Factory: architecture docs, reverse engineering, modernization, dbt, SQL, modeling, pipelines, platforms, quality and ops, with The Data Warrior doctrine | Data work. Add `--data-skills` to also put these in the agents' skill folders |

## How the flow runs

- **Any task:** the agent calls `find_skill` with the task in plain words, loads the best match and says which skill it used.
- **A design decision:** "run a bake-off on the home page." `design-bakeoff` builds five directions with impeccable and design-taste-frontend, using the same copy and images for every build. It judges them with neutral tools against the live page as the control, then gives you a blind A/B sheet with the key in a separate file. You pick before seeing which skill made what. The winner goes into DESIGN.md.
- **Work that needs sign-off:** `run-job` puts it on the factory line. Each stage names its skill, the files it must leave and its gate (test, review or human). Agents stop at human gates and only your words approve.
- **Judgment calls:** scope creeping, `one-action`; polishing forever, `ship-at-eighty`; facts changed, `replan`; method failing, `change-course`; need a yes, `make-the-call`; stuck for reasons outside the work, `read-the-room`.
- **Before anything ships:** `humanizer` on prose, impeccable polish, `web-design-guidelines`, and `webapp-testing` screenshots at 390 and 1440.

## Keep it updated

Run the installer again. It pulls the skills repo, rebuilds, refreshes the repo's own skills and leaves everything else alone.

The Brain and the skills are separate on purpose. The Brain MCP servers only see their own vault. The skills never read your vaults unless you ask an agent to use both.
