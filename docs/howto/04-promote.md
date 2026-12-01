# 4. Promote a note from Personal to Enterprise

You wrote something useful in Personal (a prompt, a checklist, a template) and the team should have it. Promotion takes an exact snapshot of the note, checks it, makes you read and approve it in a terminal, and copies it into Enterprise. The ID of the snapshot is its SHA-256 hash, so what you approved is provably what arrives.

```mermaid
flowchart LR
    A[Personal note<br>classification: portable] --> B[brain stage]
    B --> C[brain review]
    C --> D{brain approve<br>type APPROVE id}
    D -- yes --> E[brain publish-local]
    E --> F[Enterprise 01-Approved-Prompts/id.md]
    D -- no --> G[brain reject<br>type REJECT id]
```

Sample: a code review checklist.

## Step 1: make the note portable

A portable note must stand on its own. Checklist:

- [ ] `classification: portable` in the frontmatter
- [ ] Frontmatter is simple `name: value` lines, each field once, values not starting with quotes, brackets or symbols
- [ ] **No links** of any kind: no `[[wikilinks]]`, no `[text](url)`, no images, no URLs, no HTML
- [ ] **No sensitive values**: no emails, passwords, tokens, keys, or text like `secret:` or `api key:`
- [ ] Nothing about your employer that came from Personal (it shouldn't be there anyway)
- [ ] You own it or have the right to share it

A first draft that will fail, `01-Prompts/Code-Review-Checklist.md`:

```markdown
---
classification: portable
version: 1
provenance: written by me, Dec 2026
---

# Code review checklist

Send questions to reviewer@example.com. See [[02-Knowledge/Index]].

1. Does every change have a test that would fail without it?
2. Are names plain and specific?
3. Is there anything here that should be its own change?
```

## Step 2: stage it

```bash
brain stage 01-Prompts/Code-Review-Checklist.md
```

```text
brain: Remove potential sensitive values before staging.
```

The email address tripped the check. Links get their own error (`Remove links, embeds, and HTML before staging.`). Fix the note:

```markdown
---
classification: portable
version: 1
provenance: written by me, Dec 2026
---

# Code review checklist

1. Does every change have a test that would fail without it?
2. Are names plain and specific?
3. Is there anything here that should be its own change?
4. Would a new teammate understand why, not just what?
```

Stage again:

```bash
brain stage 01-Prompts/Code-Review-Checklist.md
```

```text
924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f
```

That 64-character ID is the snapshot. Copy it. If you edit the note later, you'll get a new ID, and the old snapshot stays exactly as it was.

In Cursor, with capture on, `/promote` does this step for you and hands you the ID. It can't do the next ones.

## Step 3: review it

```bash
brain review 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f
```

```json
{
  "id": "924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f",
  "source": "01-Prompts/Code-Review-Checklist.md",
  "decision": "staged",
  "body": "---\nclassification: portable\n..."
}
```

Read the body. This is exactly what will be copied.

## Step 4: approve it (you, in a terminal)

```bash
brain approve 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f
```

It prints the destination, the ID and the full note, then asks you to type a phrase:

```text
Destination: Enterprise vault
SHA-256: 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f

---
classification: portable
version: 1
provenance: written by me, Dec 2026
---

# Code review checklist
...

Review the full content for confidentiality, rights, and organizational policy.
Type APPROVE 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f to continue:
```

Type `APPROVE` and the full ID, then Enter:

```json
{
  "approved": "924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f"
}
```

Anything else ("yes", a typo) cancels: `brain: Candidate was not approved.` Approval only works in a real interactive terminal, so an agent or a script can't approve for you (`brain: Approval requires an interactive terminal.`).

## Step 5: copy it into Enterprise

```bash
brain publish-local 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f
```

```text
01-Approved-Prompts/924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f.md
```

It's now in the Enterprise vault and searchable there:

```bash
brain search Enterprise '"code review"'
```

```json
[
  {
    "path": "01-Approved-Prompts/924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f.md",
    "snippet": "…# [Code review] checklist\n\n1. Does every change have a test that would fail without it…"
  }
]
```

Without approval, this step refuses: `brain: Approve the exact candidate in a terminal before copying.`

Personal and Enterprise usually live on the same machine under one Brain home. If your Enterprise vault is on a different, approved device, run the whole promotion there instead.

## Saying no: reject

If a staged snapshot shouldn't go anywhere:

```bash
brain reject 03129b0e8e11eac46f7a149ab457451075ab0c22c73b1413a17c5bd3f2c7c505
```

Type `REJECT` and the ID. A rejected snapshot can never be approved:

```text
brain: Candidate was rejected. Edit the note and stage a new snapshot.
```

## Check the trail

```bash
brain audit Personal --limit 4
brain audit Enterprise --limit 4
```

Personal shows `stage`, `approve` or `reject` with the ID; Enterprise shows `publish-local`. That's your record of what crossed over and when.

Next: [push it to Azure DevOps](05-push-to-ado.md).
