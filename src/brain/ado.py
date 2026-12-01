"""Publish one approved Markdown snapshot to a draft Azure DevOps pull request."""

import json
import re
import subprocess
from base64 import b64encode
from dataclasses import dataclass
from hashlib import sha1, sha256
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .core import APPROVED, BrainError
from .governance import confirm, exportable

HOST = "https://dev.azure.com"
RESOURCE = "499b84ac-1321-427f-aa17-267ca6975798"
BRANCH = re.compile(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*")
OBJECT = re.compile(r"[a-f0-9]{40}")


def segment(value):
    return quote(value, safe="")


@dataclass(frozen=True)
class Destination:
    organization: str
    project: str
    repository: str
    target: str = "main"

    def __post_init__(self):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,49}", self.organization):
            raise BrainError("Use a valid Azure DevOps organization name.")
        for name in (self.project, self.repository):
            if not re.fullmatch(r"[A-Za-z0-9_ -][A-Za-z0-9_. -]{0,127}", name):
                raise BrainError("Use the Azure DevOps project and repository names or IDs.")
        if not BRANCH.fullmatch(self.target) or len(self.target) > 100:
            raise BrainError("Use a target branch name such as main or release/2026.")

    @property
    def browser(self):
        return f"{HOST}/{self.organization}/{segment(self.project)}/_git/{segment(self.repository)}"

    def plan(self, digest):
        if not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise BrainError("Use the full 64-character SHA-256 candidate ID.")
        key = sha256(self.target.encode()).hexdigest()[:16]
        return {
            "repository": self.browser,
            "target": f"refs/heads/{self.target}",
            "source": f"refs/heads/brain/{key}/{digest}",
            "path": f"/{APPROVED}/{digest}.md",
        }


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get_token():
    try:
        result = subprocess.run(
            [
                "az",
                "account",
                "get-access-token",
                "--resource",
                RESOURCE,
                "--query",
                "accessToken",
                "--output",
                "tsv",
                "--only-show-errors",
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise BrainError("Sign in with Azure CLI for the approved tenant first.") from exc
    token = result.stdout.strip()
    if not re.fullmatch(r"[A-Za-z0-9_.~+/=-]+", token):
        raise BrainError("Azure CLI returned an invalid access token.")
    return token


class Azure:
    def __init__(self, destination):
        self.root = f"{HOST}/{destination.organization}"
        self.token = get_token()
        self.opener = build_opener(NoRedirect())
        project = self.request(f"/_apis/projects/{segment(destination.project)}")
        if str(project.get("visibility", "")).lower() != "private":
            raise BrainError("Publish only to a verified private Azure DevOps project.")
        project_id = self._id(project)
        repo_path = f"/{project_id}/_apis/git/repositories"
        repo = self.request(f"{repo_path}/{segment(destination.repository)}")
        if repo.get("project", {}).get("id") != project_id or repo.get("isDisabled"):
            raise BrainError("Repository is unavailable in the selected private project.")
        self.repo = f"{repo_path}/{self._id(repo)}"

    @staticmethod
    def _id(record):
        value = record.get("id", "")
        if not re.fullmatch(r"[0-9a-fA-F-]{36}", value):
            raise BrainError("Azure DevOps returned an invalid identifier.")
        return value

    def request(self, path, query=None, data=None):
        params = {"api-version": "7.1"} | (query or {})
        request = Request(
            f"{self.root}{path}?{urlencode(params)}",
            data=None if data is None else json.dumps(data).encode(),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
        )
        try:
            with self.opener.open(request, timeout=20) as response:
                result = json.loads(response.read(2 * 1024 * 1024 + 1))
        except HTTPError as exc:
            raise BrainError(f"Azure DevOps returned HTTP {exc.code}.") from exc
        except (URLError, OSError, ValueError) as exc:
            raise BrainError("Azure DevOps response was unavailable or invalid.") from exc
        if not isinstance(result, dict):
            raise BrainError("Unexpected Azure DevOps response.")
        return result

    def git(self, path, query=None, data=None):
        return self.request(f"{self.repo}/{path}", query, data)

    def ref(self, name):
        refs = self.git("refs", {"filter": name.removeprefix("refs/")}).get("value", [])
        for ref in refs:
            if ref.get("name") == name:
                value = ref.get("objectId", "")
                if not OBJECT.fullmatch(value) or value == "0" * 40:
                    raise BrainError("Azure DevOps returned an invalid commit ID.")
                return value
        return None


def _existing_pr(client, plan):
    query = {
        "searchCriteria.sourceRefName": plan["source"],
        "searchCriteria.targetRefName": plan["target"],
        "searchCriteria.status": "all",
    }
    matches = client.git("pullrequests", query).get("value", [])
    return next(
        (
            pr
            for pr in matches
            if pr.get("sourceRefName") == plan["source"]
            and pr.get("targetRefName") == plan["target"]
        ),
        None,
    )


def _check_commit(client, commit, base, path, body):
    if not isinstance(commit, str) or not OBJECT.fullmatch(commit):
        raise BrainError("Azure DevOps returned an invalid source commit.")
    info = client.git(f"commits/{commit}")
    changes = client.git(f"commits/{commit}/changes", {"top": 2}).get("changes", [])
    git_blob = sha1(f"blob {len(body)}\0".encode() + body, usedforsecurity=False).hexdigest()
    if info.get("parents") != [base] or len(changes) != 1:
        raise BrainError("The promotion branch has unexpected commit history or changes.")
    change = changes[0]
    item = change.get("item", {})
    if change.get("changeType") != "add" or item.get("path") != path:
        raise BrainError("The promotion branch has an unexpected file change.")
    item = client.git(
        "items",
        {
            "path": path,
            "versionDescriptor.version": commit,
            "versionDescriptor.versionType": "commit",
        },
    )
    if item.get("objectId") != git_blob or item.get("gitObjectType") != "blob":
        raise BrainError("The remote promotion file differs from the approved bytes.")


def _open(client, plan, digest, body, base):
    existing = _existing_pr(client, plan)
    source = client.ref(plan["source"])
    if existing and existing.get("status") != "active":
        return existing
    if client.ref(plan["target"]) != base and not existing:
        raise BrainError("Target branch moved after review. Inspect any draft or source branch.")
    if source is None:
        if existing:
            raise BrainError("Existing pull request is missing its source branch.")
        client.git(
            "pushes",
            data={
                "refUpdates": [{"name": plan["source"], "oldObjectId": base}],
                "commits": [
                    {
                        "comment": f"Add portable Brain note {digest}",
                        "changes": [
                            {
                                "changeType": "add",
                                "item": {"path": plan["path"]},
                                "newContent": {
                                    "content": b64encode(body).decode(),
                                    "contentType": "base64encoded",
                                },
                            }
                        ],
                    }
                ],
            },
        )
        source = client.ref(plan["source"])
    _check_commit(client, source, base, plan["path"], body)
    if existing:
        return existing
    if client.ref(plan["target"]) != base:
        raise BrainError("Target branch moved during publishing. Inspect the source branch.")
    return client.git(
        "pullrequests",
        data={
            "sourceRefName": plan["source"],
            "targetRefName": plan["target"],
            "isDraft": True,
            "title": f"Promote portable Brain note {digest[:12]}",
            "description": f"Reviewed snapshot SHA-256: {digest}\n\nPath: {plan['path']}",
        },
    )


def submit(brain, digest, destination, *, execute=False):
    plan = destination.plan(digest)
    with brain.state() as db:
        body = exportable(brain, db, digest)
    if not execute:
        return plan | {"mode": "dry-run"}

    description = f"{plan['repository']} → {plan['target']} · {plan['path']}"
    if not confirm("SUBMIT", digest, body.decode(), description):
        raise BrainError("Azure DevOps submission was not approved.")

    client = Azure(destination)
    with brain.state() as db:
        exportable(brain, db, digest)
        rows = db.execute(
            "SELECT detail FROM audit WHERE action = 'ado-intent' AND digest = ?",
            (digest,),
        ).fetchall()
        previous = next(
            (
                entry
                for row in rows
                if (entry := json.loads(row["detail"]))["plan"] == plan
                and entry["repo"] == client.repo
            ),
            None,
        )
        base = previous["base"] if previous else client.ref(plan["target"])
        if base is None:
            raise BrainError("Target branch does not exist.")
        if previous is None:
            brain.event(
                db,
                "Enterprise",
                "ado-intent",
                digest,
                {"plan": plan, "base": base, "repo": client.repo},
            )
    try:
        with brain.state() as db:
            exportable(brain, db, digest)
            pr = _open(client, plan, digest, body, base)
            number = pr.get("pullRequestId")
            if type(number) is not int or number < 1:
                raise BrainError("Azure DevOps returned no valid pull request ID.")
            receipt = {
                "id": number,
                "url": f"{destination.browser}/pullrequest/{number}",
                "status": pr.get("status"),
                "draft": pr.get("isDraft"),
            }
            brain.event(db, "Enterprise", "ado-open", digest, receipt)
    except BrainError:
        with brain.state() as db:
            brain.event(db, "Enterprise", "ado-failed", digest, {"plan": plan})
        raise
    return receipt
