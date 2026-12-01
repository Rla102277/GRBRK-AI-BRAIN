# 5. Push to Azure DevOps

Send one approved note to your team's Azure DevOps repository as a **draft pull request**. Your team then reviews and merges it under your normal branch policies. The brain never merges, never adds reviewers and never bypasses policy.

Sample: the code review checklist from [guide 4](04-promote.md), going to a fictional organization `contoso`, project `Contoso Knowledge`, repository `enterprise-brain`.

## What can be pushed

Only notes that went through promotion: staged, approved by you and copied into Enterprise with `publish-local`. Each push is exactly one file, `/01-Approved-Prompts/<id>.md`, on its own branch, as its own draft PR.

Notes you wrote directly in the Enterprise vault are not pushed by the brain. That's on purpose: everything that reaches the shared repo has an exact, approved snapshot behind it. If your team keeps other Enterprise notes in Git, use your organization's normal Git workflow for those.

## One-time setup (with your Azure DevOps admin)

1. **A private project and repository**, initialized, with the target branch (usually `main`) already existing. The brain refuses public projects.
2. **Branch policies on the target branch:** required reviewers, a build check, no bypass, no force push.
3. **Optional build check:** register [the PR validation example](../../config/azure-devops/pr-validation.example.yml) as a build-validation policy. It confirms each brain PR adds exactly one correctly named Markdown file whose content matches its ID.
4. **Permissions** for the identity you'll publish with: read the repo, create branches, create pull requests. Nothing more.
5. **Azure CLI** on your machine:

   ```bash
   brew install azure-cli            # macOS
   winget install Microsoft.AzureCLI # Windows
   ```

## Step 1: sign in to Azure

```bash
az login --tenant <your-tenant-id-or-domain>
```

The brain asks the Azure CLI for a short-lived token each time it pushes. It never stores credentials.

## Step 2: preview the push (dry run)

```bash
brain ado pr 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f \
  --organization contoso --project "Contoso Knowledge" --repository enterprise-brain
```

```json
{
  "repository": "https://dev.azure.com/contoso/Contoso%20Knowledge/_git/enterprise-brain",
  "target": "refs/heads/main",
  "source": "refs/heads/brain/0d6e4079e36703eb/924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f",
  "path": "/01-Approved-Prompts/924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f.md",
  "mode": "dry-run"
}
```

Nothing is sent. Check the organization, project, repository, target branch and file path. A different target branch:

```bash
brain ado pr <id> --organization contoso --project "Contoso Knowledge" --repository enterprise-brain --target release/2027
```

If the note wasn't approved and copied first, you'll see `brain: Approve the candidate before opening a pull request.` or `brain: Run brain publish-local and verify the enterprise copy.`

## Step 3: submit it (you, in a terminal)

Add `--execute`:

```bash
brain ado pr 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f \
  --organization contoso --project "Contoso Knowledge" --repository enterprise-brain --execute
```

It shows exactly where it's going and the full content, then asks for a second, separate approval:

```text
Destination: https://dev.azure.com/contoso/Contoso%20Knowledge/_git/enterprise-brain → refs/heads/main · /01-Approved-Prompts/924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f.md
SHA-256: 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f

---
classification: portable
...

Review the full content for confidentiality, rights, and organizational policy.
Type SUBMIT 924e09e1c7df803e43508ad449dbe2e96021376bb7e1de8168a4bd4b780bd66f to continue:
```

Type `SUBMIT` and the full ID. The brain then:

1. gets a token from the Azure CLI,
2. confirms the project is **private** and the repository is enabled,
3. reads the target branch's current commit and records the intent locally,
4. pushes one file to `brain/<branch-key>/<id>`,
5. checks the pushed file matches the approved snapshot byte for byte,
6. opens a **draft** pull request.

On success you get a receipt like this (example values):

```json
{
  "id": 42,
  "url": "https://dev.azure.com/contoso/Contoso%20Knowledge/_git/enterprise-brain/pullrequest/42",
  "status": "active",
  "draft": true
}
```

Not signed in? You'll see `brain: Sign in with Azure CLI for the approved tenant first.` Run step 1 and try again.

## Step 4: review and merge in Azure DevOps

Open the URL. Publish the draft when you're ready, let your reviewers and build checks run, and merge through your normal process. Keep the ID and the PR number together; they're your record.

## Check the trail

```bash
brain audit Enterprise --limit 5
```

You'll see `ado-intent` (about to push), then `ado-open` with the PR receipt, or `ado-failed` if something stopped it.

## If something goes wrong

| What happened | What to do |
| --- | --- |
| The command timed out or the network dropped | Check Azure DevOps for the branch or PR, then rerun the **same** command. It finds and reuses its own verified branch or PR instead of making a second one |
| `Target branch does not exist.` | Create the branch in Azure DevOps, or use `--target` with one that exists |
| `Publish only to a verified private Azure DevOps project.` | The project is public, or you named the wrong one. Use a private project |
| `Azure DevOps returned HTTP 401` or `403` | Sign in again with `az login`, or ask your admin for branch and PR permission on that repo |
| The target branch moved before the PR was created | The brain stops rather than rewrite history. Look at the branch it pushed and finish it in Azure DevOps |
| You need to withdraw it | Abandon the PR and delete the branch in Azure DevOps. Locally, the note stays approved and copied; the audit keeps the history |

Next: [get the most from each brain](06-get-the-most.md).
