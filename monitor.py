from routing import recent_origin, client
import re, sqlite3, json, time, os, datetime
from pathlib import Path
import sys
from sources import LocalChats
from desktop import DesktopChats
from itertools import chain

home = Path.home()
data_override = os.getenv("AGENTPULSE_DATA") or os.getenv("AGENTSHELF_DATA")
base = Path(
    data_override
    or (
        Path(os.environ.get("LOCALAPPDATA", home)) / "AgentPulse"
        if sys.platform == "win32"
        else home / "Library/Application Support/AgentPulse"
    )
)
base.mkdir(parents=True, exist_ok=True)
if not data_override:
    from features import import_preferences

    import_preferences(base)
db = home / ".codex/state_5.sqlite"
state = base / "seen.json"
cache = {}


def snippet(text):
    if not isinstance(text, str):
        return ""
    text = text.split("<oai-mem-citation>")[0][:3000]
    text = re.sub(r"!?\[([^\]]*)\]\((?:<[^>]*>|[^)]*)\)", r"\1", text)
    text = re.sub(r"(?m)^\s*#{1,6}\s+|\*\*|`+|::browser-complete\{[^}]*\}", "", text)
    text = re.sub(r"(?m)^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)+\|?\s*$", " ", text)
    text = re.sub(r"(?m)^\s*\||\|\s*$", " ", text).replace("|", " · ")
    return " ".join(text.split())[:600]


def status(path):
    stat = os.stat(path)
    key = (stat.st_size, stat.st_mtime_ns)
    if path in cache and cache[path][0] == key:
        return cache[path][1]
    with open(path, "rb") as f:
        message = ""
        pos = stat.st_size
        extra = b""
        while pos > 0:
            n = min(65536, pos)
            pos -= n
            f.seek(pos)
            lines = (f.read(n) + extra).split(b"\n")
            if pos:
                extra = lines.pop(0)
            for line in reversed(lines):
                if b"event_msg" not in line or not any(
                    k in line
                    for k in (
                        b"task_started",
                        b"task_complete",
                        b"turn_aborted",
                        b"agent_message",
                        b"item_completed",
                    )
                ):
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("type") != "event_msg":
                    continue
                payload = event["payload"]
                if not message:
                    if payload.get("type") == "agent_message":
                        message = snippet(payload.get("message"))
                    if payload.get("type") == "item_completed":
                        item = payload.get("item") or {}
                        if item.get("type") == "AgentMessage":
                            message = snippet(
                                " ".join(
                                    v.get("text", "")
                                    for v in item.get("content", [])
                                    if isinstance(v, dict) and v.get("type") == "Text"
                                )
                            )
                kind = {
                    "task_started": "run",
                    "task_complete": "done",
                    "turn_aborted": "stop",
                }.get(payload.get("type"))
                if kind:
                    result = (
                        kind,
                        int(
                            datetime.datetime.fromisoformat(
                                event["timestamp"]
                            ).timestamp()
                        ),
                        snippet(payload.get("last_agent_message")) or message,
                    )
                    cache[path] = (key, result)
                    return result
    cache[path] = (key, ("unknown", 0, ""))
    return cache[path][1]


class Monitor:
    def __init__(self):
        self.extra = LocalChats(home)
        self.desktop = DesktopChats()
        self.errors = []
        self.history = history()
        self.seen = (
            json.loads(state.read_text())
            if state.exists()
            else {"start": time.time(), "read": {}}
        )
        self.save()

    def save(self):
        temp = state.with_suffix(".tmp")
        temp.write_text(json.dumps(self.seen))
        temp.replace(state)

    def mark(self, rows):
        for row in rows:
            if row["status"] == "new":
                self.seen["read"][row["id"]] = row["ts"]
        self.save()

    def scan(self, desktop=0):
        self.errors = []
        rows = []
        if db.exists():
            try:
                rows = self.codex()
            except (sqlite3.Error, OSError):
                self.errors.append("Codex")
        for item in chain(self.extra.scan(), self.desktop.poll(desktop)):
            row = item.copy()
            row["preview"] = snippet(row["preview"])
            if row["status"] == "done" and row["ts"] > self.seen["read"].get(
                row["id"], self.seen["start"]
            ):
                row["status"] = "new"
            rows.append(row)
        return sorted(
            rows, key=lambda r: ({"new": 0, "run": 1}.get(r["status"], 2), -r["ts"])
        )

    def codex(self):
        c = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=0.3)
        try:
            column = (
                "originator"
                if any(
                    col[1] == "originator"
                    for col in c.execute("pragma table_info(threads)")
                )
                else "NULL"
            )
            records = c.execute(f"""select id,substr(coalesce(nullif(name,''),title),1,180),rollout_path,updated_at,cwd,archived,{column},source
                 from threads where source not like '%subagent%' and source!='exec' order by updated_at desc""").fetchall()
        finally:
            c.close()
        rows = []
        for i, title, path, updated, cwd, archived, origin, source in records:
            try:
                k, t, msg = status(path)
            except (OSError, ValueError, KeyError):
                k, t, msg = "unknown", 0, ""
            old, stamp, previous = self.history.get(i, ("unknown", 0, ""))
            if k == "unknown":
                k, t = old, stamp
            if not msg and previous:
                msg = ("上次回复 · " if k == "run" else "") + previous
            if k == "done" and t > self.seen["read"].get(i, self.seen["start"]):
                k = "new"
            if k == "run" and time.time() - cache[path][0][1] / 1e9 > 3600:
                k = "idle"
            rows.append(
                dict(
                    id=i,
                    source="Codex",
                    client=client(recent_origin(path, origin or source)),
                    preview=msg,
                    title=" ".join(title.split()) or "新对话",
                    ts=t or updated,
                    status=k,
                    project=("已归档 · " if archived else "") + Path(cwd).name,
                )
            )
        return rows


def history():
    path = home / ".codex/thread_history_1.sqlite"
    try:
        c = sqlite3.connect(
            path.as_uri()
            + (
                "?mode=ro"
                if Path(str(path) + "-shm").exists()
                else "?mode=ro&immutable=1"
            ),
            uri=True,
        )
        try:
            previews = {}
            for i, j in c.execute(
                """select thread_id,item_json from thread_items where item_type='agentMessage' order by thread_id,rollout_ordinal desc"""
            ):
                if i in previews:
                    continue
                obj = json.loads(j)
                msg = snippet(obj.get("text"))
                if msg:
                    previews[i] = msg
            return {
                i: (
                    {"completed": "done", "interrupted": "stop", "failed": "fail"}.get(
                        k, "unknown"
                    ),
                    t,
                    previews.get(i, ""),
                )
                for i, k, t, _ in c.execute(
                    "select thread_id,status,completed_at,max(rollout_ordinal) from thread_turns group by thread_id"
                )
            }
        finally:
            c.close()
    except sqlite3.Error:
        return {}
