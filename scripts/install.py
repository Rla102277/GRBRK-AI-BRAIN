#!/usr/bin/env python3
"""One installer for GRBRK AI Brain on macOS, Windows and Linux.

It installs the packaged `brain` CLI, creates or tops up the Personal and Enterprise
vaults, points each vault's Cursor workspace at the read-only Brain MCP server
(migrating entries left by the original installer), optionally installs the
IA skills flow (design, bake-off, engineering, judgment, writing and data skills
for Claude Code, Codex, OpenCode, Gemini CLI and Cursor), then verifies the result
and writes a report.

Nothing is deleted. Vault data is backed up before changes, every file it
rewrites is backed up first, and existing notes are checksummed before and after.

    python3 scripts/install.py --dry-run          # show the plan, change nothing
    python3 scripts/install.py                    # interactive
    python3 scripts/install.py --yes --no-skills  # unattended, Brain only

Standard library only, Python 3.11+ with SQLite FTS5.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from dataclasses import dataclass, field
from pathlib import Path

SCOPES = ("Personal", "Enterprise")
REPO = Path(__file__).resolve().parents[1]
WINDOWS = os.name == "nt"
DEFAULT_SKILLS_REPO = "https://github.com/Rla102277/IA-SKILS-MCP.git"
SKIP_IN_BACKUP = {".venv", ".brain-venv", "__pycache__", "node_modules"}
STALE_CHECKOUTS = (
    "GRBRK-AI-BRAIN",
    "Documents/Projects/code/GRBRK-AI-BRAIN",
    "Documents/projects/code/GRBRK-AI-BRAIN",
    "Code/GRBRK-AI-BRAIN",
)

VERIFY_MCP = r"""
import asyncio, json, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main(command, args):
    params = StdioServerParameters(command=command, args=args)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = sorted(t.name for t in (await session.list_tools()).tools)
            ok = None
            if "search" in tools:
                result = await session.call_tool("search", {"query": "Brain", "limit": 3})
                ok = not result.isError
            print(json.dumps({"tools": tools, "search_ok": ok}))

asyncio.run(asyncio.wait_for(main(sys.argv[1], json.loads(sys.argv[2])), 60))
"""


# --------------------------------------------------------------------------- output


@dataclass
class Report:
    steps: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    checks: list[tuple[str, bool, str]] = field(default_factory=list)

    def step(self, text: str) -> None:
        self.steps.append(text)
        print(f"  - {text}")

    def warn(self, text: str) -> None:
        self.warnings.append(text)
        print(f"  ! {text}")

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append((name, ok, detail))
        print(f"  {'ok  ' if ok else 'FAIL'} {name}{f': {detail}' if detail else ''}")

    def markdown(self, home: Path) -> str:
        lines = [
            f"# GRBRK install report, {dt.datetime.now():%Y-%m-%d %H:%M}",
            "",
            f"Brain home: `{home}`",
            "",
        ]
        lines += ["## What ran", ""] + [f"- {s}" for s in self.steps] + [""]
        lines += ["## Checks", "", "| Check | Result | Detail |", "| --- | --- | --- |"]
        lines += [f"| {n} | {'ok' if ok else 'FAIL'} | {d} |" for n, ok, d in self.checks] + [""]
        if self.warnings:
            lines += ["## Warnings", ""] + [f"- {w}" for w in self.warnings] + [""]
        if self.decisions:
            lines += ["## Needs your decision", ""] + [f"- {d}" for d in self.decisions] + [""]
        return "\n".join(lines)


def heading(text: str) -> None:
    print(f"\n== {text}")


def ask(question: str, default: bool, assume_yes: bool) -> bool:
    if assume_yes or not sys.stdin.isatty():
        return default
    suffix = "[Y/n]" if default else "[y/N]"
    answer = input(f"{question} {suffix} ").strip().lower()
    return default if not answer else answer.startswith("y")


def run(
    cmd: list[str],
    *,
    dry: bool,
    report: Report | None = None,
    cwd: Path | None = None,
    check: bool = True,
    quiet: bool = False,
) -> subprocess.CompletedProcess | None:
    shown = " ".join(str(c) for c in cmd)
    if dry:
        print(f"  [dry run] {shown}")
        return None
    if report:
        report.step(shown)
    return subprocess.run(
        [str(c) for c in cmd],
        cwd=cwd,
        check=check,
        text=True,
        capture_output=quiet,
    )


# --------------------------------------------------------------------------- checks


def python_ok(python: str | Path) -> tuple[bool, str]:
    probe = (
        "import sqlite3,sys;"
        "sqlite3.connect(':memory:').execute('create virtual table t using fts5(b)');"
        "print('%d.%d.%d' % sys.version_info[:3]);"
        "sys.exit(0 if sys.version_info >= (3, 11) else 3)"
    )
    try:
        out = subprocess.run([str(python), "-c", probe], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    lines = (out.stdout or out.stderr).strip().splitlines()
    return out.returncode == 0, lines[-1] if lines else "unknown"


def guard_home(home: Path) -> None:
    if home == Path.home().resolve():
        sys.exit("Choose a dedicated Brain home, not your home folder.")
    if home.is_relative_to(REPO):
        sys.exit("Choose a Brain home outside the source checkout.")


def venv_python(venv: Path) -> Path:
    return venv / ("Scripts/python.exe" if WINDOWS else "bin/python")


def venv_brain(venv: Path) -> Path:
    return venv / ("Scripts/brain.exe" if WINDOWS else "bin/brain")


def vault_files(home: Path) -> dict[str, str]:
    """Checksums of every vault file outside .git, to prove nothing was changed."""
    sums: dict[str, str] = {}
    for scope in SCOPES:
        vault = home / scope
        if not vault.is_dir():
            continue
        for path in sorted(vault.rglob("*")):
            rel = path.relative_to(home)
            if ".git" in rel.parts or not path.is_file() or path.is_symlink():
                continue
            if rel.parts[-2:] == (".cursor", "mcp.json"):
                continue  # rewritten on purpose, with its own backup
            sums[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return sums


def backup_home(home: Path, dest_dir: Path, stamp: str) -> Path:
    dest_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = dest_dir / f"brain-preinstall-{stamp}.tar.gz"

    def keep(info: tarfile.TarInfo) -> tarfile.TarInfo | None:
        parts = Path(info.name).parts
        return None if any(p in SKIP_IN_BACKUP for p in parts) else info

    with tarfile.open(target, "w:gz") as tar:
        tar.add(home, arcname=home.name, filter=keep)
    target.chmod(0o600)
    return target


def classify_brain_entry(config: dict) -> str:
    """missing | legacy | packaged | packaged-capture | custom"""
    entry = config.get("mcpServers", {}).get("brain")
    if not entry:
        return "missing"
    args = [str(a) for a in entry.get("args", [])]
    if any(a.endswith("mcp_brain.py") for a in args):
        return "legacy"
    if "brain" in args and "mcp" in args:
        return "packaged-capture" if "--allow-capture" in args else "packaged"
    return "custom"


def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def find_stale_checkouts() -> list[tuple[Path, str]]:
    found = []
    for rel in STALE_CHECKOUTS:
        path = Path.home() / rel
        if not (path / ".git").exists() or path.resolve() == REPO:
            continue
        try:
            head = subprocess.run(
                ["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
                capture_output=True,
                text=True,
            ).stdout.strip()
            dirty = subprocess.run(
                ["git", "-C", str(path), "status", "--porcelain"], capture_output=True, text=True
            ).stdout.strip()
        except OSError:
            continue
        found.append((path, f"at {head or '?'}{', with local changes' if dirty else ''}"))
    return found


# --------------------------------------------------------------------------- steps


def install_brain(args, home: Path, report: Report) -> Path:
    heading("Brain CLI")
    venv = home / ".brain-venv"
    py = venv_python(venv)
    if venv.is_symlink():
        sys.exit("Refusing a symbolic-link environment at .brain-venv.")
    if venv.exists():
        ok, version = python_ok(py)
        if ok:
            report.step(f"Reusing {venv} (Python {version}); upgrading the brain package in place")
        else:
            old = venv.with_name(f".brain-venv.old-{args.stamp}")
            report.warn(
                f"{venv} has a broken Python ({version}); moving it to {old.name} and rebuilding"
            )
            if not args.dry_run:
                venv.rename(old)
    if not venv.exists():
        run([sys.executable, "-m", "venv", venv], dry=args.dry_run, report=report)
    env_pip = [
        py,
        "-m",
        "pip",
        "install",
        "--disable-pip-version-check",
        "--upgrade",
        f"{REPO}[mcp]",
    ]
    run(env_pip, dry=args.dry_run, report=report, quiet=True)
    return venv


def init_vaults(args, home: Path, venv: Path, report: Report) -> None:
    heading("Vaults")
    cmd = [venv_brain(venv), "--home", home, "init"]
    for scope in args.scopes:
        cmd += ["--scope", scope]
    run(cmd, dry=args.dry_run, report=report, quiet=True)
    if not args.dry_run:
        report.step(
            f"Vaults ready: {', '.join(args.scopes)} (existing notes are never overwritten)"
        )


def configure_mcp(
    args, home: Path, venv: Path, backup_dir: Path, report: Report
) -> dict[str, bool]:
    heading("Cursor Brain MCP")
    wanted: dict[str, bool] = {}
    for scope in args.scopes:
        capture = args.personal_capture if scope == "Personal" else args.enterprise_capture
        wanted[scope] = capture
        path = home / scope / ".cursor" / "mcp.json"
        state = classify_brain_entry(read_json(path))
        desired = "packaged-capture" if capture else "packaged"
        if state == desired:
            report.step(
                f"{scope}: Brain MCP already {'read and capture' if capture else 'read-only'}"
            )
            continue
        if state == "legacy" and args.keep_legacy_mcp:
            report.warn(
                f"{scope}: kept the original installer's MCP entry (it always exposes capture)"
            )
            wanted[scope] = True
            continue
        if state == "custom" and not args.replace_custom_mcp:
            report.warn(
                f"{scope}: a custom 'brain' MCP entry exists; left it alone (--replace-custom-mcp to switch)"
            )
            report.decisions.append(
                f"{scope}: replace the custom 'brain' MCP entry with the packaged server?"
            )
            continue
        if path.exists() and not args.dry_run:
            saved = backup_dir / f"{scope}-mcp.json.{args.stamp}.bak"
            backup_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
            shutil.copy2(path, saved)
            report.step(f"Backed up {path} to {saved}")
        cmd = [venv_brain(venv), "--home", home, "cursor", scope, "--replace-brain"]
        if capture:
            cmd.append("--allow-capture")
        run(cmd, dry=args.dry_run, report=report, quiet=True)
        label = "read and capture" if capture else "read-only"
        if args.dry_run:
            print(f"  would set {scope} to the packaged server ({label}), from: {state}")
        elif state == "legacy":
            report.step(
                f"{scope}: migrated the original installer's MCP entry to the packaged server ({label})"
            )
        else:
            report.step(f"{scope}: Brain MCP set to the packaged server ({label})")
    return wanted


def install_skills(args, report: Report) -> bool:
    """Returns False when skills were skipped, so their checks are skipped too."""
    heading("Skills (IA skills flow)")
    missing = [tool for tool in ("git", "node", "npm") if not shutil.which(tool)]
    if missing:
        report.warn(
            f"Skipped skills: {', '.join(missing)} not found. Install Node.js 20+ and rerun."
        )
        return False
    skills = Path(args.skills_dir).expanduser()
    if (skills / ".git").exists():
        dirty = subprocess.run(
            ["git", "-C", str(skills), "status", "--porcelain"], capture_output=True, text=True
        ).stdout.strip()
        if dirty:
            report.warn(f"{skills} has local changes; using it as is (no pull)")
        else:
            run(
                ["git", "-C", skills, "pull", "--ff-only", "--quiet"],
                dry=args.dry_run,
                report=report,
                check=False,
            )
    else:
        if not args.dry_run:
            skills.parent.mkdir(parents=True, exist_ok=True)
        done = run(
            ["git", "clone", "--quiet", args.skills_repo, skills],
            dry=args.dry_run,
            report=report,
            check=False,
        )
        if done is not None and done.returncode != 0:
            report.warn(
                f"Could not clone {args.skills_repo}. It may be private: ask its owner for access, "
                "or set --skills-repo to your own copy. Brain is installed either way."
            )
            return False
    lock = "ci" if (skills / "package-lock.json").exists() else "install"
    run(
        ["npm", lock, "--silent", "--no-audit", "--no-fund"],
        dry=args.dry_run,
        report=report,
        cwd=skills,
        quiet=True,
    )
    run(
        ["npm", "run", "build", "--silent"], dry=args.dry_run, report=report, cwd=skills, quiet=True
    )
    if WINDOWS:
        report.warn(
            "Agent skill folders and CLAUDE.md rules use bash; on Windows only the MCP servers are set up."
        )
    else:
        cmd = ["bash", skills / "orca-setup" / "install.sh"]
        if args.data_skills:
            cmd.append("--data")
        run(cmd, dry=args.dry_run, report=report, quiet=True)
        report.step(
            "Skills linked into Claude Code, Codex, OpenCode, Gemini CLI and Cursor; rules written to CLAUDE.md"
        )
    run(["node", skills / "cursor" / "install.mjs"], dry=args.dry_run, report=report, quiet=True)
    claude = shutil.which("claude")
    if claude:
        listed = (
            ""
            if args.dry_run
            else subprocess.run([claude, "mcp", "list"], capture_output=True, text=True).stdout
        )
        for name, sub in (("ia-skills", "primary"), ("ia-data-skills", "data")):
            if name in listed:
                continue
            entry = skills / sub / "dist" / "stdio.js"
            run(
                [claude, "mcp", "add", name, "-s", "user", "--", "node", entry],
                dry=args.dry_run,
                report=report,
                check=False,
                quiet=True,
            )
    return True


# --------------------------------------------------------------------------- verify


def verify(
    args, home: Path, venv: Path, wanted: dict[str, bool], before: dict[str, str], report: Report
) -> None:
    heading("Verify")
    after = vault_files(home)
    changed = [p for p, digest in before.items() if after.get(p) != digest]
    report.check(
        "Existing vault files unchanged",
        not changed,
        f"{len(before)} checked" if not changed else f"changed: {', '.join(changed[:5])}",
    )
    py = venv_python(venv)
    for scope in args.scopes:
        vault = home / scope
        needed = ["AGENTS.md", "Home.md", ".cursor/mcp.json", ".cursor/rules/brain.mdc"]
        missing = [n for n in needed if not (vault / n).exists()]
        commands = len(list((vault / ".cursor" / "commands").glob("*.md")))
        report.check(
            f"{scope} vault files",
            not missing,
            f"{commands} Cursor commands" if not missing else f"missing {', '.join(missing)}",
        )
        entry = read_json(vault / ".cursor" / "mcp.json").get("mcpServers", {}).get("brain")
        if not entry:
            report.check(f"{scope} Brain MCP", False, "no 'brain' entry in .cursor/mcp.json")
            continue
        try:
            out = subprocess.run(
                [str(py), "-c", VERIFY_MCP, entry["command"], json.dumps(entry.get("args", []))],
                capture_output=True,
                text=True,
                timeout=90,
            )
            result = json.loads(out.stdout.strip().splitlines()[-1])
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, IndexError):
            report.check(f"{scope} Brain MCP", False, "server did not answer over stdio")
            continue
        tools = result.get("tools", [])
        writes = "capture" in tools
        report.check(f"{scope} Brain MCP answers", bool(tools), ", ".join(tools))
        report.check(f"{scope} search works", bool(result.get("search_ok")))
        report.check(
            f"{scope} capture {'on' if wanted.get(scope) else 'off'} as chosen",
            writes == wanted.get(scope, False),
        )
    if not args.no_skills and not WINDOWS:
        skills_home = Path.home() / ".agents" / "skills"
        count = len(list(skills_home.glob("*/SKILL.md"))) if skills_home.exists() else 0
        report.check("Agent skills in ~/.agents/skills", count > 0, f"{count} skills")
        rules = Path.home() / ".claude" / "CLAUDE.md"
        has_rules = rules.exists() and "ia-skills:start" in rules.read_text(errors="replace")
        report.check("Skill rules in ~/.claude/CLAUDE.md", has_rules)
    if not args.no_skills:
        cursor = read_json(Path.home() / ".cursor" / "mcp.json").get("mcpServers", {})
        report.check(
            "Skills MCP servers in ~/.cursor/mcp.json",
            "ia-skills" in cursor,
            ", ".join(k for k in cursor if k.startswith("ia-")),
        )


# --------------------------------------------------------------------------- main


def parse(argv=None):
    p = argparse.ArgumentParser(
        description="Install or update GRBRK AI Brain and the IA skills flow."
    )
    p.add_argument(
        "--home",
        default=os.environ.get("BRAIN_HOME") or str(Path.home() / "Brain"),
        help="Brain home (default ~/Brain or $BRAIN_HOME)",
    )
    p.add_argument(
        "--scope",
        action="append",
        choices=SCOPES,
        dest="scopes",
        help="Vault to set up; repeat for both (default both)",
    )
    p.add_argument("--dry-run", action="store_true", help="Show the plan; change nothing")
    p.add_argument("--yes", action="store_true", help="Accept defaults without asking")
    p.add_argument("--no-backup", action="store_true", help="Skip the vault backup")
    p.add_argument("--backup-dir", default=str(Path.home() / "Brain-backups"))
    p.add_argument(
        "--personal-capture",
        action="store_true",
        default=None,
        help="Let Cursor save notes in Personal (default read-only)",
    )
    p.add_argument(
        "--enterprise-capture",
        action="store_true",
        help="Let Cursor save notes in Enterprise (not recommended)",
    )
    p.add_argument(
        "--keep-legacy-mcp",
        action="store_true",
        help="Keep the original installer's MCP entries instead of migrating",
    )
    p.add_argument(
        "--replace-custom-mcp",
        action="store_true",
        help="Replace a custom 'brain' MCP entry with the packaged server",
    )
    p.add_argument("--no-skills", action="store_true", help="Install Brain only, no skills")
    p.add_argument(
        "--data-skills", action="store_true", help="Also install the data engineering skills"
    )
    p.add_argument(
        "--skills-repo", default=os.environ.get("GRBRK_SKILLS_REPO", DEFAULT_SKILLS_REPO)
    )
    p.add_argument(
        "--skills-dir",
        default=os.environ.get("GRBRK_SKILLS_DIR", str(Path.home() / "Code" / "skills-mcp")),
    )
    args = p.parse_args(argv)
    args.scopes = list(dict.fromkeys(args.scopes or SCOPES))
    args.stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    return args


def main(argv=None) -> int:
    args = parse(argv)
    report = Report()
    home = Path(args.home).expanduser().resolve()
    guard_home(home)
    ok, version = python_ok(sys.executable)
    if not ok:
        sys.exit(f"Python 3.11+ with SQLite FTS5 is required (this is {version}).")
    print(f"GRBRK AI Brain installer{' (dry run)' if args.dry_run else ''}")
    print(
        f"  Brain home: {home}\n  Vaults: {', '.join(args.scopes)}\n  Python: {sys.executable} ({version})"
    )

    if args.personal_capture is None:
        args.personal_capture = "Personal" in args.scopes and ask(
            "Let Cursor save new notes in the Personal vault? (Enterprise stays read-only)",
            False,
            args.yes or args.dry_run,
        )
    if not args.no_skills and not args.dry_run:
        args.no_skills = not ask(
            "Also install the IA skills flow (design, bake-off, engineering, judgment, writing) "
            "for Claude Code, Codex, OpenCode, Gemini CLI and Cursor?",
            True,
            args.yes,
        )

    stale = find_stale_checkouts()
    for path, detail in stale:
        report.warn(
            f"Another GRBRK checkout at {path} ({detail}). Not used; delete it when you're ready."
        )

    backup_dir = Path(args.backup_dir).expanduser()
    before = vault_files(home)
    if before and not args.no_backup:
        heading("Backup")
        if args.dry_run:
            print(
                f"  [dry run] back up {home} to {backup_dir}/brain-preinstall-{args.stamp}.tar.gz"
            )
        else:
            target = backup_home(home, backup_dir, args.stamp)
            report.step(f"Backed up {len(before)} vault files to {target}")

    venv = install_brain(args, home, report)
    init_vaults(args, home, venv, report)
    wanted = configure_mcp(args, home, venv, backup_dir, report)
    if not args.no_skills and not install_skills(args, report):
        args.no_skills = True

    if args.dry_run:
        print("\nDry run finished. Nothing was changed.")
        return 0

    verify(args, home, venv, wanted, before, report)
    (home / "INSTALL-REPORT.md").write_text(report.markdown(home), encoding="utf-8")
    failed = [name for name, passed, _ in report.checks if not passed]
    print(f"\nReport: {home / 'INSTALL-REPORT.md'}")
    print("Next: open each vault as its own workspace in Cursor and Obsidian, then restart Cursor:")
    for scope in args.scopes:
        print(f"  {home / scope}")
    if failed:
        print(f"\n{len(failed)} check(s) failed: {', '.join(failed)}")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
