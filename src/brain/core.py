"""Vault paths, Markdown operations, SQLite search and local audit."""

import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from uuid import uuid4

SCOPES = ("Personal", "Enterprise")
CLASSIFICATIONS = ("unclassified", "personal", "enterprise", "portable", "restricted")
MAX_NOTE_BYTES = 256 * 1024
QUEUE = "10-Publish-Queue"
APPROVED = "01-Approved-Prompts"
AUDIT_ACTIONS = (
    "capture",
    "link",
    "stage",
    "approve",
    "reject",
    "publish-local",
    "ado-intent",
    "ado-open",
    "ado-failed",
)


class BrainError(ValueError):
    """An actionable error safe to show in the terminal or MCP client."""


def now():
    return datetime.now(UTC).isoformat()


def safe_path(root, relative, *, hidden=False):
    path = Path(relative)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise BrainError("Use a relative path within the selected vault.")
    current = root
    for part in path.parts:
        if (part.startswith(".") and not hidden) or any(ord(c) < 32 for c in part):
            raise BrainError("Hidden paths and control characters are disallowed.")
        current /= part
        if current.is_symlink():
            raise BrainError("Symbolic links are disallowed.")
    return current


def atomic_write(path, data, *, replace=False):
    """Publish complete bytes atomically, with no overwrite by default."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".brain-")
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        if replace:
            os.replace(temporary, path)
        else:
            os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def document(path):
    with path.open("rb") as source:
        data = source.read(MAX_NOTE_BYTES + 1)
    if len(data) > MAX_NOTE_BYTES:
        raise BrainError("Markdown exceeds the 256 KiB limit.")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BrainError("Markdown must be UTF-8.") from exc


def classification(text):
    lines = text.splitlines()
    if lines and lines[0] == "---" and "---" in lines[1:]:
        frontmatter = lines[1 : lines.index("---", 1)]
        fields = [line for line in frontmatter if re.match(r"^classification\s*:", line)]
        if len(fields) == 1:
            match = re.fullmatch(r"classification: ([a-z]+) *", fields[0])
            if match and match[1] in CLASSIFICATIONS:
                return match[1]
    return "unclassified"


def template_entries(package, relative=Path()):
    for child in package.iterdir():
        key = relative / child.name
        if child.is_dir():
            yield from template_entries(child, key)
        else:
            yield key, child.read_bytes()


class Brain:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()

    def vault(self, scope):
        if scope not in SCOPES:
            raise BrainError("Choose Personal or Enterprise.")
        vault = safe_path(self.root, scope)
        if not vault.is_dir():
            raise BrainError(f"{scope} vault is missing. Run brain init.")
        return vault

    def initialize(self, scopes=SCOPES):
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        for scope in scopes:
            if scope not in SCOPES:
                raise BrainError("Choose Personal or Enterprise.")
            vault = safe_path(self.root, scope)
            vault.mkdir(mode=0o700, exist_ok=True)
            template = files("brain").joinpath("templates", scope)
            for relative, data in template_entries(template):
                target = safe_path(vault, relative, hidden=True)
                try:
                    atomic_write(target, data)
                except FileExistsError:
                    if not target.is_file():
                        raise BrainError("A template path is occupied by a non-file.") from None

    def note_path(self, scope, relative):
        path = safe_path(self.vault(scope), relative)
        parts = path.relative_to(self.vault(scope)).parts
        if (
            any(part.casefold() == QUEUE.casefold() for part in parts)
            or path.suffix.lower() != ".md"
            or not path.is_file()
        ):
            raise BrainError("Choose an existing Markdown note outside the publishing queue.")
        return path

    def read_note(self, scope, relative):
        return document(self.note_path(scope, relative))

    def _notes(self, scope):
        root = self.vault(scope)
        for folder, directories, filenames in os.walk(root, followlinks=False):
            base = Path(folder)
            directories[:] = sorted(
                name
                for name in directories
                if not name.startswith(".")
                and name.casefold() != QUEUE.casefold()
                and not (base / name).is_symlink()
            )
            for name in sorted(filenames):
                path = base / name
                if name.startswith(".") or path.suffix.lower() != ".md":
                    continue
                if path.is_symlink() or not path.is_file():
                    continue
                try:
                    yield path.relative_to(root).as_posix(), document(path)
                except (BrainError, OSError):
                    continue

    def search(self, scope, query, limit=20):
        if not query.strip() or len(query) > 512 or not 1 <= limit <= 50:
            raise BrainError("Use a nonempty search up to 512 characters and a limit of 1–50.")
        try:
            with closing(sqlite3.connect(":memory:")) as db:
                db.execute("CREATE VIRTUAL TABLE notes USING fts5(path, body)")
                db.executemany(
                    "INSERT INTO notes VALUES (?, ?)",
                    (
                        (path, body)
                        for path, body in self._notes(scope)
                        if classification(body) != "restricted"
                    ),
                )
                rows = db.execute(
                    """SELECT path, snippet(notes, 1, '[', ']', '…', 20)
                       FROM notes WHERE notes MATCH ? ORDER BY rank, path LIMIT ?""",
                    (query, limit),
                ).fetchall()
        except sqlite3.OperationalError as exc:
            if "no such module" in str(exc):
                raise BrainError("This Python installation needs SQLite FTS5.") from exc
            raise BrainError("Invalid FTS5 expression. Try a quoted phrase.") from exc
        return [{"path": path, "snippet": snippet} for path, snippet in rows]

    def retrieve(self, scope, relative):
        text = self.read_note(scope, relative)
        if classification(text) == "restricted":
            raise BrainError("Restricted notes are excluded from retrieval.")
        return text

    def capture(self, scope, title, text, label="unclassified"):
        if label not in CLASSIFICATIONS:
            raise BrainError("Unknown classification.")
        title = " ".join(title.split())
        if not title or len(title) > 160 or any(ord(c) < 32 for c in title):
            raise BrainError("Supply a title of 1–160 characters.")
        slug = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")[:60] or "note"
        folder = "05-Ideas" if scope == "Personal" else "04-Projects"
        name = f"{folder}/{slug}-{uuid4().hex[:12]}.md"
        data = (
            f"---\nclassification: {label}\nversion: 1\n"
            f"created: {now()}\nprovenance: local-capture\n---\n# {title}\n\n{text}\n"
        )
        contents = data.encode("utf-8")
        if len(contents) > MAX_NOTE_BYTES:
            raise BrainError("Markdown exceeds the 256 KiB limit.")
        with self.state() as db:
            atomic_write(safe_path(self.vault(scope), name), contents)
            self.event(db, scope, "capture")
        return name

    def link(self, scope, source, target):
        path = self.note_path(scope, source)
        destination = self.note_path(scope, target)
        relative = destination.relative_to(self.vault(scope)).with_suffix("").as_posix()
        if path == destination or any(c in relative for c in ("[", "]", "|", "#", "\\")):
            raise BrainError("Choose a different note with a valid Obsidian link path.")
        link = f"[[{relative}]]"
        with self.state() as db:
            content = self.retrieve(scope, source)
            self.retrieve(scope, target)
            if link not in content:
                updated = f"{content.rstrip()}\n\n- {link}\n".encode()
                if len(updated) > MAX_NOTE_BYTES:
                    raise BrainError("Markdown exceeds the 256 KiB limit.")
                atomic_write(path, updated, replace=True)
                self.event(db, scope, "link")
        return link

    def reflect(self, scope):
        names = []
        by_body = {}
        unclassified = []
        for path, body in self._notes(scope):
            label = classification(body)
            if label == "restricted":
                continue
            names.append(path)
            if label == "unclassified":
                unclassified.append(path)
            _, closing, prose = body.partition("\n---\n")
            key = (prose if closing and body.startswith("---\n") else body).strip()
            if key:
                by_body.setdefault(sha256(key.encode()).digest(), []).append(path)
        groups = [group for group in by_body.values() if len(group) > 1]
        return {
            "indexed": len(names),
            "unclassified": unclassified[:50],
            "duplicate_count": len(groups),
            "duplicates": groups[:50],
        }

    @contextmanager
    def state(self):
        directory = safe_path(self.root, ".brain", hidden=True)
        directory.mkdir(mode=0o700, exist_ok=True)
        path = safe_path(directory, "state.sqlite3")
        try:
            atomic_write(path, b"")
        except FileExistsError:
            if not path.is_file():
                raise BrainError("Local state must be a regular file.") from None
        db = sqlite3.connect(path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("""CREATE TABLE IF NOT EXISTS audit (
                    seq INTEGER PRIMARY KEY, time TEXT NOT NULL, scope TEXT NOT NULL,
                    action TEXT NOT NULL, digest TEXT, detail TEXT
                )""")
                db.execute("""CREATE TABLE IF NOT EXISTS candidates (
                    digest TEXT PRIMARY KEY, body BLOB NOT NULL, decision TEXT NOT NULL,
                    first_source TEXT NOT NULL
                )""")
                yield db
        finally:
            db.close()

    @staticmethod
    def event(db, scope, action, digest=None, detail=None):
        if action not in AUDIT_ACTIONS:
            raise BrainError("Unknown audit event.")
        db.execute(
            "INSERT INTO audit(time, scope, action, digest, detail) VALUES (?, ?, ?, ?, ?)",
            (now(), scope, action, digest, json.dumps(detail) if detail is not None else None),
        )

    def audit(self, scope, limit=50):
        self.vault(scope)
        if not 1 <= limit <= 200:
            raise BrainError("Audit limit must be 1–200.")
        with self.state() as db:
            rows = db.execute(
                "SELECT * FROM audit WHERE scope = ? ORDER BY seq DESC LIMIT ?", (scope, limit)
            ).fetchall()
        return [dict(row) | {"detail": json.loads(row["detail"] or "null")} for row in rows]
