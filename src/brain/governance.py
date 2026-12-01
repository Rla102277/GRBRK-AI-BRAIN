"""Portable Markdown policy and terminal approval for immutable candidates."""

import re
import sys
import unicodedata
from hashlib import sha256

from .core import APPROVED, BrainError, atomic_write, classification, safe_path

CREDENTIAL = re.compile(
    r"(?im)\b(?:password|passwd|api[_ -]?key|secret|patient|token|bearer|"
    r"authorization|private[_ -]?key)\s*[:=]\s*\S|"
    r"\b(?:gh[pousr]_|github_pat_|sk-[a-z0-9])|-----BEGIN [^-\n]*PRIVATE KEY-----|"
    r"\bBearer\s+[\w.-]{12,}|\bAKIA[A-Z0-9]{16}\b|"
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
)
EXTERNAL = re.compile(
    r"\[\[|!\[|\]\s*\(|\]\s*\[|^\s*\[[^\]\n]+\]:|"
    r"<[^>\n]+>|\b(?:https?|file|obsidian):|\bwww\.|\]\s*\n\s*\(",
    re.IGNORECASE | re.MULTILINE,
)


def validate_portable(text):
    if classification(text) != "portable":
        raise BrainError("Use a standalone, sanitized note with classification: portable.")
    fields = set()
    lines = text.splitlines()
    for line in lines[1 : lines.index("---", 1)]:
        match = re.fullmatch(r"([a-z][a-z0-9_-]*): (\S.*)", line)
        if not match or match[1] in fields or match[2][0] in "[]\"'{}&*!|>@`#%":
            raise BrainError("Use unique, plain scalar frontmatter fields for portable Markdown.")
        fields.add(match[1])
    if "\r" in text.replace("\r\n", ""):
        raise BrainError("Use LF or CRLF line endings before review.")
    if any(unicodedata.category(char) in {"Cc", "Cf"} and char not in "\t\r\n" for char in text):
        raise BrainError("Remove hidden control characters before review.")
    if CREDENTIAL.search(text):
        raise BrainError("Remove potential sensitive values before staging.")
    if EXTERNAL.search(text):
        raise BrainError("Remove links, embeds, and HTML before staging.")


def stage(brain, relative):
    path = brain.note_path("Personal", relative)
    text = brain.read_note("Personal", relative)
    validate_portable(text)
    body = text.encode()
    digest = sha256(body).hexdigest()
    source = path.relative_to(brain.vault("Personal")).as_posix()
    with brain.state() as db:
        previous = db.execute("SELECT body FROM candidates WHERE digest = ?", (digest,)).fetchone()
        if previous is not None and previous["body"] != body:
            raise BrainError("Existing candidate failed integrity verification.")
        if previous is None:
            db.execute("INSERT INTO candidates VALUES (?, ?, 'staged', ?)", (digest, body, source))
            brain.event(db, "Personal", "stage", digest)
    return digest


def _candidate(db, digest):
    if not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise BrainError("Use the full 64-character SHA-256 candidate ID.")
    row = db.execute("SELECT * FROM candidates WHERE digest = ?", (digest,)).fetchone()
    if row is None:
        raise BrainError("Unknown candidate. Stage it first.")
    if sha256(row["body"]).hexdigest() != digest:
        raise BrainError("Candidate failed integrity verification.")
    validate_portable(row["body"].decode())
    return row


def review(brain, digest):
    with brain.state() as db:
        row = _candidate(db, digest)
    return {
        "id": digest,
        "source": row["first_source"],
        "decision": row["decision"],
        "body": row["body"].decode(),
    }


def confirm(action, digest, body, destination):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise BrainError("Approval requires an interactive terminal.")
    print(f"Destination: {destination}\nSHA-256: {digest}\n")
    print(body)
    print("Review the full content for confidentiality, rights, and organizational policy.")
    expected = f"{action} {digest}"
    return input(f"Type {expected} to continue: ") == expected


def approve(brain, digest):
    candidate = review(brain, digest)
    if candidate["decision"] == "rejected":
        raise BrainError("Candidate was rejected. Edit the note and stage a new snapshot.")
    if not confirm("APPROVE", digest, candidate["body"], "Enterprise vault"):
        raise BrainError("Candidate was not approved.")
    with brain.state() as db:
        row = _candidate(db, digest)
        if row["decision"] == "rejected":
            raise BrainError("Candidate was rejected during review.")
        if row["decision"] == "staged":
            db.execute("UPDATE candidates SET decision = 'approved' WHERE digest = ?", (digest,))
            brain.event(db, "Personal", "approve", digest)


def reject(brain, digest):
    candidate = review(brain, digest)
    if candidate["decision"] == "rejected":
        return
    if not confirm("REJECT", digest, candidate["body"], "Local promotion queue"):
        raise BrainError("Candidate was not rejected.")
    with brain.state() as db:
        row = _candidate(db, digest)
        if row["decision"] != "rejected":
            db.execute("UPDATE candidates SET decision = 'rejected' WHERE digest = ?", (digest,))
            brain.event(db, "Personal", "reject", digest)


def verified_copy(brain, digest):
    with brain.state() as db:
        row = _candidate(db, digest)
        if row["decision"] != "approved":
            raise BrainError("Approve the exact candidate in a terminal before copying.")
        relative = f"{APPROVED}/{digest}.md"
        target = safe_path(brain.vault("Enterprise"), relative)
        try:
            atomic_write(target, row["body"])
        except FileExistsError:
            if not target.is_file() or target.read_bytes() != row["body"]:
                raise BrainError("Destination already exists with different content.") from None
        receipt = db.execute(
            "SELECT 1 FROM audit WHERE action = 'publish-local' AND digest = ?", (digest,)
        ).fetchone()
        if receipt is None:
            brain.event(db, "Enterprise", "publish-local", digest)
        return relative


def exportable(brain, db, digest):
    row = _candidate(db, digest)
    if row["decision"] != "approved":
        raise BrainError("Approve the candidate before opening a pull request.")
    path = safe_path(brain.vault("Enterprise"), f"{APPROVED}/{digest}.md")
    if not path.is_file() or path.read_bytes() != row["body"]:
        raise BrainError("Run brain publish-local and verify the enterprise copy.")
    return row["body"]
