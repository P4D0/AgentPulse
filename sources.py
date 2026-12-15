"""Local chat adapters. Never run commands or open links from transcripts."""

from pathlib import Path
from datetime import datetime
import time
import json

NAMES = ("全部", "Codex", "Copilot", "Claude", "Gemini", "DeepSeek")


def dialogs(path, provider):
    with path.open("rb") as f:
        for line in f:
            try:
                event = json.loads(line)
                stamp = int(
                    datetime.fromisoformat(
                        event["timestamp"].replace("Z", "+00:00")
                    ).timestamp()
                )
                typ = event["type"]
                if provider == "Copilot":
                    data = event["data"]
                    if event.get("agentId"):
                        continue
                    content = data.get("content")
                    if typ == "session.start":
                        yield (
                            "project",
                            Path(data.get("context", {}).get("cwd", "")).name,
                            stamp,
                        )
                    elif typ == "user.message" and isinstance(content, str):
                        yield "user", content, stamp
                    elif typ == "assistant.message" and isinstance(content, str):
                        yield (
                            "progress" if data.get("toolRequests") else "done",
                            content,
                            stamp,
                        )
                    elif typ in ("abort", "session.error"):
                        yield "stop" if typ == "abort" else "fail", "", stamp
                elif provider == "Claude":
                    if event.get("isSidechain") or event.get("isMeta"):
                        continue
                    if typ not in ("user", "assistant"):
                        continue
                    msg = event["message"]
                    content = msg.get("content", "")
                    if isinstance(content, list):
                        content = "\n".join(
                            b["text"] for b in content if b.get("type") == "text"
                        )
                    if not isinstance(content, str) or not content.strip():
                        continue
                    if typ == "user":
                        if event.get("cwd"):
                            yield "project", Path(event["cwd"]).name, stamp
                        yield "user", content, stamp
                    else:
                        yield (
                            "progress"
                            if msg.get("stop_reason") == "tool_use"
                            else "done",
                            content,
                            stamp,
                        )
            except (ValueError, KeyError, TypeError, AttributeError):
                continue


def transcript(row):
    parts = []
    for kind, text, _ in dialogs(Path(row["path"]), row["source"]):
        if text and kind in ("user", "progress", "done"):
            parts.append(("你" if kind == "user" else row["source"]) + "\n" + text)
    return "\n\n".join(parts)


class LocalChats:
    def __init__(self, root):
        self.root = root
        self.cache = {}

    def load(self, path, name, stat):
        key = (stat.st_size, stat.st_mtime_ns)
        if path in self.cache and self.cache[path][0] == key:
            return self.cache[path][1]
        title = project = reply = ""
        status = "unknown"
        ts = 0
        for kind, text, stamp in dialogs(path, name):
            if kind == "project":
                project = text
            if kind == "user":
                if not title:
                    title = " ".join(text.split())[:180]
                status, ts = "run", stamp
            elif kind in ("progress", "done"):
                if text.strip():
                    reply = " ".join(text.split())[:600]
                if kind == "done":
                    status, ts = "done", stamp
            elif kind in ("stop", "fail"):
                status, ts = kind, stamp
        sid = path.parent.name if name == "Copilot" else path.stem
        result = (
            dict(
                id=name + ":" + sid,
                source=name,
                title=title,
                project=project,
                preview=reply,
                status=status,
                ts=ts,
                path=str(path),
            )
            if title
            else None
        )
        self.cache[path] = (key, result)
        return result

    def scan(self):
        for name, pattern in [
            ("Copilot", ".copilot/session-state/*/events.jsonl"),
            ("Claude", ".claude/projects/*/*.jsonl"),
        ]:
            for path in self.root.glob(pattern):
                try:
                    if path.is_symlink():
                        continue
                    stat = path.stat()
                    row = self.load(path, name, stat)
                    if not row:
                        continue
                    row = row.copy()
                    if row["status"] == "run" and time.time() - stat.st_mtime > 3600:
                        row["status"] = "idle"
                    yield row
                except OSError:
                    continue
