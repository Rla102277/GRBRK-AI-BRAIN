# 2. The Personal brain

Your own knowledge: prompts you've refined, frameworks you use, ideas, decisions, what you learned. This guide covers every way to get notes in, find them again, connect them and keep the vault clean.

Sample content used here: a prompt called "Meeting notes to decisions" and an idea called "Weekly review ritual."

## Every note starts with frontmatter

The three lines between `---` matter. `classification` decides what the brain will do with the note.

```markdown
---
classification: personal
version: 1
---

# Meeting notes to decisions
```

| classification | Means | Searchable | Can be promoted |
| --- | --- | --- | --- |
| `unclassified` | Not decided yet (the default for templates and `capture`) | yes | no |
| `personal` | Yours, stays in Personal | yes | no |
| `enterprise` | Work knowledge (use in the Enterprise vault) | yes | no |
| `portable` | Cleaned up and safe to share with work | yes | **yes** (guide 4) |
| `restricted` | Sensitive; hidden from search and recall | **no** | no |

Write it exactly as `classification: personal`, in lowercase, on its own line.

## Get notes in

### Way 1: write it in Obsidian (most of the time)

1. In the Personal vault, open the folder that fits (`01-Prompts` for this example).
2. New note, then **Insert template** > **Prompt**.
3. Fill it in. Set `classification: personal`.

Example, saved as `01-Prompts/Meeting-to-Decisions.md`:

```markdown
---
classification: personal
version: 1
---

# Meeting notes to decisions

## Purpose

Turn raw meeting notes into a short list of decisions, owners and open questions.

## Instructions

Read the notes. List each decision in one line with its owner. List open questions separately. Flag anything that sounds decided but has no owner.
```

### Way 2: capture from the terminal

Good for quick thoughts, or for piping text from another tool. The text comes from standard input and the title is the argument:

```bash
printf 'Weekly review: what moved, what stalled, what I will drop.\n\nSource: my own practice, started Dec 2026.\n' \
  | brain capture Personal "Weekly review ritual" --classification personal
```

```text
05-Ideas/weekly-review-ritual-58d9ac11a913.md
```

The note lands in `05-Ideas/` with frontmatter, a timestamp and `provenance: local-capture` filled in. Leave off `--classification` and it's `unclassified`.

From a file: `brain capture Personal "Title" < draft.md`.

### Way 3: capture from Cursor

If you turned capture on for Personal, in the Personal Cursor window:

```text
/capture
Save a note titled "Retro format" with: start, stop, continue, one thing to try next week.
```

The agent proposes the title and text and saves only when you say so. MCP captures are always `unclassified`, so set the classification afterward in Obsidian.

### Way 4: from another project's Cursor window

A project repo's window doesn't have the Brain. To send something to Personal from there, ask the agent to run the CLI:

```text
Write a short note with what we just decided and the file paths as sources, then run:
brain capture Personal "Decision: <title>" < note.md
Report the path it returns.
```

## Find things

### Search

Full-text search across the vault. Plain words, quoted phrases and boolean operators all work:

```bash
brain search Personal decisions                # any note with the word
brain search Personal '"meeting notes"'        # an exact phrase
brain search Personal 'decision* AND owner'    # prefix match plus AND
brain search Personal 'prompt OR framework' --limit 5
```

```json
[
  {
    "path": "01-Prompts/Meeting-to-Decisions.md",
    "snippet": "…List each [decision] in one line with its [owner]. List open questions separately…"
  }
]
```

Search skips hidden folders, the old publishing queue and `restricted` notes. In Cursor, just ask: "search my brain for decision owners and cite the paths."

### Read one note

```bash
brain recall Personal 01-Prompts/Meeting-to-Decisions.md
```

Paths are always relative to the vault, with forward slashes, ending in `.md`.

### Check a note's classification

```bash
brain classify Personal 01-Prompts/Meeting-to-Decisions.md
```

```text
personal
```

## Connect notes

`link` adds an Obsidian link from one note to another, at the bottom of the first note:

```bash
brain link Personal 05-Ideas/weekly-review-ritual-58d9ac11a913.md 01-Prompts/Meeting-to-Decisions.md
```

```text
[[01-Prompts/Meeting-to-Decisions]]
```

The idea note now ends with `- [[01-Prompts/Meeting-to-Decisions]]`, and Obsidian's graph and backlinks pick it up. Running it twice doesn't add a second link. You can also type `[[` in Obsidian to link as you write.

## Keep it clean

### Reflect: find duplicates and unclassified notes

```bash
brain reflect Personal
```

```json
{
  "indexed": 18,
  "unclassified": [
    "AGENTS.md",
    "Home.md",
    "00-Identity/Index.md",
    "..."
  ],
  "duplicate_count": 0,
  "duplicates": []
}
```

Work the `unclassified` list down: give each real note a classification. Index and template files can stay unclassified. `duplicates` lists notes with identical bodies; merge or delete one.

### Audit: what happened, when

```bash
brain audit Personal --limit 5
```

```json
[
  { "seq": 2, "time": "2026-12-01T16:53:01Z", "scope": "Personal", "action": "link", "digest": null, "detail": null },
  { "seq": 1, "time": "2026-12-01T16:53:01Z", "scope": "Personal", "action": "capture", "digest": null, "detail": null }
]
```

Every capture, link, stage, approve and reject is logged locally, newest first.

## Rules of thumb

- **Search before you write.** The vault's AGENTS.md tells agents the same thing.
- **One idea per note**, with a plain title. The search works on words, so name things the way you'd look for them.
- **Say where it came from.** A `## Provenance` line ("my own practice", "from the X book, chapter 3") makes a note reusable later.
- **Keep secrets out.** No passwords, keys, customer data or anything you'd regret syncing.
- **Never paste work content into Personal.** If it's about your employer, it goes in Enterprise.

Next: [the Enterprise brain](03-enterprise-brain.md), or skip to [promoting a note](04-promote.md).
