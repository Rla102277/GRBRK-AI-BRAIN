# Security

Open GitHub's private vulnerability reporting form if enabled. If the form is unavailable, ask a repository maintainer for a private reporting channel before sharing technical details. Include affected version, impact, reproduction using synthetic data and any suggested mitigation.

Keep live vaults, backups, access tokens, working MCP configuration, and SQLite state outside the public source checkout. Program setup takes the Azure DevOps access token from Azure CLI and keeps it in process memory for HTTPS requests to dev.azure.com. The CLI refuses redirect responses. Select approved clients and devices, and apply organization-specific policies before connecting an enterprise workspace. Working vault configuration and Azure DevOps audit receipts can identify internal systems.

| Boundary | Control and limit |
| --- | --- |
| Note paths and tools | Fixed vault scope, relative Markdown paths, hidden and symlink filtering. The same OS account can still read both vaults and launch another process. |
| Model exposure | MCP starts in one scope with note writes disabled. Cursor and Azure DevOps connectors have their own access and model routing. |
| Portable copy | Content hash, manual review and basic screening for common credential and link patterns. Human review and organizational DLP are required to assess sensitive text. |
| Remote publish | Separate terminal confirmation, verified private project, a single file on a dedicated branch, and a draft PR. Repo permissions should prevent changes to promotion branches by unauthorized principals. |
| Audit | Local SQLite history with scoped read access in the tool. Store regulated audit records in a system with independent retention and access controls. |

Use a private, owner-controlled Brain home. Avoid shared write access and preexisting untrusted state. Filesystem validation assumes the operator's vault directory is under their control. Prompt content can contain hostile instructions. Treat note data as reference and keep approval actions under human control.

If a credential was exposed, revoke it immediately and follow the affected organization's incident response process.
