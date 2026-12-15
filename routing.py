"""Resolve the most recent explicit Codex client; never infer it from cwd."""

import json
import os
from uuid import UUID

_origins = {}


def recent_origin(path, default=None):
    # Session metadata is appended on resume. Read new complete lines only.
    try:
        st = os.stat(path)
        ident = (st.st_dev, st.st_ino)
        old, offset, stamp, origin = _origins.get(path, (None, 0, 0, None))
        if old == ident and offset == st.st_size and stamp == st.st_mtime_ns:
            return origin or default
        if old != ident or offset >= st.st_size:
            offset, origin = 0, None
        with open(path, "rb") as stream:
            stream.seek(offset)
            for line in stream:
                if not line.endswith(b"\n"):
                    break
                offset += len(line)
                if b'"session_meta"' not in line[:180]:
                    continue
                try:
                    item = json.loads(line)
                    if item.get("type") == "session_meta":
                        value = item["payload"].get("originator")
                        if isinstance(value, str) and value:
                            origin = value
                except (ValueError, AttributeError, KeyError, TypeError):
                    continue
        _origins[path] = (ident, offset, st.st_mtime_ns, origin)
        return origin or default
    except OSError:
        return default


def client(origin):
    value = (origin or "").lower()
    if "vscode" in value or "vs code" in value:
        return "VS Code"
    if "desktop" in value:
        return "Desktop"
    return "Codex"


def source_label(row):
    return (
        row["source"]
        if row["source"] != "Codex" or row.get("client", "Codex") == "Codex"
        else "Codex · " + row["client"]
    )


def urls(row, alternate=False, preference=0):
    try:
        ident = str(UUID(row["id"]))
    except (AttributeError, ValueError, TypeError):
        return ()
    # Exactly one destination. An editor request never launches a desktop URI.
    if in_editor(row, alternate, preference):
        return ("openai-codex://route/local/" + ident,)
    return ("codex://threads/" + ident,)


def in_editor(row, alternate=False, preference=0):
    use_editor = {1: True, 2: False}.get(preference, row.get("client") == "VS Code")
    return use_editor != alternate


def request_editor(base, row):
    """Ask the local VS Code UI extension for a non-preview tab, never a new process."""
    from uuid import uuid4

    directory = base / "editor"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    ticket = directory / uuid4().hex
    if row.get("source", "Codex") == "Codex":
        content = str(UUID(row["id"]))
    else:
        from hashlib import sha256
        from sources import transcript

        text = transcript(row) if row.get("path") else row.get("preview", "")
        if not text.strip():
            raise ValueError("No readable conversation")
        content = json.dumps(
            {
                "id": sha256(row["id"].encode()).hexdigest(),
                "text": row["source"] + " · " + row["title"] + "\n\n" + text[-1000000:],
            },
            ensure_ascii=False,
        )
    try:
        with os.fdopen(
            os.open(ticket, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"
        ) as stream:
            stream.write(content.encode("utf-8"))
        ticket.replace(ticket.with_suffix(".request"))
    finally:
        ticket.unlink(missing_ok=True)
    return ticket


def editor_result(ticket, expired):
    result = ticket.with_suffix(".result")
    try:
        text = result.read_text(encoding="ascii")
    except (OSError, UnicodeError):
        if not expired:
            return None
        try:
            ticket.with_suffix(".request").unlink(missing_ok=True)
        except OSError:
            pass
        return False
    if not text and not expired:
        return None
    try:
        result.unlink(missing_ok=True)
    except OSError:
        pass
    return text == "opened"
