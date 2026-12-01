# Governance

| Classification | Intended use |
| --- | --- |
| unclassified | New or unreviewed notes |
| personal | Personal vault use |
| enterprise | Approved enterprise workspace use |
| portable | Candidate for human review and enterprise promotion |
| restricted | Excluded from CLI and MCP content retrieval and search |

Use a UTF-8 Markdown document with the first line set to three hyphens, top-level frontmatter, and a closing line of three hyphens. Classification uses an unquoted scalar from the table. For portable candidates, use unique plain scalar fields and omit YAML lists, aliases, and nested fields. Suggested fields include version, title, created, and provenance. Review provenance for private paths, organizations, names and identifiers before staging.

1. Create a standalone copy with reusable language and synthetic examples. Remove identifying details, confidential findings, linked documents, embeds and credentials.
2. Set classification to portable and stage that file. Staging screens common patterns and hashes the exact saved bytes.
3. Review the candidate from a trusted local terminal. Approval binds the SHA-256, so edits require a newly staged candidate and approval.
4. Copy to the Enterprise vault using publish-local. The destination uses the candidate digest and refuses to overwrite different bytes.
5. Preview the destination with ado pr. Use --execute only from an approved terminal and verify the content, repository, target branch and destination path in the prompt.
6. Use Azure DevOps reviewers and branch policies to complete the draft PR. Keep the digest and PR receipt together when auditing.

Reject blocks future copies and submissions for that digest. An existing local copy or remote branch/PR is a separate record and requires review by its owner for removal. Audit reveals stage, approval, rejection, local copy and Azure submission events. The filename and commit metadata use the digest. Personal source paths stay local.

## Migrate from the original installer

Run `scripts/install.py` (or either launcher) against the same Brain home. It does the migration for you:

- backs up the vaults and each `.cursor/mcp.json` first,
- installs the packaged CLI in `.brain-venv`,
- replaces the old `mcp_brain.py` Brain entry with the packaged server, read-only unless you choose capture, and keeps every other MCP entry,
- verifies that no existing note changed.

Use `--keep-legacy-mcp` to keep the old entries. The old `.venv`, `brain.py` and `mcp_brain.py` stay in place, unused.

Still manual: update an existing vault's .gitignore from the matching bundled template before using Git or adding its new runtime config, and review existing tracked files because ignore rules apply to untracked files. Compare existing AGENTS.md and Cursor commands with the current templates and merge any changes you want. If the workspaces contain older ADO configuration, review it before enabling it. Re-stage from the reviewed source note. Legacy queue files and audit.jsonl can be retained as private history, and legacy approvals do not carry into the new database.
