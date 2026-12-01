# Azure DevOps Services

Use an initialized **private** project and repository with an existing target branch. Have a repository administrator enforce reviewer and build policies, block bypass and force pushes, and grant the publishing identity only the permissions needed to read, create the promotion branch and submit a PR. Use separate least-privilege credentials for the Cursor read integration.

The [PR validation pipeline example](../config/azure-devops/pr-validation.example.yml) checks the proposed merge result for a single digest-named Markdown addition. Register it as an Azure Repos branch build-validation policy in the enterprise repository. Protect the pipeline definition and use it alongside required human review and organization-managed checks.

## Cursor access to Repos, Boards and Wiki

Open Enterprise as its own Cursor workspace and configure its Brain server with brain cursor Enterprise. After your administrator provisions the Entra app, merge the ado entry from [the remote configuration example](../config/azure-devops/mcp-remote.example.json) into Enterprise/.cursor/mcp.json. Supply ADO_MCP_CLIENT_ID in Cursor's environment, reload, authenticate, and verify you can read an approved repository file, work item and Wiki page. Keep this configuration scoped to Enterprise.

If your organization approves the local official MCP server instead, use Node.js 20+ and generate an example with brain ado mcp-example EXAMPLE --version X.Y.Z using the precise version approved by your organization. Merge only the ado entry. The local example scopes domains; enforce read-only access with the authenticated identity's Azure DevOps permissions. The /execute command drafts a work-item proposal for human review. Publish Wiki pages and create Boards items through the enterprise workflow.

## Publish to Repos

Sign in to Azure CLI with an approved Entra identity and tenant. Branch authorization is checked by Azure DevOps. Stage, approve, and copy a candidate locally first.

    brain ado pr CANDIDATE_SHA256 \
      --organization EXAMPLE --project "Example Project" --repository "Example Repo" --target main

Rerun with --execute to proceed after review. The CLI uses the Azure DevOps HTTPS REST API and the Azure CLI session. It checks project visibility before submission and creates or reuses a branch named brain/TARGET_HASH/CANDIDATE_SHA256. It uploads only the digest-named Markdown file and adds no reviewers, branch-policy bypasses or auto-complete settings. Apply your regular checks and review in Azure DevOps.

If a request times out, inspect the branch and PR in Azure DevOps. If the original target commit is still current, rerun the same command to recover a verified branch or PR. If the target moved before draft creation, examine the original branch and reconcile it through Azure DevOps. The CLI stops rather than rewriting history. Review the local Enterprise audit for intent and receipt. State does not coordinate independent devices; Azure DevOps permissions and ref concurrency govern cross-device operations.

### References

- [Microsoft's Cursor and Entra instructions](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server)
- [Microsoft's local MCP server](https://github.com/microsoft/azure-devops-mcp)
- [Azure DevOps Pushes API](https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pushes/create?view=azure-devops-rest-7.1)
- [Azure DevOps Pull Requests API](https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pull-requests/create?view=azure-devops-rest-7.1)
- [Cursor project MCP configuration](https://cursor.com/docs/mcp)
