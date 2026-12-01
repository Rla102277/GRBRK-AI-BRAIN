"""Terminal interface and explicit human-operated approvals."""

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

from .ado import Destination, submit
from .core import CLASSIFICATIONS, SCOPES, Brain, BrainError, classification
from .cursor import configure, local_ado_example
from .governance import approve, reject, review, stage, verified_copy


def parser():
    root = argparse.ArgumentParser(
        prog="brain", description="Local vault tools and reviewed ADO promotion."
    )
    root.add_argument(
        "--home", type=Path, default=os.environ.get("BRAIN_HOME") or Path.home() / "Brain"
    )
    sub = root.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Install missing vault template files")
    init.add_argument("--scope", choices=SCOPES, action="append")
    for verb in (
        "search",
        "recall",
        "capture",
        "link",
        "classify",
        "reflect",
        "audit",
        "cursor",
        "mcp",
    ):
        cmd = sub.add_parser(verb)
        cmd.add_argument("scope", choices=SCOPES)
        if verb == "search":
            cmd.add_argument("query")
            cmd.add_argument("--limit", type=int, default=20)
        if verb in {"recall", "classify"}:
            cmd.add_argument("path")
        if verb == "capture":
            cmd.add_argument("title")
            cmd.add_argument("--classification", choices=CLASSIFICATIONS, default="unclassified")
        if verb == "link":
            cmd.add_argument("source")
            cmd.add_argument("target")
        if verb == "audit":
            cmd.add_argument("--limit", type=int, default=50)
        if verb in {"cursor", "mcp"}:
            cmd.add_argument("--allow-capture", action="store_true", help="Enable MCP note writes")
        if verb == "cursor":
            cmd.add_argument("--replace-brain", action="store_true")
    sub.add_parser("stage").add_argument("path")
    for verb in ("review", "approve", "reject", "publish-local"):
        sub.add_parser(verb).add_argument("digest")
    ado = sub.add_parser("ado", help="Preview a promotion or generate Enterprise MCP config")
    action = ado.add_subparsers(dest="action", required=True)
    pr = action.add_parser("pr", help="Dry-run by default. Execute requires terminal confirmation")
    pr.add_argument("digest")
    pr.add_argument("--organization", required=True)
    pr.add_argument("--project", required=True)
    pr.add_argument("--repository", required=True)
    pr.add_argument("--target", default="main")
    pr.add_argument("--execute", action="store_true")
    config = action.add_parser("mcp-example", help="Print an Enterprise workspace config example")
    config.add_argument("organization")
    config.add_argument("--version", required=True)
    return root


def run(args):
    brain = Brain(args.home)
    match args.command:
        case "init":
            brain.initialize(args.scope or SCOPES)
            return {"home": str(brain.root), "vaults": args.scope or SCOPES}
        case "search":
            return brain.search(args.scope, args.query, args.limit)
        case "recall":
            return brain.retrieve(args.scope, args.path)
        case "capture":
            return brain.capture(
                args.scope, args.title, sys.stdin.read(256 * 1024 + 1), args.classification
            )
        case "link":
            return brain.link(args.scope, args.source, args.target)
        case "classify":
            return classification(brain.read_note(args.scope, args.path))
        case "reflect":
            return brain.reflect(args.scope)
        case "audit":
            return brain.audit(args.scope, args.limit)
        case "cursor":
            return configure(
                brain, args.scope, replace=args.replace_brain, capture=args.allow_capture
            )
        case "mcp":
            from .mcp_server import serve

            serve(brain, args.scope, args.allow_capture)
        case "stage":
            return stage(brain, args.path)
        case "review":
            return review(brain, args.digest)
        case "approve":
            approve(brain, args.digest)
            return {"approved": args.digest}
        case "reject":
            reject(brain, args.digest)
            return {"rejected": args.digest}
        case "publish-local":
            return verified_copy(brain, args.digest)
        case "ado":
            if args.action == "mcp-example":
                return {"mcpServers": {"ado": local_ado_example(args.organization, args.version)}}
            destination = Destination(args.organization, args.project, args.repository, args.target)
            return submit(brain, args.digest, destination, execute=args.execute)


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result = run(args)
        if isinstance(result, str) and args.command != "recall":
            print(result)
        elif result is not None:
            print(json.dumps(result, indent=2, ensure_ascii=True))
    except (BrainError, OSError, EOFError, sqlite3.Error, json.JSONDecodeError) as exc:
        print(f"brain: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("brain: interrupted", file=sys.stderr)
        return 130
    return 0
