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
        icon = self.normal_icon = self.user.LoadIconW(None, 32512)
        self.unread_icon = self.make_unread_icon()
        self.unread = 0
        self.data = NotifyIcon(
            c.sizeof(NotifyIcon), self.window, 1, 7, 0x8045, icon, "AgentPulse"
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

    def make_unread_icon(self):
        # 16x16 BGRA icon with transparent corners and a white outline.
        pixels = (c.c_uint32 * 256)()
        mask = (c.c_ubyte * 32)()
        for i in range(256):
            distance = (i % 16 - 7.5) ** 2 + (i // 16 - 7.5) ** 2
            if distance <= 36:
                pixels[i] = 0xFFFA5151 if distance <= 25 else 0xFFFFFFFF
            else:
                mask[i // 8] |= 128 >> (i % 8)
        self.user.CreateIcon.restype = w.HICON
        return self.user.CreateIcon(None, 16, 16, 1, 32, mask, pixels)

    def set_unread(self, count):
        if count == self.unread:
            return
        self.data.icon = (
            self.unread_icon if count and self.unread_icon else self.normal_icon
        )
        self.data.tip = f"AgentPulse · {count} 条未读" if count else "AgentPulse"
        if not self.active or self.shell.Shell_NotifyIconW(1, c.byref(self.data)):
            self.unread = count

    def add(self):
        self.active = bool(self.shell.Shell_NotifyIconW(0, c.byref(self.data)))

    def close(self):
        if self.active:
            self.shell.Shell_NotifyIconW(2, c.byref(self.data))
            self.active = False
        if self.unread_icon:
            self.user.DestroyIcon(w.HICON(self.unread_icon))
            self.unread_icon = None
        if self.bound:
            self.cc.RemoveWindowSubclass(self.window, self.callback, 42)
            self.bound = False
