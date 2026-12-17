from routing import urls, source_label, in_editor, request_editor, editor_result

"""AgentPulse desktop client for Windows. Tk requires no third-party UI runtime."""

import ctypes as C
from ctypes import wintypes as WT
import json
import os
import subprocess
import sys
import time
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from todos import Todos
import sqlite3
from monitor import Monitor, base, data_override
from sources import NAMES, transcript
from settings import options, pages, definitions, PROJECT_LABEL, open_project
from features import ReplyCards, Reminders, scoped, quiet


def read(name, fallback):
    try:
        return json.loads((base / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback


def save(name, value):
    tmp = base / (name + ".tmp")
    tmp.write_text(json.dumps(value), encoding="utf-8")
    tmp.replace(base / name)


def startup(enabled, migrate=False):
    import winreg

    with winreg.CreateKey(
        winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"
    ) as key:
        if migrate:
            try:
                winreg.QueryValueEx(key, "AgentShelf")
            except FileNotFoundError:
                return
        if enabled:
            cmd = (
                [sys.executable]
                if getattr(sys, "frozen", False)
                else [
                    str(Path(sys.executable).with_name("pythonw.exe")),
                    str(Path(__file__).resolve()),
                ]
            )
            winreg.SetValueEx(
                key, "AgentPulse", 0, winreg.REG_SZ, subprocess.list2cmdline(cmd)
            )
        else:
            try:
                winreg.DeleteValue(key, "AgentPulse")
            except FileNotFoundError:
                pass
        if migrate:
            winreg.DeleteValue(key, "AgentShelf")


def light(mode):
    if mode != 2:
        return mode == 1
    try:
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        ) as key:
            return bool(winreg.QueryValueEx(key, "AppsUseLightTheme")[0])
    except (ImportError, OSError):
        return False


def work_area(root):
    if sys.platform == "win32":
        area = WT.RECT()
        if C.windll.user32.SystemParametersInfoW(48, 0, C.byref(area), 0):
            return area.left, area.top, area.right, area.bottom
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


class Pulse:
    def __init__(self, root):
        self.root = root
        self.monitor = Monitor()
        self.tasks = Todos(base / "todos.sqlite3")
        root.bind("<Destroy>", self.close_database, add="+")
        self.todo_rows = self.tasks.rows()
        self.history_mode = False
        self.todo_cards = []
        self.editor = None
        self.pins = read("pins.json", [])
        self.alerts = Reminders()
        self.cards = ReplyCards()
        self.popup = tk.Toplevel(root)
        self.popup.withdraw()
        self.popup.overrideredirect(True)
        self.popup.attributes("-topmost", True)
        self.notice = tk.Canvas(self.popup, highlightthickness=1, cursor="hand2")
        self.notice.pack(fill="both", expand=True)
        self.notice.bind("<Button-1>", self.card_click)
        self.notice.bind(
            "<MouseWheel>",
            lambda e: self.notice.yview_scroll(-1 if e.delta > 0 else 1, "units"),
        )
        old = read("settings.json", {})
        self.p = {k: old[k] if old.get(k) in vals else d for k, d, vals, *_ in options}
        if sys.platform == "win32" and not data_override and self.p["login"]:
            try:
                startup(True, migrate=True)
            except OSError:
                pass
        self.rows = []
        self.visible = []
        self.hits = []
        self.tab = 0
        self.offset = 0
        self.page = None
        self.mini = False
        self.tucked = False
        self.hidden = False
        self.end = 0
        self.banner = ""
        self.drag = None
        self.key = 0
        self.query = tk.StringVar()
        self.query.trace_add("write", lambda *_: self.reset())
        self.left, self.top, self.right, self.bottom = work_area(root)
        w, h = read("size.json", [422, 565])
        self.w = max(370, min(w, self.right - self.left))
        self.h = max(460, min(h, self.bottom - self.top))
        self.x = self.right - self.w - 28
        self.y = self.top + 36
        root.title("AgentPulse")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        self.canvas = tk.Canvas(root, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.search = tk.Entry(
            root,
            textvariable=self.query,
            relief="flat",
            font=("Microsoft YaHei UI", 10),
        )
        for event, fn in [
            ("ButtonPress-1", self.down),
            ("B1-Motion", self.move),
            ("ButtonRelease-1", self.up),
            ("Motion", self.cursor),
            ("MouseWheel", self.wheel),
        ]:
            self.canvas.bind("<" + event + ">", fn)
        root.bind(
            "<Escape>",
            lambda e: self.minimize() if self.page is None else self.settings(None),
        )
        self.tray = None
        self.pending_tabs = {}
        if sys.platform == "win32":
            from wintray import Tray

            self.tray = Tray(root)
        self.position()
        self.shortcut(self.p["key"])
        self.refresh()
        self.poll()

    def close_database(self, event):
        if event.widget is self.root:
            self.tasks.db.close()

    def position(self):
        w, h = self.w, self.h
        x, y = self.x, self.y
        if self.mini:
            w, h = 238, 48
            x, y = self.mx, self.my
            if self.tucked:
                if self.side in ("l", "r"):
                    if self.side == "r":
                        x += w - 10
                    w = 10
                else:
                    if self.side == "b":
                        y += h - 10
                    x += 92
                    w = 54
                    h = 10
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def shortcut(self, key):
        if sys.platform != "win32" or key == self.key:
            return
        u = C.windll.user32
        if key and not u.RegisterHotKey(
            None, 410 + key, 0x4003, {1: 67, 2: 70, 3: 32}[key]
        ):
            self.p["key"] = self.key
            messagebox.showwarning("AgentPulse", "快捷键已占用，请在通用设置中更换。")
            return
        if self.key:
            u.UnregisterHotKey(None, 410 + self.key)
        self.key = key

    def edit_task(self, row=None):
        if self.editor and self.editor.winfo_exists():
            self.editor.lift()
            return
        from datetime import datetime, timedelta

        panel = self.editor = tk.Toplevel(self.root)
        panel.title("编辑待办" if row else "新建待办")
        panel.attributes("-topmost", True)
        panel.resizable(False, False)
        self.edit_id = row["id"] if row else None
        body = tk.Frame(panel, padx=18, pady=14)
        body.pack()

        def heading(label):
            tk.Label(body, text=label).pack(anchor="w", pady=(6, 3))

        heading("标题")
        title = tk.Entry(body, width=42)
        title.pack(fill="x")
        title.focus_set()
        heading("详情（选填）")
        details = tk.Text(body, width=42, height=5, wrap="word")
        details.pack()
        heading("提醒时间（年-月-日 时:分）")
        when = tk.Entry(body)
        when.pack(fill="x")
        fmt = "%Y-%m-%d %H:%M"

        def set_time(value):
            when.delete(0, "end")
            when.insert(0, value.strftime(fmt))

        def quick(minutes):
            now = datetime.now()
            set_time(
                now + timedelta(minutes=minutes)
                if minutes
                else (now + timedelta(days=1)).replace(hour=9, minute=0)
            )

        if row:
            title.insert(0, row["title"])
            details.insert("1.0", row["details"])
            set_time(datetime.fromtimestamp(row["due"]))
        else:
            quick(10)
        shortcuts = tk.Frame(body)
        shortcuts.pack(fill="x", pady=8)
        for label, mins in [("10 分钟后", 10), ("1 小时后", 60), ("明天 9 点", 0)]:
            tk.Button(shortcuts, text=label, command=lambda m=mins: quick(m)).pack(
                side="left", expand=True, fill="x"
            )

        def submit():
            try:
                due = datetime.strptime(when.get().strip(), fmt).timestamp()
            except (ValueError, OverflowError, OSError):
                messagebox.showwarning(
                    "提醒时间", "请按 YYYY-MM-DD HH:MM 填写有效时间", parent=panel
                )
                return
            self.change_task(
                row, "save", title.get(), details.get("1.0", "end-1c"), due
            )

        bar = tk.Frame(body)
        bar.pack(fill="x", pady=5)
        if row:
            tk.Button(
                bar, text="删除", command=lambda: self.change_task(row, "delete")
            ).pack(side="left")
        tk.Button(bar, text="保存", command=submit, width=8).pack(side="right")
        tk.Button(bar, text="取消", command=panel.destroy, width=8).pack(side="right")
        panel.bind("<Escape>", lambda e: panel.destroy())
        title.bind("<Return>", lambda e: submit())
        when.bind("<Return>", lambda e: submit())

    def change_task(self, row, action, *values):
        ident = row["id"] if row else None
        editing = self.editor and self.editor.winfo_exists() and self.edit_id == ident
        parent = self.editor if editing else self.root
        if action == "delete" and not messagebox.askyesno(
            "删除待办", row["title"], parent=parent
        ):
            return
        try:
            if action == "save":
                self.tasks.save(*values, ident=ident)
                if not row:
                    self.history_mode = False
                    self.query.set("")
            else:
                self.tasks.change(ident, action)
            self.todo_rows = self.tasks.rows()
        except (ValueError, sqlite3.Error) as exc:
            messagebox.showerror("未能保存待办", str(exc), parent=parent)
            return
        if editing and action != "dismiss":
            self.editor.destroy()
        self.reset()
        self.poll_tasks()

    def poll_tasks(self):
        fresh = self.tasks.due(
            self.todo_rows,
            time.time(),
            quiet(self.p["quiet"], time.localtime().tm_hour),
        )
        if fresh == self.todo_cards:
            return
        added = {r["id"] for r in fresh} - {r["id"] for r in self.todo_cards}
        self.todo_cards = fresh
        self.show_card()
        if added and self.p["sound"] and sys.platform == "win32":
            import winsound

            winsound.PlaySound(
                ["", "SystemAsterisk", "SystemNotification", "SystemExclamation"][
                    self.p["sound"]
                ],
                winsound.SND_ALIAS | winsound.SND_ASYNC,
            )

    def history_toggle(self):
        self.history_mode = not self.history_mode
        self.query.set("")
        self.reset()

    def show_card(self):
        if not self.cards.items and not self.todo_cards:
            self.popup.withdraw()
            return
        w = 365
        self.pitch = 111 if self.p["preview"] else 80
        self.todo_pitch = 136
        total = self.pitch * len(self.cards.items) + self.todo_pitch * len(
            self.todo_cards
        )
        h = min(total, self.bottom - self.top - 18)
        x, y = (self.mx, self.my) if self.mini else (self.x, self.y)
        self.popup.geometry(
            f"{w}x{h}+{max(self.left + 18, min(self.right - w - 18, x))}+{max(self.top + 9, min(self.bottom - h - 9, y))}"
        )
        c = self.notice
        c.delete("all")
        c.configure(
            bg=self.bg,
            highlightbackground=self.dim,
            scrollregion=(0, 0, w, total),
            yscrollincrement=30,
        )
        c.yview_moveto(0)
        for i, r in enumerate(self.todo_cards + self.cards.items):
            task = i < len(self.todo_cards)
            top = (
                min(i, len(self.todo_cards)) * self.todo_pitch
                + max(0, i - len(self.todo_cards)) * self.pitch
            )

            def label(x, y, text, col, size):
                from tkinter.font import Font

                font = Font(family="Microsoft YaHei UI", size=-size)
                if len(text) > 1 and font.measure(text) > w - 32:
                    text = text[:80]
                    while text and font.measure(text + "…") > w - 32:
                        text = text[:-1]
                    text += "…"
                c.create_text(
                    x,
                    top + y,
                    text=text,
                    fill=col,
                    font=("Microsoft YaHei UI", -size),
                    anchor="w",
                )

            if task:
                label(
                    15,
                    20,
                    "待办提醒  ·  "
                    + time.strftime("%m/%d %H:%M", time.localtime(r["due"])),
                    self.accent,
                    14,
                )
                label(332, 20, "×", self.dim, 22)
                label(15, 48, r["title"], self.fg, self.p["font"])
                label(
                    15,
                    74,
                    (" ".join(r["details"].split()) if self.p["preview"] else "")
                    or "点击查看待办",
                    self.dim,
                    13,
                )
                for x, title, fill, ink in [
                    (15, "延期 10 分钟", self.card, self.fg),
                    (187, "完成", self.accent, self.bg),
                ]:
                    c.create_rectangle(
                        x, top + 92, x + 162, top + 124, fill=fill, width=0
                    )
                    c.create_text(
                        x + 81,
                        top + 108,
                        text=title,
                        fill=ink,
                        font=("Microsoft YaHei UI", -13, "bold"),
                    )
                c.create_line(10, top + 135, 355, top + 135, fill=self.dim)
                continue
            label(15, 20, "新回复  ·  " + source_label(r), self.accent, 14)
            label(332, 20, "×", self.dim, 22)
            label(15, 52, r["title"], self.fg, self.p["font"])
            if self.p["preview"]:
                label(
                    15, 85, r["preview"] or "点击查看对话", self.dim, self.p["font"] - 1
                )
            c.create_line(
                10, top + self.pitch - 1, 355, top + self.pitch - 1, fill=self.accent
            )
        self.popup.deiconify()
        self.popup.lift()

    def card_click(self, event):
        pos = int(self.notice.canvasy(event.y))
        offset = self.todo_pitch * len(self.todo_cards)
        if 0 <= pos < offset:
            i, y = divmod(pos, self.todo_pitch)
            row = self.todo_cards[i]
            if event.x > 321 and y < 36:
                return self.change_task(row, "dismiss")
            if 92 <= y <= 124:
                if 15 <= event.x <= 177:
                    return self.change_task(row, "later")
                if 187 <= event.x <= 349:
                    return self.change_task(row, "done")
                return
            return self.edit_task(row)
        i, y = divmod(pos - offset, self.pitch)
        if not 0 <= i < len(self.cards.items):
            return
        row = self.cards.items[i]
        if not (y < 36 and event.x > 321):
            if row.get("summary"):
                if self.mini:
                    self.minimize()
                self.tab = 2
                self.page = None
                self.hidden = False
                self.query.set("")
                self.root.deiconify()
                self.root.lift()
                self.reset()
            elif not self.open(row):
                return
        if i < len(self.cards.items) and self.cards.items[i] is row:
            self.cards.items.pop(i)
        self.cards.restart(self.p["notify"], time.time())
        self.show_card()

    def close_panel(self):
        if self.p["close_action"]:
            self.root.destroy()
        elif self.tray and self.tray.active:
            self.hidden = True
            self.page = None
            self.root.withdraw()
        else:
            self.minimize()

    def poll(self):
        if self.tray and self.tray.restore:
            self.cards.items.clear()
            self.show_card()
            self.tray.restore = False
            self.hidden = False
            self.root.deiconify()
            if self.mini:
                self.minimize()
            self.settings(None)
            self.root.lift()
        for ticket, (row, deadline) in list(self.pending_tabs.items()):
            ok = editor_result(ticket, time.monotonic() >= deadline)
            if ok is None:
                continue
            del self.pending_tabs[ticket]
            if ok:
                self.mark([row])
                self.cards.items[:] = [
                    r
                    for r in self.cards.items
                    if (r["id"], r.get("ts")) != (row["id"], row["ts"])
                ]
                self.show_card()
            else:
                messagebox.showwarning(
                    "AgentPulse",
                    "请打开 VS Code 并启用最新版 AgentPulse 扩展。Codex 对话还需启用 Codex 扩展。",
                )
        flag = base / "show"
        if flag.exists():
            flag.unlink(missing_ok=True)
            self.cards.items.clear()
            self.show_card()
            self.hidden = False
            self.root.deiconify()
            if self.mini:
                self.minimize()
            self.root.lift()
        if self.cards.items:
            x, y = self.root.winfo_pointerxy()
            inside = (
                0 <= x - self.popup.winfo_rootx() < 365
                and 0 <= y - self.popup.winfo_rooty() < self.popup.winfo_height()
            )
            if not self.cards.tick(time.time(), inside):
                self.show_card()
        if sys.platform == "win32":
            msg = WT.MSG()
            while C.windll.user32.PeekMessageW(C.byref(msg), None, 0x312, 0x312, 1):
                if self.mini:
                    self.minimize()
                elif self.hidden:
                    self.cards.items.clear()
                    self.show_card()
                    self.hidden = False
                    self.root.deiconify()
                    self.root.lift()
                else:
                    self.hidden = True
                    self.root.withdraw()
        if self.mini and self.p["hide"] and not self.drag and not self.cards.items:
            x, y = self.root.winfo_pointerxy()
            inside = (
                0 <= x - self.root.winfo_rootx() < self.root.winfo_width()
                and 0 <= y - self.root.winfo_rooty() < self.root.winfo_height()
            )
            if inside:
                self.deadline = max(self.deadline, time.time() + self.p["hide"])
            tucked = not inside and time.time() > self.deadline
            if tucked != self.tucked:
                self.tucked = tucked
                self.position()
                self.draw()
        self.root.after(100, self.poll)

    def dock(self, x, y):
        l, t, r, b = self.left, self.top, self.right, self.bottom
        x = max(l, min(x, r - 238))
        y = max(t, min(y, b - 48))
        _, self.side, self.mx, self.my = min(
            [
                (x - l, "l", l, y),
                (r - x - 238, "r", r - 238, y),
                (y - t, "t", x, t),
                (b - y - 48, "b", x, b - 48),
            ]
        )
        self.deadline = time.time() + self.p["hide"]

    def minimize(self):
        self.cards.items.clear()
        self.show_card()
        self.page = None
        self.mini = not self.mini
        self.tucked = False
        if self.mini:
            self.dock(
                self.x + (self.w - 238 if self.x + self.w / 2 > self.right / 2 else 0),
                self.y,
            )
        self.position()
        self.draw()

    def show_project(self):
        if not open_project():
            messagebox.showwarning("AgentPulse", "无法打开浏览器，请检查默认设置。")

    def settings(self, page):
        self.page = page
        self.draw()

    def reset(self):
        self.offset = 0
        self.draw()

    def filtered(self):
        src = self.p["provider"]
        return scoped(
            [r for r in self.rows if not src or r["source"] == NAMES[src]],
            self.pins,
            self.p["scope"],
            time.time(),
        )

    def refresh(self):
        self.rows = self.monitor.scan(self.p["desktop"])
        alerts = self.alerts.poll(self.filtered(), self.p, time.time())
        if alerts and (self.hidden or self.mini):
            self.cards.push(
                alerts,
                self.p["notify"],
                time.time(),
                self.p["cards"],
                sum(r["status"] == "new" for r in self.filtered()),
            )
            if self.cards.items:
                self.show_card()
        if alerts and (not self.hidden or self.cards.items):
            reason, row = alerts[0]
            self.banner = reason + " · " + row["title"]
            self.end = time.time() + (self.p["notify"] if self.p["notify"] > 0 else 5)
            if self.mini and not self.cards.items and self.p["notify"]:
                self.tucked = False
                self.deadline = self.end
                self.position()
            if self.p["sound"] and sys.platform == "win32":
                import winsound

                winsound.PlaySound(
                    ["", "SystemAsterisk", "SystemNotification", "SystemExclamation"][
                        self.p["sound"]
                    ],
                    winsound.SND_ALIAS | winsound.SND_ASYNC,
                )
            if not self.cards.items:
                self.root.lift()
        self.draw()
        self.poll_tasks()
        self.root.after(3000, self.refresh)

    def btn(self, x, y, w, h, label, action, selected=False):
        c = self.canvas
        c.create_rectangle(
            x, y, x + w, y + h, fill=self.accent if selected else self.card, width=0
        )
        c.create_text(
            x + w / 2,
            y + h / 2,
            text=label,
            fill=self.bg if selected else self.fg,
            font=("Microsoft YaHei UI", -10 if w < 65 else -13, "bold"),
        )
        self.hits.append((x, y, x + w, y + h, action))

    def draw(self):
        c = self.canvas
        c.delete("all")
        self.hits = []
        self.search.place_forget()
        self.root.attributes("-alpha", self.p["opacity"] / 100)
        self.bg, self.fg, self.dim, self.accent, self.card, self.blue = (
            ("#f8fafc", "#182633", "#52667a", "#00745f", "#e8eef4", "#185bbc")
            if light(self.p["theme"])
            else ("#192025", "#f4f7f8", "#afc0c9", "#6ee7c1", "#29363f", "#86bfff")
        )
        c.configure(bg=self.bg)
        items = self.filtered()
        new = sum(r["status"] == "new" for r in items)
        run = sum(r["status"] == "run" for r in items)
        w, h = self.w, self.h

        def text(x, y, s, n=13, col=None, bold=False):
            c.create_text(
                x,
                y,
                text=s,
                anchor="w",
                fill=col or self.fg,
                font=("Microsoft YaHei UI", -n, "bold" if bold else "normal"),
            )

        if self.tray:
            self.tray.set_unread(new)
        if self.tucked:
            c.configure(bg=self.accent if new else self.blue if run else self.dim)
            if new:
                x, y = (5, 8) if self.side in ("l", "r") else (8, 5)
                c.create_oval(x - 5, y - 5, x + 5, y + 5, fill=self.bg, width=0)
                c.create_oval(
                    x - 3, y - 3, x + 3, y + 3, fill="#FA5151", width=0, tags="unread"
                )
            return
        c.create_line(
            28,
            14,
            12,
            14,
            12,
            31,
            16,
            31,
            16,
            37,
            24,
            31,
            33,
            31,
            33,
            24,
            width=2,
            fill=self.accent,
        )
        c.create_line(34, 9, 34, 21, fill=self.accent, width=2)
        c.create_line(28, 15, 40, 15, fill=self.accent, width=2)
        banner = self.banner if time.time() < self.end else ""
        if self.mini:
            text(
                48,
                24,
                banner[:10] or f"{new} 新回复    {run} 回复中",
                14,
                self.accent,
                True,
            )
            self.btn(194, 6, 38, 36, "⤢", self.minimize)
            return
        text(
            48,
            24,
            banner[:14] or "AgentPulse",
            15,
            self.accent if banner else self.fg,
            True,
        )
        self.btn(
            w - 122 + (0 if self.p["show_close"] else 38),
            9,
            36,
            30,
            "⚙",
            lambda: self.settings(0 if self.page is None else None),
        )
        self.btn(
            w - 82 + (0 if self.p["show_close"] else 38), 9, 34, 30, "−", self.minimize
        )
        if self.p["show_close"]:
            self.btn(w - 44, 9, 34, 30, "×", self.close_panel)
        if self.page is not None:
            for j, (name, _) in enumerate(pages):
                step = (w - 24) / 4
                self.btn(
                    12 + step * j,
                    54,
                    step - 3,
                    32,
                    name,
                    lambda j=j: self.settings(j),
                    self.page == j,
                )
            available = h - 163 - (42 if self.page == 3 else 0)
            for i, k in enumerate(pages[self.page][1]):
                _, _, vals, label, caps = definitions[k]
                if k == "key":
                    caps = ("关闭", "Ctrl Alt C", "Ctrl Alt F", "Ctrl Alt 空格")
                y = 106 + i * min(100, available // len(pages[self.page][1]))
                text(16, y, label, 14, None, True)
                step = (w - 26) / len(vals)
                for j, v in enumerate(vals):
                    self.btn(
                        13 + step * j,
                        y + 15,
                        step - 3,
                        33,
                        caps[j],
                        lambda k=k, v=v: self.setopt(k, v),
                        self.p[k] == v,
                    )
            width = w - 148 if self.page == 3 else w - 30
            self.btn(15, h - 49, width, 34, "返回对话", lambda: self.settings(None))
            if self.page == 3:
                self.btn(15, h - 91, w - 30, 34, PROJECT_LABEL, self.show_project)
                self.btn(w - 125, h - 49, 110, 34, "退出应用", self.root.destroy)
            return

        def select(i):
            if (self.tab == 3) != (i == 3):
                self.query.set("")
            self.tab = i
            self.reset()

        for i, label in enumerate(
            [
                f"全部 {len(items)}",
                f"回复中 {run}",
                f"新回复 {new}",
                f"待办 {sum(r['completed'] is None for r in self.todo_rows)}",
            ]
        ):
            step = (w - 24) / 4
            self.btn(
                12 + i * step,
                51,
                step - 4,
                32,
                label,
                lambda i=i: select(i),
                i == self.tab,
            )
        text(15, 106, "搜索", 13, self.dim)
        self.search.configure(fg=self.fg, bg=self.card, insertbackground=self.fg)
        self.search.place(x=56, y=92, width=w - 71, height=28)
        q = self.query.get().casefold()
        order = {s: i for i, s in enumerate(self.pins)}
        if self.tab == 3:
            self.visible = [
                r
                for r in self.todo_rows
                if (r["completed"] is not None) == self.history_mode
                and q in (r["title"] + " " + r["details"]).casefold()
            ]
        else:
            self.visible = sorted(
                [
                    r
                    for r in items
                    if (not self.tab or r["status"] == ["", "run", "new"][self.tab])
                    and q
                    in (r["source"] + " " + r["title"] + " " + r["project"]).casefold()
                ],
                key=lambda r: order.get(r["id"], len(order)),
            )
        font = self.p["font"]
        row_h = (77 if self.p["preview"] else 54) + (font - 14) * 3
        count = max(1, (h - 173) // row_h)
        self.max_offset = max(0, len(self.visible) - count)
        self.offset = min(self.offset, self.max_offset)

        from tkinter.font import Font

        title_font = Font(
            root=self.root, family="Microsoft YaHei UI", size=-font, weight="bold"
        )
        preview_font = Font(root=self.root, family="Microsoft YaHei UI", size=1 - font)
        meta_font = Font(root=self.root, family="Microsoft YaHei UI", size=2 - font)

        def clip(s, face, width):
            if face.measure(s) <= width:
                return s
            lo, hi = 0, len(s)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if face.measure(s[:mid] + "…") <= width:
                    lo = mid
                else:
                    hi = mid - 1
            return s[:lo] + "…"

        left, pin_x, right = 24, w - 43, w - 36
        for i, r in enumerate(self.visible[self.offset : self.offset + count]):
            y = 129 + i * row_h
            if self.tab == 3:
                done = self.history_mode
                expired = not done and r["due"] <= time.time()
                self.btn(
                    12,
                    y + 3,
                    32,
                    27,
                    "✓" if done else "○",
                    lambda r=r: self.change_task(
                        r, "undo" if r["completed"] is not None else "done"
                    ),
                    done,
                )
                text(52, y + 16, clip(r["title"], title_font, w - 86), font, None, True)
                if self.p["preview"]:
                    text(
                        52,
                        y + font + 23,
                        clip(
                            " ".join(r["details"].split()) or "无详情",
                            preview_font,
                            w - 86,
                        ),
                        font - 1,
                        self.dim,
                    )
                stamp = time.strftime(
                    "%m/%d %H:%M", time.localtime(r["completed"] or r["due"])
                )
                text(
                    52,
                    y + row_h - 15,
                    ("已完成  " if done else "已到期  " if expired else "提醒  ")
                    + stamp,
                    12,
                    "#ED5959" if expired else self.dim,
                )
                self.btn(
                    w - 80,
                    y + row_h - 28,
                    60,
                    25,
                    "删除" if done else "编辑",
                    lambda r=r: (
                        self.change_task(r, "delete")
                        if r["completed"] is not None
                        else self.edit_task(r)
                    ),
                )
                self.hits.append(
                    (
                        10,
                        y,
                        w - 10,
                        y + row_h,
                        lambda r=r: (
                            messagebox.showinfo(
                                r["title"], r["details"] or "无详情", parent=self.root
                            )
                            if r["completed"] is not None
                            else self.edit_task(r)
                        ),
                    )
                )
                c.create_line(16, y + row_h - 1, w - 16, y + row_h - 1, fill=self.card)
                continue
            k = r["status"]
            col = self.accent if k == "new" else self.blue if k == "run" else self.dim
            unread = k == "new"
            compact_dot = unread and not self.p["preview"]
            title_end = pin_x - (40 if compact_dot else 23)
            text(
                left,
                y + 16,
                clip(r["title"], title_font, title_end - left),
                font,
                None,
                True,
            )
            preview_y = y + font + 23
            if self.p["preview"]:
                text(
                    left,
                    preview_y,
                    clip(
                        r["preview"] or "暂无回复",
                        preview_font,
                        (pin_x - 15 if unread else right) - left,
                    ),
                    font - 1,
                    self.dim,
                )
            if unread:
                x, cy = (pin_x - 26, y + 16) if compact_dot else (pin_x, preview_y)
                c.create_oval(x - 4, cy - 4, x + 4, cy + 4, fill="#FA5151", width=0)
            status = {
                "run": "回复中",
                "new": "新回复",
                "done": "已完成",
                "fail": "失败",
                "stop": "已中断",
            }.get(k, "历史")
            if (
                k == "run"
                and self.p["timeout"]
                and time.time() - r["ts"] >= 60 * self.p["timeout"]
            ):
                status = "已超时"
            stamp = time.strftime("%m/%d %H:%M", time.localtime(r["ts"]))
            time_x = right - meta_font.measure(stamp)
            meta = "  ·  ".join(filter(None, (status, source_label(r), r["project"])))
            text(
                left,
                y + row_h - 15,
                clip(meta, meta_font, time_x - left - 10),
                font - 2,
                col,
            )
            text(time_x, y + row_h - 15, stamp, font - 2, self.dim)
            c.create_line(left, y + row_h - 1, right, y + row_h - 1, fill=self.card)
            self.btn(
                pin_x - 16,
                y + 2,
                32,
                28,
                "★" if r["id"] in order else "☆",
                lambda r=r: self.pin(r),
                r["id"] in order,
            )
            self.hits.append((10, y, w - 10, y + row_h, lambda r=r: self.open(r)))
        if self.tab == 3:
            if not self.visible:
                text(
                    24,
                    155,
                    "暂无匹配的待办"
                    if q
                    else "暂无已完成待办"
                    if self.history_mode
                    else "暂无待办，点击右下角新建",
                    13,
                    self.dim,
                )
            self.btn(
                15,
                h - 38,
                116,
                29,
                "‹ 返回待办"
                if self.history_mode
                else "已完成 "
                + str(sum(r["completed"] is not None for r in self.todo_rows)),
                self.history_toggle,
            )
            self.btn(w - 149, h - 38, 111, 29, "＋ 新建待办", self.edit_task, True)
            return
        if not self.visible:
            text(25, 155, "暂无对话，请检查来源或筛选条件", 13, self.dim)
        text(
            15,
            h - 23,
            "免打扰中"
            if quiet(self.p["quiet"], time.localtime().tm_hour)
            else f"本机同步  ·  {len(self.visible)} 条",
            12,
            self.dim,
        )
        self.btn(w - 149, h - 38, 111, 29, "全部标为已读", lambda: self.mark(items))
        for n in [15, 21]:
            c.create_line(w - n, h - 8, w - 8, h - n, fill=self.dim, width=2)

    def setopt(self, k, v):
        if k == "login":
            try:
                startup(v)
            except OSError as e:
                messagebox.showerror("启动设置", str(e))
                return
        self.p[k] = v
        if k == "key":
            self.shortcut(v)
        save("settings.json", self.p)
        self.reset()

    def mark(self, rows):
        self.monitor.mark(rows)
        for r in rows:
            if r["status"] == "new":
                r["status"] = "done"
        self.draw()

    def pin(self, r):
        i = r["id"]
        if i in self.pins:
            self.pins.remove(i)
        else:
            self.pins.insert(0, i)
        save("pins.json", self.pins)
        self.reset()

    def open(self, r):
        alternate = sys.platform == "win32" and bool(
            C.windll.user32.GetKeyState(0x10) & 0x8000
        )
        preference = self.p["open_preference"]
        if in_editor(r, alternate, preference):
            try:
                ticket = request_editor(base, r)
            except (OSError, ValueError):
                messagebox.showerror("AgentPulse", "无法请求打开 VS Code 对话。")
                return
            self.pending_tabs[ticket] = (r, time.monotonic() + 12)
            return
        if "window" in r:
            from desktop import focus

            if not focus(r):
                return False
        elif r["source"] == "Codex" and sys.platform == "win32":
            for url in urls(r, alternate, preference):
                try:
                    os.startfile(url)
                    break
                except OSError:
                    continue
            else:
                messagebox.showinfo("AgentPulse", "未找到可打开此对话的客户端。")
                return
        else:
            window = tk.Toplevel(self.root)
            window.title(r["title"])
            window.attributes("-topmost", True)
            view = tk.Text(
                window,
                wrap="word",
                font=("Microsoft YaHei UI", -self.p["font"]),
                bg=self.bg,
                fg=self.fg,
                padx=16,
                pady=12,
            )
            view.pack(fill="both", expand=True)
            view.insert("end", transcript(r) if r.get("path") else r["preview"])
            view.see("end")
            view.configure(state="disabled")
        self.mark([r])
        return True

    def wheel(self, e):
        if self.page is None and not self.mini:
            self.offset = max(0, self.offset + (-1 if e.delta > 0 else 1))
            self.draw()

    def edge(self, e):
        if self.mini:
            return ""
        if e.x > self.w - 30 and e.y > self.h - 30:
            return "rb"
        return ("l" if e.x < 6 else "r" if e.x > self.w - 6 else "") + (
            "t" if e.y < 6 else "b" if e.y > self.h - 6 else ""
        )

    def cursor(self, e):
        k = self.edge(e)
        self.canvas.configure(
            cursor="size_nw_se"
            if k in ("lt", "rb")
            else "size_ne_sw"
            if len(k) == 2
            else "sb_h_double_arrow"
            if k in ("r", "l")
            else "sb_v_double_arrow"
            if k
            else "arrow"
        )

    def down(self, e):
        if self.tucked:
            return
        edge = self.edge(e)
        if not edge:
            for x, y, r, b, fn in self.hits:
                if x <= e.x < r and y <= e.y < b:
                    fn()
                    return
            if e.y > 48:
                return
        self.drag = (
            e.x_root,
            e.y_root,
            self.mx if self.mini else self.x,
            self.my if self.mini else self.y,
            self.w,
            self.h,
            edge,
        )

    def move(self, e):
        if not self.drag:
            return
        sx, sy, x, y, w, h, k = self.drag
        dx, dy = e.x_root - sx, e.y_root - sy
        if self.mini:
            self.mx = x + dx
            self.my = y + dy
        elif not k:
            self.x = max(self.left, min(self.right - w, x + dx))
            self.y = max(self.top, min(self.bottom - h, y + dy))
        else:
            if "r" in k:
                self.w = max(370, min(self.right - x, w + dx))
            if "b" in k:
                self.h = max(460, min(self.bottom - y, h + dy))
            if "l" in k:
                self.x = max(self.left, min(x + w - 370, x + dx))
                self.w = w + x - self.x
            if "t" in k:
                self.y = max(self.top, min(y + h - 460, y + dy))
                self.h = h + y - self.y
            self.draw()
        self.position()

    def up(self, e):
        if not self.drag:
            return
        self.drag = None
        if self.mini:
            self.dock(self.mx, self.my)
            self.position()
        else:
            save("size.json", [self.w, self.h])


if __name__ == "__main__":
    if sys.platform == "win32":
        C.windll.user32.SetProcessDPIAware()
        C.windll.kernel32.CreateMutexW.restype = WT.HANDLE
        lock = C.windll.kernel32.CreateMutexW(None, False, "Local\\AgentPulseDesktop")
        if C.windll.kernel32.GetLastError() == 183:
            (base / "show").touch()
            sys.exit()
    root = tk.Tk()
    ui = Pulse(root)
    root.mainloop()
