# 3. The Enterprise brain

Work knowledge: context, architecture, standards, projects, decisions, governance. Same tools as Personal, with tighter defaults. Use it only on a company-approved device and account, with AI services your company approves. Local files don't mean local AI: Cursor can send note content to a model.

Sample content used here: a fictional company, Contoso, and a decision to ship new services behind feature flags.

## What's different from Personal

| | Personal | Enterprise |
| --- | --- | --- |
| Cursor can write notes | if you chose it | no, unless installed with `--enterprise-capture` (not recommended) |
| Where `capture` puts notes | `05-Ideas/` | `04-Projects/` |
| Cursor commands | think, recall, capture, reflect, spec, close, audit, promote | work, recall, capture, reflect, spec, execute, close, audit |
| Receives promoted notes | no | yes, in `01-Approved-Prompts/` (guide 4) |
| Azure DevOps | never | read access in Cursor, and draft PRs for approved notes |

## Get notes in

### Way 1: write it in Obsidian

Open the Enterprise vault, pick the folder, insert a template (Decision, Note, Prompt, Specification), and set `classification: enterprise`.

Example, `07-Decision-Records/Feature-Flags.md`:

```markdown
---
classification: enterprise
version: 1
---

# Decision: new services ship behind a feature flag

## Context

Two releases this quarter needed a hotfix within a day of launch.

## Decision

Every new service ships behind a flag that stays on for two weeks before the flag is removed.

## Consequences

Slightly more code to clean up. Rollback becomes a config change, not a deploy.

## Provenance

Architecture review, 2026-12-01. Owner: platform team.
```

### Way 2: capture from the terminal

```bash
printf 'Decision: new services ship behind a feature flag for two weeks.\nOwner: platform team. Source: architecture review, 2026-12-01.\n' \
  | brain capture Enterprise "Feature flags for new services" --classification enterprise
```

```text
04-Projects/feature-flags-for-new-services-96c905b579e8.md
```

This is the way to get decisions from a project repo's Cursor window into the Enterprise brain: have the agent write the note, then run this command. See [guide 2, way 4](02-personal-brain.md#way-4-from-another-projects-cursor-window).

### Way 3: promote something you wrote in Personal

For prompts, checklists and templates you made yourself that the team should have. That's [guide 4](04-promote.md). Promoted notes land in `01-Approved-Prompts/`, named by their ID.

## Keep sensitive notes out of reach: `restricted`

A note marked `classification: restricted` stays in the vault but is invisible to search, recall, reflect and the Cursor tools.

```markdown
---
classification: restricted
version: 1
---

# Vendor pricing sheet
```

```bash
brain search Enterprise pricing
```

```json
[]
```

```bash
brain recall Enterprise 03-Standards/Vendor-Pricing.md
```

```text
brain: Restricted notes are excluded from retrieval.
```

Use it for anything you need to keep but never want an agent to read. For truly regulated data, the rule is still: keep it out of the vault entirely.

## Find, check and tidy

Exactly as in Personal:

```bash
brain search Enterprise '"feature flag"'
brain recall Enterprise 07-Decision-Records/Feature-Flags.md
brain classify Enterprise 07-Decision-Records/Feature-Flags.md
brain link Enterprise 04-Projects/feature-flags-for-new-services-96c905b579e8.md 07-Decision-Records/Feature-Flags.md
brain reflect Enterprise
brain audit Enterprise
```

The Enterprise audit also records promotions arriving (`publish-local`) and every Azure DevOps attempt (`ado-intent`, `ado-open`, `ado-failed`).

## Read Azure DevOps from Cursor (optional, needs company approval)

This lets the Enterprise Cursor window read your repos, work items and Wiki, so `/work` can cite them. It's read-only and separate from publishing.

**Option A: Microsoft's remote server** (your admin provisions an Entra app first). Merge this into `~/Brain/Enterprise/.cursor/mcp.json`, next to the `brain` entry:

```json
{
  "mcpServers": {
    "ado": {
      "type": "http",
      "url": "https://mcp.dev.azure.com",
      "auth": {"CLIENT_ID": "${env:ADO_MCP_CLIENT_ID}"},
      "headers": {"X-MCP-Toolsets": "repos,wit,wiki", "X-MCP-Readonly": "true"}
    }
  }
}
```

Set `ADO_MCP_CLIENT_ID` in Cursor's environment, reload Cursor and sign in when asked.

**Option B: Microsoft's local server**, if your company approves it instead. Generate the entry with the exact approved version:

```bash
brain ado mcp-example contoso --version 2.2.1
```

```json
{
  "mcpServers": {
    "ado": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@azure-devops/mcp@2.2.1", "contoso", "-d", "core", "repositories", "work", "work-items", "wiki"]
    }
  }
}
```

Merge only the `ado` entry. Read-only access comes from your Azure DevOps permissions, so use an identity that can only read.

Check it in the Enterprise window:

```text
Using the ado tools, show me the title of work item 1234 and the README of the enterprise-brain repo. Don't change anything.
```

## Cursor commands in the Enterprise window

| Command | Use |
| --- | --- |
| `/work` | Work from Enterprise notes and Azure DevOps read tools; cite the work item, repo path or Wiki page |
| `/recall` | Search, then read only the relevant notes, with paths |
| `/spec` | Draft a specification with scope and acceptance criteria |
| `/execute` | Draft a work-item proposal for your review. It never creates the item itself |
| `/capture` | Propose a note; saved only if capture is on and you ask |
| `/reflect`, `/audit`, `/close` | Tidy up, review history, record outcomes |

## Rules of thumb

- **Approved device and account only.** If you're not sure the device or the AI service is approved, don't put work knowledge in it.
- **Nothing flows back to Personal.** Never copy Enterprise content into the Personal vault.
- **Cite sources** in every decision: the meeting, the work item, the document.
- **Agents propose, people decide.** `/execute` drafts; you create the work item. Approvals and PRs are terminal steps only you can do.

Next: [promote a note](04-promote.md).
