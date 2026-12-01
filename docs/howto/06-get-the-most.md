# 6. Get the most from each brain

The tools are simple. The value comes from habits: putting the right things in, asking the brain first, and closing the loop when work is done. This guide is the playbook.

## The Personal brain, folder by folder

| Folder | Put in it | Example |
| --- | --- | --- |
| `00-Identity` | Who you are and how you work: role, strengths, values, writing voice, what you're aiming at | "How I like feedback," "My writing rules" |
| `01-Prompts` | Prompts that worked, cleaned up so you can reuse them | "Meeting notes to decisions" |
| `02-Knowledge` | What you learned: book notes, course notes, how-tos | "SQL window functions, the parts I forget" |
| `03-Frameworks` | Mental models and checklists you apply | "Code review checklist," "Pre-mortem questions" |
| `04-Agents` | Instructions you give AI agents over and over | "Research assistant brief" |
| `05-Ideas` | The inbox. Quick captures land here | "Weekly review ritual" |
| `06-Projects` | One note per personal project: goal, status, next step, links | "Garden planner app" |
| `07-Conversations` | Summaries of AI chats worth keeping, with the takeaway on top | "What I learned comparing three note apps" |
| `08-Decisions` | Personal decisions, with context and why | "Chose a standing desk: why and what I'd change" |
| `09-Templates` | Note, Decision, Prompt, Specification | |

Fill `00-Identity` first. Agents that read it before they work give you answers that fit you.

## The Enterprise brain, folder by folder

| Folder | Put in it | Example |
| --- | --- | --- |
| `00-Context` | The org, teams, glossary, who owns what | "Contoso glossary," "Team map" |
| `01-Approved-Prompts` | Promoted notes only (guide 4); don't hand-edit | the code review checklist |
| `02-Architecture` | Systems, diagrams, interfaces, data flows | "Order service overview" |
| `03-Standards` | Coding, naming, security, review standards | "API naming standard" |
| `04-Projects` | One note per project: goal, scope, status, decisions, links to work items | "Checkout redesign" |
| `05-Data-Governance` | Data owners, definitions, retention, quality rules | "Customer table definitions" |
| `06-AI-Governance` | Approved AI tools, usage rules, review steps | "Which AI tools are approved for what" |
| `07-Decision-Records` | One decision per note: context, decision, consequences, source | "New services ship behind feature flags" |
| `08-Agents` | Approved agent instructions for team work | "Release notes drafter" |
| `09-Templates` | Same four templates | |

Fill `00-Context` and `03-Standards` first. That's what makes every later answer fit your workplace.

## Daily: ask the brain first

Start every AI task in the right vault's Cursor window with a recall. In Cursor:

```text
/recall what do we already have on feature flags? Cite paths, then tell me what's missing.
```

Then do the work. Before you close the window:

```text
/close record what we decided, what's still open, and the sources. Show me the note before saving.
```

The daily loop in Personal:

| Moment | Do |
| --- | --- |
| A thought you don't want to lose | `brain capture Personal "title"` or `/capture` |
| Starting something | `/think` on the idea: it pulls related notes and separates assumptions from facts |
| Planning something real | `/spec`: scope and acceptance criteria |
| Finishing | `/close`: outcome, open items, links |

The daily loop in Enterprise:

| Moment | Do |
| --- | --- |
| Starting a task | `/work` with the work item: it reads Enterprise notes and Azure DevOps |
| A decision is made | Decision template in `07-Decision-Records`, with the source |
| Work needs a ticket | `/execute`: it drafts the work item; you create it |
| Finishing | `/close` |

## Weekly: 15 minutes per vault

```bash
brain reflect Personal          # unclassified notes and duplicates
brain reflect Enterprise
brain audit Personal --limit 20 # what changed this week
```

1. **Classify** every real note in the `unclassified` list.
2. **Merge or delete** anything in `duplicates`.
3. **Empty `05-Ideas`**: move each idea to a project, a framework or the bin.
4. **Link** related notes: `brain link Personal <from> <to>`, or `[[` in Obsidian.
5. **Promote one thing**: the best prompt or checklist you made this week ([guide 4](04-promote.md)).

## Monthly

- **Prune.** Delete what you'll never use. Smaller vaults give better search results.
- **Refresh identity and context.** Update `00-Identity` and `00-Context` with what changed.
- **Review `restricted`.** Is everything that should be hidden marked? Should anything be removed entirely?
- **Back up.** The installer backs up before every run; you can also run it now: `python3 scripts/install.py --yes --no-skills`. Backups go to `~/Brain-backups/`.
- **Update the tools.** `git pull` in the repo, then rerun the installer.

## Prompts that work well

In a vault's Cursor window:

```text
Search the vault for anything about onboarding. Summarize what we know in five bullets with paths, and list contradictions.
```

```text
/think I want to start a weekly review. Use my notes on habits and reviews. Separate what I've tried from what I'm guessing.
```

```text
Read 00-Identity and 03-Frameworks, then critique this plan the way my frameworks would.
```

```text
/spec Turn 04-Projects/checkout-redesign into a specification with acceptance criteria. Cite the standards it must meet.
```

```text
/reflect then propose classifications for the unclassified notes. Don't change anything until I say which.
```

## The skills flow

If you installed the skills, every agent can also use a library of working skills ([docs/skills.md](../skills.md)). The Brain holds **what you know**; the skills hold **how the work gets done**. They work together.

| You want to | Say | What runs |
| --- | --- | --- |
| Rework a site or app | "Rework this site" | `code-audit` first, then the design stack |
| Decide how something should look | "Run a bake-off on the home page" | `design-bakeoff`: five directions, two design skills, blind pick |
| Build a feature with discipline | "Build this feature" | grill-me, to-spec, to-tickets, then test-driven development |
| Track work with sign-offs | "Start a job" | `run-job`: stages with test, review and human gates |
| Stop scope creep | "This is getting too big" | `one-action` |
| Decide when to ship | "Is this good enough?" | `ship-at-eighty` |
| Adjust after new facts | "The requirements changed" | `replan` |
| Write a recommendation | "Help me make the case" | `make-the-call` |
| Make writing sound human | "Clean this up" | `humanizer` |
| Data engineering work | "Build a dbt model for orders" | the data skills (architecture docs, dbt, SQL, pipelines) |

Combine them:

```text
/recall our API naming standard and the last two decision records about services.
Then use code-audit on this repo against that standard. Write findings to docs/AUDIT.md.
```

```text
Search the Personal vault for my writing rules in 00-Identity, then run this draft through humanizer while keeping those rules.
```

```text
/recall everything on the checkout redesign. Then run a bake-off for the checkout page in the standard format.
Record the pick as a decision in 07-Decision-Records when I choose.
```

When the work produces a decision, put it in the right vault: `/close` in the vault window, or `brain capture` from a project window ([guide 2, way 4](02-personal-brain.md#way-4-from-another-projects-cursor-window)).
