# GRBRK AI Brain: the how-to

Step by step, with real commands and real output. Every example here was run on a fresh install with made-up sample content: a fictional company called Contoso and a few generic notes. Copy the commands, swap in your own content.

## The idea in one picture

```mermaid
flowchart LR
    subgraph Personal["Personal brain (yours)"]
        P1[Write in Obsidian] --> PV[(Personal vault)]
        P2[brain capture / Cursor /capture] --> PV
    end
    subgraph Enterprise["Enterprise brain (work, approved device)"]
        E1[Write in Obsidian] --> EV[(Enterprise vault)]
        E2[brain capture Enterprise] --> EV
    end
    PV -- "stage, review, APPROVE in a terminal" --> AP[Enterprise 01-Approved-Prompts]
    AP --> EV
    AP -- "brain ado pr, SUBMIT in a terminal" --> PR[Azure DevOps draft PR]
    PR --> RV[Your team reviews and merges]
```

- **Two vaults, never mixed.** Personal is yours. Enterprise is for work, on an approved device. Each opens as its own Obsidian vault and its own Cursor window, and each Brain MCP server can only see its own vault.
- **Markdown is the truth.** Notes are plain `.md` files. Obsidian edits them, Cursor reads them, the `brain` CLI searches and governs them. There's no hidden database of your notes.
- **Nothing leaves without you.** Moving a note from Personal to Enterprise needs you to type `APPROVE <id>` in a terminal. Sending it to Azure DevOps needs a second `SUBMIT <id>`. No agent can do either for you.

## Which brain does this go in?

| It's... | Put it in |
| --- | --- |
| Your own ideas, prompts, frameworks, learning, side projects | Personal |
| Anything about your employer: systems, decisions, standards, people, data | Enterprise |
| Something you made yourself that the team should have (a prompt, a checklist, a template) | Write it in Personal, then promote it (guide 4) |
| Secrets, passwords, keys, customer or patient data, anything regulated | Neither. Keep it out of both |

## The guides

| # | Guide | You'll learn |
| --- | --- | --- |
| 1 | [Set up](01-setup.md) | Install, open the vaults, put `brain` on your path, check it works |
| 2 | [The Personal brain](02-personal-brain.md) | Every way to get notes in, find them, link them and keep them clean |
| 3 | [The Enterprise brain](03-enterprise-brain.md) | The same for work knowledge, plus restricted notes and Azure DevOps read access in Cursor |
| 4 | [Promote a note from Personal to Enterprise](04-promote.md) | Make a note portable, stage it, review it, approve it, copy it |
| 5 | [Push to Azure DevOps](05-push-to-ado.md) | Preview, sign in, submit one approved note as a draft PR, recover from problems |
| 6 | [Get the most from each brain](06-get-the-most.md) | Daily, weekly and monthly habits, Cursor commands, and the skills flow |
| 7 | [Command reference](07-command-reference.md) | Every command, every option, sample output |
| 8 | [Troubleshooting](08-troubleshooting.md) | Every error message and what to do about it |

New here? Do 1, 2 and 4 in order. That's about 20 minutes and you'll have used every core command once.
