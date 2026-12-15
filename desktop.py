"""Optional, local-only adapters for open desktop windows."""

import hashlib
import sys
import threading
import time

APP_NAMES = {
    "gemini": "Gemini",
    "google gemini": "Gemini",
    "googlegemini": "Gemini",
    "deepseek": "DeepSeek",
    "deepseek harness": "DeepSeek",
    "deepseekharness": "DeepSeek",
    "dpsk": "DeepSeek",
}
STOP = {
    "stop",
    "stop generating",
    "stop response",
    "stop responding",
    "停止",
    "停止生成",
    "停止回答",
    "停止回复",
    "停止输出",
}
COPY = {"copy", "copy answer", "copy response", "复制", "复制回答", "复制回复"}
SPEAKER = {
    "gemini said",
    "gemini 说",
    "deepseek said",
    "deepseek 说",
    "gemini 回复",
    "deepseek 回复",
    "assistant",
}


def parse_controls(controls):
    """Use message boundaries, never treat arbitrary window text as a reply."""
    running = False
    parts = []
    last = ""
    speaker = False
    user = False
    for role, text in controls:
        text = text.strip()
        key = text.casefold().rstrip(":：")
        if role == "button":
            if key in STOP:
                running = True
            if key in COPY and user:
                parts, user = [], False
            elif key in COPY and parts:
                last = " ".join(parts if speaker else parts[-1:])[:600]
                parts, speaker = [], False
        elif role == "text" and text:
            if key in SPEAKER:
                parts, speaker, user = [], True, False
            elif key in ("you said", "你说", "您说", "user"):
                parts, speaker, user = [], False, True
            else:
                parts.append(text)
    if speaker and parts:
        last = " ".join(parts)[:600]
    return running, " ".join(last.split())


def mac_windows(enabled):
    import AppKit as A
    import ApplicationServices as AX

    def attr(obj, name):
        err, value = AX.AXUIElementCopyAttributeValue(obj, name, None)
        return value if not err else None

    def controls(window):
        stack = [window]
        for _ in range(1800):
            if not stack:
                break
            item = stack.pop()
            role = attr(item, "AXRole")
            if role == "AXButton":
                yield (
                    "button",
                    str(attr(item, "AXTitle") or attr(item, "AXDescription") or ""),
                )
            elif role in ("AXStaticText", "AXHeading"):
                yield "text", str(attr(item, "AXValue") or attr(item, "AXTitle") or "")
            elif role not in (
                "AXTextField",
                "AXTextArea",
                "AXToolbar",
                "AXOutline",
                "AXMenu",
            ):
                stack.extend(reversed(attr(item, "AXChildren") or []))

    import objc

    with objc.autorelease_pool():
        if not AX.AXIsProcessTrusted():
            return
        for app in A.NSWorkspace.sharedWorkspace().runningApplications():
            name = APP_NAMES.get(str(app.localizedName()).casefold())
            if name not in enabled:
                continue
            pid = app.processIdentifier()
            root = AX.AXUIElementCreateApplication(pid)
            AX.AXUIElementSetMessagingTimeout(root, 0.3)
            for window in attr(root, "AXWindows") or []:
                title = str(attr(window, "AXTitle") or name)
                yield name, title, (pid, window), *parse_controls(controls(window))


def win_windows(enabled):
    import psutil
    import uiautomation as ui
    from itertools import islice

    processes = {}
    for p in psutil.process_iter(["name"]):
        name = APP_NAMES.get((p.info["name"] or "").casefold().removesuffix(".exe"))
        if name in enabled:
            processes[p.pid] = name
    if not processes:
        return
    with ui.UIAutomationInitializerInThread():
        for window in ui.GetRootControl().GetChildren():
            pid = window.ProcessId
            if pid not in processes:
                continue
            name = processes[pid]
            controls = (
                (role, item.Name or "")
                for item, depth in islice(ui.WalkControl(window, maxDepth=40), 1800)
                if (
                    role := {"ButtonControl": "button", "TextControl": "text"}.get(
                        item.ControlTypeName
                    )
                )
            )
            yield (
                name,
                window.Name or name,
                (pid, window.NativeWindowHandle),
                *parse_controls(controls),
            )


def focus(row):
    pid, window = row["window"]
    if sys.platform == "darwin":
        import AppKit as A
        import ApplicationServices as AX

        app = A.NSRunningApplication.runningApplicationWithProcessIdentifier_(pid)
        if (
            not app
            or APP_NAMES.get(str(app.localizedName()).casefold()) != row["source"]
        ):
            return False
        err, title = AX.AXUIElementCopyAttributeValue(window, "AXTitle", None)
        if err or (title or row["source"]) != row["title"]:
            return False
        AX.AXUIElementSetAttributeValue(window, "AXMinimized", False)
        return bool(
            app.activateWithOptions_(A.NSApplicationActivateIgnoringOtherApps)
            and AX.AXUIElementPerformAction(window, "AXRaise") == 0
        )
    if sys.platform == "win32":
        import ctypes as c

        user = c.windll.user32
        owner = c.c_ulong()
        hwnd = c.c_void_p(window)
        user.GetWindowThreadProcessId(hwnd, c.byref(owner))
        title = c.create_unicode_buffer(2048)
        user.GetWindowTextW(hwnd, title, len(title))
        if owner.value != pid or (title.value or row["source"]) != row["title"]:
            return False
        if user.IsIconic(hwnd):
            user.ShowWindow(hwnd, 9)
        return bool(user.SetForegroundWindow(hwnd))
    return False


class DesktopChats:
    def __init__(self):
        self.rows = {}
        self.worker = None
        self.snapshot = None
        self.mode = 0

    def collect(self, mode):
        enabled = {1: ("Gemini",), 2: ("DeepSeek",), 3: ("Gemini", "DeepSeek")}[mode]
        try:
            scan = mac_windows if sys.platform == "darwin" else win_windows
            self.snapshot = mode, list(scan(enabled))
        except Exception:
            # A window may disappear during an accessibility query.
            self.snapshot = mode, []

    def poll(self, mode):
        if mode != self.mode:
            self.rows.clear()
            self.mode = mode
        if self.worker and self.worker.is_alive():
            return self.rows.values()
        if self.snapshot and self.snapshot[0] == mode:
            self.update(self.snapshot[1], int(time.time()))
        self.snapshot = None
        if mode:
            self.worker = threading.Thread(
                target=self.collect, args=(mode,), daemon=True
            )
            self.worker.start()
        return self.rows.values()

    def update(self, windows, now):
        current = {}
        for source, title, target, running, reply in windows:
            # A silent baseline prevents old replies from triggering notifications.
            token = hashlib.sha256(
                f"{target[0]}:{hash(target[1])}:{title}".encode()
            ).hexdigest()
            ident = source + ":" + token
            old = self.rows.get(ident, {})
            status, ts = old.get("status", "idle"), old.get("ts", now)
            if running:
                if status != "run":
                    ts = now
                status = "run"
            elif reply and reply != old.get("preview"):
                if old and (status == "run" or old.get("preview")):
                    status, ts = "done", now
                else:
                    status = "idle"
            elif status == "run" and old.get("settling"):
                status, ts = (
                    ("done", now)
                    if reply and reply != old.get("before")
                    else ("idle", ts)
                )
            current[ident] = dict(
                id=ident,
                source=source,
                title=title,
                project="桌面应用",
                status=status,
                ts=ts,
                preview=reply or old.get("preview", ""),
                before=old.get("before")
                if old.get("status") == "run"
                else old.get("preview"),
                settling=not running and status == "run",
                window=target,
            )
        self.rows = current
