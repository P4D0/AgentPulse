"""Resolve the most recent explicit Codex client; never infer it from cwd."""

import json
import os
from pathlib import Path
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


def urls(row, alternate=False):
    try:
        ident = str(UUID(row["id"]))
    except (AttributeError, ValueError, TypeError):
        return ()
    desktop = "codex://threads/" + ident
    code = "vscode://openai.chatgpt/local/" + ident
    prefer = row.get("client") == "VS Code"
    if alternate:
        prefer = not prefer
    elif prefer and not any(
        (Path.home() / ".vscode/extensions").glob("openai.chatgpt-*/package.json")
    ):
        prefer = False
    return (code, desktop) if prefer else (desktop, code)
