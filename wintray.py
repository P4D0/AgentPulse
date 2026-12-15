"""Windows tray icon for the existing Tk event loop."""

import ctypes as c
from ctypes import wintypes as w


class NotifyIcon(c.Structure):
    _fields_ = [
        ("size", w.DWORD),
        ("window", w.HWND),
        ("id", w.UINT),
        ("flags", w.UINT),
        ("message", w.UINT),
        ("icon", w.HICON),
        ("tip", w.WCHAR * 128),
        ("state", w.DWORD),
        ("mask", w.DWORD),
        ("info", w.WCHAR * 256),
        ("version", w.UINT),
        ("title", w.WCHAR * 64),
        ("info_flags", w.DWORD),
        ("guid", c.c_byte * 16),
        ("balloon", w.HICON),
    ]


class Tray:
    def __init__(self, root):
        self.restore = False
        self.active = False
        self.user = c.windll.user32
        self.cc = c.windll.comctl32
        self.shell = c.windll.shell32
        self.window = w.HWND(root.winfo_id())
        self.user.LoadIconW.restype = w.HICON
        icon = self.user.LoadIconW(None, 32512)
        self.data = NotifyIcon(
            c.sizeof(NotifyIcon), self.window, 1, 7, 0x8045, icon, "AgentShelf"
        )
        proc = c.WINFUNCTYPE(
            c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM, c.c_size_t, c.c_size_t
        )
        self.cc.DefSubclassProc.restype = c.c_ssize_t
        self.cc.DefSubclassProc.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
        self.taskbar = self.user.RegisterWindowMessageW("TaskbarCreated")

        @proc
        def callback(hwnd, msg, wp, lp, ident, ref):
            if msg == self.data.message and lp in (0x202, 0x205):
                self.restore = True
                return 0
            if msg == self.taskbar:
                self.add()
            if msg == 0x82:
                self.close()
            return self.cc.DefSubclassProc(hwnd, msg, wp, lp)

        self.callback = callback
        self.bound = self.cc.SetWindowSubclass(self.window, self.callback, 42, 0)
        if self.bound:
            self.add()

    def add(self):
        self.active = bool(self.shell.Shell_NotifyIconW(0, c.byref(self.data)))

    def close(self):
        if self.active:
            self.shell.Shell_NotifyIconW(2, c.byref(self.data))
            self.active = False
        if self.bound:
            self.cc.RemoveWindowSubclass(self.window, self.callback, 42)
            self.bound = False
