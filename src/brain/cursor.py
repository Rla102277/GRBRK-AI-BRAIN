"""Workspace-scoped Cursor MCP configuration."""

import json
import re
import sys

from .core import BrainError, atomic_write, safe_path


def configure(brain, scope, *, replace=False, capture=False):
    path = safe_path(brain.vault(scope), ".cursor/mcp.json", hidden=True)
    existing = path.exists()
    config = json.loads(path.read_text(encoding="utf-8")) if existing else {}
    if not isinstance(config, dict):
        raise BrainError("Cursor MCP config must contain a JSON object.")
    servers = config.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise BrainError("Cursor mcpServers must contain a JSON object.")
    args = ["-m", "brain", "--home", str(brain.root), "mcp", scope]
    if capture:
        args.append("--allow-capture")
    server = {"type": "stdio", "command": sys.executable, "args": args}
    if "brain" in servers and servers["brain"] != server and not replace:
        raise BrainError("Brain MCP entry already exists. Use --replace-brain to change it.")
    if servers.get("brain") != server:
        servers["brain"] = server
        atomic_write(path, (json.dumps(config, indent=2) + "\n").encode(), replace=existing)
    return str(path)


def local_ado_example(organization, version):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,49}", organization):
        raise BrainError("Use a valid Azure DevOps organization name.")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise BrainError("Select an approved exact Azure DevOps MCP package version.")
    return {
        "type": "stdio",
        "command": "npx",
        "args": [
            "-y",
            f"@azure-devops/mcp@{version}",
            organization,
            "-d",
            "core",
            "repositories",
            "work",
            "work-items",
            "wiki",
        ],
    }
