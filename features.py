import sys
import ctypes as C
import plistlib, time
from pathlib import Path

agent = Path.home() / "Library/LaunchAgents/io.agentpulse.login.plist"


def import_preferences(base):
    """Import data only, leaving the previous installation available for rollback."""
    old = base.with_name("AgentShelf")
    marker = base / ".imported"
    if marker.exists():
        return
    for name in ("settings.json", "pins.json", "size.json", "seen.json"):
        source, target = old / name, base / name
        if target.exists() or source.is_symlink() or not source.is_file():
            continue
        try:
            with source.open("rb") as src, target.open("xb") as dst:
                dst.write(src.read())
        except FileExistsError:
            continue
    marker.touch()


def migrate_login(path=agent):
    old = path.with_name("io.agentshelf.login.plist")
    if old.is_file() and not path.exists():
        login_start(True, path)
        old.unlink()


def login_start(active, path=agent):
    if not active:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    conf = {
        "Label": "io.agentpulse.login",
        "RunAtLoad": True,
        "ProgramArguments": [
            "/usr/bin/open",
            "-g",
            str(
                Path(sys.executable).resolve().parents[2]
                if getattr(sys, "frozen", False)
                else Path.home() / "Applications/AgentPulse.app"
            ),
        ],
    }
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(plistlib.dumps(conf))
    tmp.replace(path)


class Hotkey:
    # Register one shortcut with macOS, without monitoring raw keystrokes.
    def __init__(self):
        lib = self.lib = C.CDLL("/System/Library/Frameworks/Carbon.framework/Carbon")
        P, U = C.c_void_p, C.c_uint32
        self.ref = P()
        self.key = 0
        self.pending = False
        self.ident = (U * 2)(0x43465831, 1)
        self.spec = (U * 2)(0x6B657962, 5)
        lib.GetApplicationEventTarget.restype = P
        self.target = P(lib.GetApplicationEventTarget())
        lib.RegisterEventHotKey.argtypes = [U, U, C.c_uint64, P, U, P]
        lib.GetEventParameter.argtypes = [P, U, U, P, U, P, P]

        @C.CFUNCTYPE(C.c_int32, P, P, P)
        def callback(call, event, context):
            data = (U * 2)()
            if lib.GetEventParameter(
                event, 0x2D2D2D2D, 0x686B6964, None, 8, None, data
            ) == 0 and list(data) == list(self.ident):
                self.pending = True
                return 0
            return -9874

        self.callback = callback
        self.handler = P()
        self.ready = (
            lib.InstallEventHandler(
                self.target, callback, 1, self.spec, None, C.byref(self.handler)
            )
            == 0
        )

    def set(self, key):
        if self.key == key:
            return True
        new = C.c_void_p()
        if key:
            ident = C.c_uint64.from_buffer(self.ident)
            if not self.ready or self.lib.RegisterEventHotKey(
                {1: 8, 2: 3, 3: 49}[key], 0x900, ident, self.target, 0, C.byref(new)
            ):
                return False
        if self.ref:
            self.lib.UnregisterEventHotKey(self.ref)
        self.ref, self.key = new, key
        return True


def quiet(mode, hour):
    return (
        mode == 1
        or (mode == 2 and (hour >= 22 or hour < 8))
        or (mode == 3 and 12 <= hour < 14)
    )


def scoped(rows, pins, mode, now):
    return [
        r
        for r in rows
        if mode == 0
        or (mode == 1 and r["ts"] >= now - 7 * 86400)
        or (mode == 2 and r["id"] in pins)
    ]


class Reminders:
    def __init__(self):
        self.sent = {}
        self.first = True

    def poll(self, rows, p, now):
        active = {}
        alerts = []
        for r in rows:
            status = r["status"]
            if status not in ("new", "run"):
                continue
            key = (r["id"], r["ts"], status)
            age = max(0, now - r["ts"])
            sent = self.sent.get(key)
            if status == "new":
                if sent is None:
                    sent = r["ts"]
                    if not self.first or age < 10:
                        alerts.append(("新回复", r))
                        sent = now
                if p["repeat"] and now - sent >= 60 * p["repeat"]:
                    alerts.append(("未读提醒", r))
                    sent = now
            elif p["timeout"] and age >= 60 * p["timeout"] and not sent:
                alerts.append(("等待超时", r))
                sent = now
            active[key] = sent
        self.first = False
        self.sent = active
        if quiet(p["quiet"], time.localtime(now).tm_hour):
            return []
        return alerts


class ReplyCards:
    """Transient queue, independent of read state and window geometry."""

    def __init__(self):
        self.items = []
        self.end = 0

    def push(self, alerts, seconds, now, mode=0, count=0):
        if not seconds:
            return
        fresh = [row for _, row in alerts if row["status"] == "new"]
        if not fresh:
            return
        if mode == 2:
            self.items = [
                dict(
                    id="",
                    source="未读",
                    title=f"{count} 条新回复",
                    preview="点击查看未读对话",
                    summary=True,
                )
            ]
        elif mode == 1:
            self.items = [max(fresh, key=lambda row: row.get("ts", 0))]
        else:
            # Repeated reminders must not duplicate a still-visible reply.
            keys = {(r["id"], r.get("ts")) for r in fresh}
            self.items = fresh + [
                r for r in self.items if (r["id"], r.get("ts")) not in keys
            ]
        self.restart(seconds, now)

    def restart(self, seconds, now):
        self.end = float("inf") if seconds == -1 else now + seconds

    def tick(self, now, hover=False):
        if hover:
            self.end = max(self.end, now + 1)
        if now >= self.end:
            self.items.clear()
        return bool(self.items)
