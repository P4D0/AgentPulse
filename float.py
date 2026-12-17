from routing import urls, source_label, in_editor, request_editor, editor_result
import AppKit as A, fcntl, traceback, sys
from monitor import Monitor, base, time, json, data_override
from sources import NAMES, transcript
from features import ReplyCards, Hotkey, Reminders, login_start, quiet, scoped, agent

lock = open(base / "running.lock", "w")
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    (base / "show").touch()
    sys.exit()
app = A.NSApplication.sharedApplication()
app.setActivationPolicy_(A.NSApplicationActivationPolicyAccessory)
R = A.NSMakeRect
W, H = 392, 564
ROW = 78
size_file = base / "size.json"


def resize_frame(f, edge, dx, dy, s):
    l, b = f.origin
    r, t = A.NSMaxX(f), A.NSMaxY(f)
    if "l" in edge:
        l = min(r - 334, max(s.origin.x, l + dx))
    if "r" in edge:
        r = max(l + 334, min(A.NSMaxX(s), r + dx))
    if "t" in edge:
        t = max(b + 410, min(A.NSMaxY(s), t + dy))
    if "b" in edge:
        b = min(t - 410, max(s.origin.y, b + dy))
    return R(l, b, r - l, t - b)


def layout(frame):
    global W, H
    W, H = map(round, frame.size)
    win.setFrame_display_(frame, False)
    search.setFrame_(R(16, 96, W - 32, 26))
    scroll.setFrame_(R(7, 130, W - 14, H - 172))
    render()
    win.invalidateCursorRectsForView_(back)
    win.invalidateShadow()


GRIP = 30


def edges(x, y):
    if x >= W - GRIP and y >= H - GRIP:
        return "rb"

    return ("l" if x < 7 else "r" if x >= W - 7 else "") + (
        "t" if y < 7 else "b" if y >= H - 7 else ""
    )


bg = "192025"
fg = "F4F7F8"
muted = "9BAAB2"
mint = "6EE7C1"
blue = "86BFFF"
labels = {
    "new": ("新回复", mint),
    "run": ("回复中", blue),
    "done": ("已完成", muted),
    "stop": ("已中断", "D4AC80"),
    "fail": ("失败", "FF967F"),
    "unknown": ("历史", muted),
    "idle": ("待确认", "D4AC80"),
}
day = {
    bg: "FAFBFD",
    fg: "172634",
    muted: "536779",
    mint: "007660",
    blue: "175BB0",
    "404D55": "BDCAD4",
    "354049": "E3EBF1",
    "242E35": "EFF3F7",
    "203A36": "DDF5ED",
    "223241": "E5F0FD",
    "293239": "DEE6EC",
    "C4D0D6": "394E61",
    "D4AC80": "92520C",
    "FF967F": "BB362D",
}


def apply_theme():
    global light, ROW
    mode = prefs["theme"]
    names = [A.NSAppearanceNameAqua, A.NSAppearanceNameDarkAqua]
    light = mode == 1 or (
        mode == 2
        and app.effectiveAppearance().bestMatchFromAppearancesWithNames_(names)
        == names[0]
    )
    win.setAppearance_(A.NSAppearance.appearanceNamed_(names[0 if light else 1]))
    ROW = (78 if prefs["preview"] else 57) + (prefs["font"] - 14) * (
        3 if prefs["preview"] else 2
    )


def color(h):
    if light:
        h = day.get(h, h)
    return A.NSColor.colorWithSRGBRed_green_blue_alpha_(
        *[int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)], 1
    )


def stroke(c, width):
    color(c).setStroke()
    path = A.NSBezierPath.bezierPath()
    path.setLineWidth_(width)
    path.setLineCapStyle_(A.NSLineCapStyleRound)
    path.setLineJoinStyle_(A.NSLineJoinStyleRound)
    return path


def logo():
    # Open speech bubble with a four-point glint.
    p = stroke(mint, 1.9)
    p.moveToPoint_((27, 17))
    p.lineToPoint_((22, 17))
    p.curveToPoint_controlPoint1_controlPoint2_((17, 22), (19, 17), (17, 19))
    p.lineToPoint_((17, 30))
    p.curveToPoint_controlPoint1_controlPoint2_((21, 35), (17, 33), (18, 34))
    for q in [(21, 39), (27, 35), (33, 35)]:
        p.lineToPoint_(q)
    p.curveToPoint_controlPoint1_controlPoint2_((38, 30), (36, 35), (38, 33))
    p.lineToPoint_((38, 27))
    p.moveToPoint_((22, 26))
    p.lineToPoint_((30, 26))
    p.stroke()
    p = stroke(mint, 1.6)
    p.moveToPoint_((36, 12))
    for end in [(42, 18), (36, 24), (30, 18), (36, 12)]:
        p.curveToPoint_controlPoint1_controlPoint2_(end, (36, 18), (36, 18))
    p.stroke()


def pin_icon(x, y, active):
    p = stroke(mint if active else muted, 1.9 if active else 1.35)
    p.moveToPoint_((x - 4, y - 8))
    for dx, dy in [
        (7, -8),
        (6, -6),
        (6, -1),
        (9, 2),
        (-3, 2),
        (0, -1),
        (0, -6),
        (-1, -8),
    ]:
        p.lineToPoint_((x + dx - 3, y + dy))
    p.closePath()
    if active:
        color(mint).setFill()
        p.fill()
    p.moveToPoint_((x, y + 2))
    p.lineToPoint_((x, y + 8))
    p.stroke()


def box(x, y, w, h, c, r=0):
    color(c).setFill()
    A.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
        R(x, y, w, h), r, r
    ).fill()


def txt(s, x, y, w, size=13, c=fg, bold=False, align=0, height=None):
    style = A.NSMutableParagraphStyle.new()
    style.setLineBreakMode_(A.NSLineBreakByTruncatingTail)
    style.setAlignment_(
        (A.NSTextAlignmentLeft, A.NSTextAlignmentRight, A.NSTextAlignmentCenter)[align]
    )
    A.NSString.stringWithString_(s).drawInRect_withAttributes_(
        R(x, y, w, height or size + 7),
        {
            A.NSFontAttributeName: A.NSFont.systemFontOfSize_weight_(
                size, 0.32 if bold else 0
            ),
            A.NSForegroundColorAttributeName: color(c),
            A.NSParagraphStyleAttributeName: style,
        },
    )


def age(t):
    d = max(0, time.time() - t)
    if d < 60:
        return "刚刚"
    if d < 3600:
        return f"{int(d // 60)} 分钟前"
    if d < 86400:
        return f"{int(d // 3600)} 小时前"
    return time.strftime("%m/%d", time.localtime(t))


settings = False
pref_file = base / "settings.json"
pin_file = base / "pins.json"


def load_pins():
    try:
        data = json.loads(pin_file.read_text())
    except (ValueError, OSError):
        return []
    return [i for i in data if isinstance(i, str)] if isinstance(data, list) else []


pins = load_pins()


def flip_pin(i):
    if i in pins:
        pins.remove(i)
    else:
        pins.insert(0, i)
    tmp = pin_file.with_suffix(".tmp")
    tmp.write_text(json.dumps(pins))
    tmp.replace(pin_file)
    render(True)


from settings import options, definitions, pages, PROJECT_LABEL, open_project

page = 0
feedback = ""
hotkey = None
reminders = Reminders()
message = ""
until = 0
overdue = False


def sound():
    if prefs["sound"]:
        clip = A.NSSound.soundNamed_(["", "Tink", "Pop", "Glass"][prefs["sound"]])
        if clip:
            clip.setVolume_(0.35)
            clip.play()


def load_prefs():
    try:
        data = json.loads(pref_file.read_text())
    except (ValueError, OSError):
        data = {}
    return {
        k: data[k]
        if isinstance(data, dict) and type(data.get(k)) is int and data[k] in values
        else default
        for k, default, values, *_ in options
    }


prefs = load_prefs()


def show_settings(value):
    global settings
    settings = value
    win.makeFirstResponder_(None)
    scroll.setHidden_(value)
    search.setHidden_(value)
    win.invalidateCursorRectsForView_(back)
    back.setNeedsDisplay_(True)


def settings_row(i):
    available = H - 172 - (38 if page == 3 else 0)
    step = min(103, available // len(pages[page][1]))
    return 94 + i * step, step


def draw_settings():
    box(15, 51, 304, 33, "242E35", 10)
    for j, (label, _) in enumerate(pages):
        x = 15 + j * 76
        if page == j:
            box(x + 3, 54, 70, 27, "354049", 8)
        txt(label, x, 58, 76, 13, mint if page == j else muted, page == j, 2)
    for i, key in enumerate(pages[page][1]):
        _, _, values, title, captions = definitions[key]
        y, step = settings_row(i)
        if key == "close_action":
            captions = ("收至菜单栏", "直接退出")
        txt(title, 19, y, 295, 13, fg, True)
        height = min(step - 25, 38)
        box(16, y + 20, 302, height, "242E35", 9)
        width = 302 / len(values)
        for j, value in enumerate(values):
            x = 16 + j * width
            selected = prefs[key] == value
            if selected:
                box(x + 3, y + 23, width - 6, height - 6, mint, 7)
            txt(
                captions[j],
                x,
                y + 20 + (height - 17) / 2,
                width,
                10 if key == "provider" else 12,
                bg if selected else fg,
                selected,
                2,
            )
    if page == 3:
        box(16, H - 115, 302, 30, "242E35", 9)
        txt(PROJECT_LABEL, 16, H - 109, 302, 13, mint, True, 2)
    bw = 188 if page == 3 else 302
    box(16, H - 77, bw, 34, "354049", 10)
    txt("返回对话", 16, H - 70, bw, 14, fg, True, 2)
    if page == 3:
        box(211, H - 77, 107, 34, "242E35", 10)
        txt("退出应用", 211, H - 70, 107, 13, "FF967F", True, 2)
    txt(
        feedback or "更改自动保存在本机",
        20,
        H - 32,
        220,
        12,
        "FF967F" if feedback else muted,
    )
    txt("恢复默认", 238, H - 32, 76, 12, mint, False, 1)


def settings_click(x, y):
    global page, feedback
    feedback = ""
    if 15 <= x < 319 and 51 <= y <= 84:
        page = int((x - 15) // 76)
        win.invalidateCursorRectsForView_(back)
        back.setNeedsDisplay_(True)
        return
    if page == 3 and 16 <= x <= 318 and H - 115 <= y <= H - 85:
        if not open_project():
            feedback = "无法打开浏览器，请检查默认设置"
            back.setNeedsDisplay_(True)
        return
    if page == 3 and 211 <= x <= 318 and H - 77 <= y <= H - 43:
        return app.terminate_(None)
    if 16 <= x <= 318 and H - 77 <= y <= H - 43:
        return show_settings(False)
    updated = prefs.copy()
    if 232 <= x <= 320 and H - 40 <= y < H - 7:
        updated.update({k: d for k, d, *_ in options})
    else:
        for i, key in enumerate(pages[page][1]):
            values = definitions[key][2]
            top, step = settings_row(i)
            if 16 <= x < 318 and top + 20 <= y <= top + 20 + min(step - 25, 38):
                updated[key] = values[int((x - 16) * len(values) / 302)]
                break
        else:
            return
    back.setNeedsDisplay_(True)
    if hotkey and not hotkey.set(updated["key"]):
        feedback = "快捷键被占用，请换一个"
        return
    try:
        if updated["login"] != prefs["login"]:
            login_start(updated["login"])
        tmp = pref_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(updated))
        tmp.replace(pref_file)
    except OSError:
        if hotkey:
            hotkey.set(prefs["key"])
        feedback = "保存失败，请检查本机权限"
        return
    preview = updated["sound"] != prefs["sound"]
    if updated["desktop"] and prefs["desktop"] != updated["desktop"]:
        import ApplicationServices as AX

        if not AX.AXIsProcessTrustedWithOptions({AX.kAXTrustedCheckOptionPrompt: True}):
            feedback = "请在系统设置中允许辅助功能"
    prefs.update(updated)
    if preview and not quiet(prefs["quiet"], time.localtime().tm_hour):
        sound()
    apply_theme()
    win.setAlphaValue_(prefs["opacity"] / 100)
    render(True)


def shortcut():
    dismiss_card()
    if win.isVisible() and not mini:
        win.orderOut_(None)
    else:
        if mini:
            toggle()
        if settings:
            show_settings(False)
        win.orderFrontRegardless()


class Panel(A.NSPanel):
    def canBecomeKeyWindow(self):
        return True

    def cancelOperation_(self, sender):
        show_settings(False) if settings else toggle()


reader = None
pending_tabs = {}


def routing_error():
    alert = A.NSAlert.new()
    alert.setMessageText_("未能在当前 VS Code 窗口打开对话")
    alert.setInformativeText_(
        "请确认 VS Code 已打开并启用最新版 AgentPulse 扩展，且对话有可读取的内容。Codex 对话还需启用 Codex 扩展。"
    )
    alert.runModal()


def check_tabs():
    for ticket, (row, deadline) in list(pending_tabs.items()):
        result = editor_result(ticket, time.monotonic() >= deadline)
        if result is None:
            continue
        del pending_tabs[ticket]
        if result:
            monitor.mark([row])
            cards.items[:] = [
                r
                for r in cards.items
                if (r.get("id"), r.get("ts")) != (row["id"], row["ts"])
            ]
            if popup.isVisible():
                present_card()
            refresh()
        else:
            routing_error()


def open_chat(row):
    global reader
    alternate = bool(A.NSEvent.modifierFlags() & A.NSEventModifierFlagShift)
    preference = prefs["open_preference"]
    if in_editor(row, alternate, preference):
        apps = A.NSRunningApplication.runningApplicationsWithBundleIdentifier_(
            "com.microsoft.VSCode"
        )
        if not apps:
            routing_error()
            return False
        apps[0].activateWithOptions_(A.NSApplicationActivateIgnoringOtherApps)
        try:
            ticket = request_editor(base, row)
        except (ValueError, OSError):
            routing_error()
            return False
        pending_tabs[ticket] = (row, time.monotonic() + 12)
        return None
    if "window" in row:
        from desktop import focus

        return focus(row)
    if row["source"] == "Codex":
        workspace = A.NSWorkspace.sharedWorkspace()
        for link in urls(row, alternate, preference):
            url = A.NSURL.URLWithString_(link)
            if workspace.URLForApplicationToOpenURL_(url) and workspace.openURL_(url):
                return True
        return False
    try:
        text = transcript(row)
    except OSError:
        return False
    if reader is None:
        reader = A.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            R(0, 0, 610, 560),
            A.NSWindowStyleMaskTitled
            | A.NSWindowStyleMaskClosable
            | A.NSWindowStyleMaskResizable,
            A.NSBackingStoreBuffered,
            False,
        )
        reader.setReleasedWhenClosed_(False)
        reader.center()
        pane = A.NSScrollView.alloc().initWithFrame_(reader.contentView().bounds())
        pane.setHasVerticalScroller_(True)
        view = A.NSTextView.alloc().initWithFrame_(pane.bounds())
        view.setEditable_(False)
        view.setAutoresizingMask_(A.NSViewWidthSizable)
        view.setTextContainerInset_((18, 16))
        pane.setDocumentView_(view)
        reader.setContentView_(pane)
    reader.setAppearance_(win.appearance())
    reader.setTitle_(row["source"] + " · " + row["title"])
    view = reader.contentView().documentView()
    view.setString_(text)
    view.setFont_(A.NSFont.systemFontOfSize_(prefs["font"]))
    view.scrollRangeToVisible_((view.textStorage().length(), 0))
    reader.makeKeyAndOrderFront_(None)
    app.activateIgnoringOtherApps_(True)
    return True


from todos import Todos
from todo_editor import TodoEditor
import sqlite3

tasks = Todos(base / "todos.sqlite3")
todo_rows = tasks.rows()
todo_cards = []
history_mode = False
editor = None
TODO_HEIGHT = 134


def todo_time(stamp):
    return time.strftime("%m/%d  %H:%M", time.localtime(stamp))


def edit_todo(row=None):
    global editor
    if editor and editor.panel.isVisible():
        editor.panel.makeKeyAndOrderFront_(None)
        return
    editor = TodoEditor.new()
    editor.start(row, change_todo, win.appearance())


def change_todo(row, action, *values):
    global todo_rows, history_mode, tab
    if action == "delete":
        alert = A.NSAlert.new()
        alert.setMessageText_("删除这条待办？")
        alert.setInformativeText_(row["title"])
        alert.addButtonWithTitle_("取消")
        alert.addButtonWithTitle_("删除")
        if alert.runModal() != A.NSAlertSecondButtonReturn:
            return False
    try:
        if action == "save":
            tasks.save(*values, ident=row["id"] if row else None)
            if not row:
                tab = 3
                history_mode = False
                search.setStringValue_("")
        else:
            tasks.change(row["id"], action)
        todo_rows = tasks.rows()
    except (ValueError, sqlite3.Error) as exc:
        alert = A.NSAlert.new()
        alert.setMessageText_("未能保存待办")
        alert.setInformativeText_(str(exc))
        alert.runModal()
        return False
    if action != "save" and editor and editor.row and editor.row["id"] == row["id"]:
        editor.panel.close()
    poll_todos()
    render(True)
    return True


def poll_todos():
    global todo_cards
    fresh = tasks.due(
        todo_rows, time.time(), quiet(prefs["quiet"], time.localtime().tm_hour)
    )
    if fresh == todo_cards:
        return
    old = {r["id"] for r in todo_cards}
    todo_cards = fresh
    present_card()
    if any(r["id"] not in old for r in fresh):
        sound()


def draw_todo(row, y):
    done = row["completed"] is not None
    late_now = not done and row["due"] <= time.time()
    font = prefs["font"]
    accent = "FF967F" if late_now else muted if done else mint
    if late_now:
        box(2, y + 1, W - 18, ROW - 3, "203A36", 10)
    txt("✓" if done else "○", 12, y + 6, 26, 18, accent, True, 2)
    txt(row["title"], 43, y + 7, W - 82, font, muted if done else fg, True)
    if prefs["preview"]:
        txt(
            " ".join(row["details"].split()) or "无详情",
            43,
            y + font + 15,
            W - 82,
            font - 1,
            muted,
        )
    meta = y + ROW - 25 - (font - 14)
    txt(
        ("已完成  " if done else "已到期  " if late_now else "提醒  ")
        + todo_time(row["completed"] or row["due"]),
        43,
        meta,
        W - 133,
        12,
        accent,
        True,
    )
    txt("删除" if done else "编辑", W - 88, meta, 50, 12, muted, False, 1)
    box(17, y + ROW - 1, W - 60, 1, "293239")


def draw_todo_card(row, y):
    box(1, y + 3, 350, 128, "404D55", 15)
    box(2, y + 4, 348, 126, bg, 14)
    txt("待办提醒   ·   " + todo_time(row["due"]), 17, y + 13, 278, 12, mint, True)
    txt("×", 306, y + 7, 29, 21, muted, False, 2)
    txt(row["title"], 17, y + 35, 316, prefs["font"], fg, True)
    txt(
        (" ".join(row["details"].split()) if prefs["preview"] else "")
        or "点击查看待办",
        17,
        y + 61,
        316,
        12,
        muted,
    )
    for x, w, title, fill, ink in [
        (16, 156, "延期 10 分钟", "354049", fg),
        (180, 156, "完成", mint, bg),
    ]:
        box(x, y + 86, w, 32, fill, 9)
        txt(title, x, y + 93, w, 13, ink, True, 2)


cards = ReplyCards()


def dismiss_card():
    cards.items.clear()
    present_card()


def card_height():
    return 110 if prefs["preview"] else 82


def present_card():
    if not cards.items and not todo_cards:
        return popup.orderOut_(None)
    s = visible()
    f = win.frame()
    w = 352
    total = TODO_HEIGHT * len(todo_cards) + card_height() * len(cards.items)
    h = min(total, max(card_height(), int(s.size.height) - 24))
    x = max(s.origin.x + 18, min(f.origin.x, A.NSMaxX(s) - w - 18))
    y = max(s.origin.y + 12, min(A.NSMaxY(f) - h, A.NSMaxY(s) - h - 12))
    popup.setFrame_display_(R(x, y, w, h), True)
    popup.setAppearance_(win.appearance())
    cardscroll.setFrame_(R(0, 0, w, h))
    cardscroll.tile()
    cardlist.setFrameSize_((cardscroll.contentSize().width, total))
    popup.invalidateShadow()
    cardlist.scrollPoint_((0, 0))
    cardlist.setNeedsDisplay_(True)
    popup.orderFrontRegardless()


class ReplyView(A.NSView):
    def isFlipped(self):
        return True

    def acceptsFirstMouse_(self, event):
        return True

    def drawRect_(self, rect):
        offset = len(todo_cards) * TODO_HEIGHT
        for i in range(
            max(0, int(rect.origin.y // TODO_HEIGHT)),
            min(len(todo_cards), int(A.NSMaxY(rect) // TODO_HEIGHT) + 1),
        ):
            draw_todo_card(todo_cards[i], i * TODO_HEIGHT)
        step = card_height()
        for i in range(
            max(0, int((rect.origin.y - offset) // step)),
            min(len(cards.items), int((A.NSMaxY(rect) - offset) // step) + 1),
        ):
            row = cards.items[i]
            y = offset + i * step
            box(1, y + 3, 350, step - 6, "404D55", 15)
            box(2, y + 4, 348, step - 8, bg, 14)
            box(17, y + 19, 7, 7, mint, 4)
            txt("新回复  ·  " + source_label(row), 32, y + 13, 211, 12, mint, True)
            if len(cards.items) > 1:
                txt(
                    "共 " + str(len(cards.items)) + " 条",
                    209,
                    y + 13,
                    87,
                    12,
                    muted,
                    False,
                    1,
                )
            txt("×", 306, y + 7, 29, 21, muted, False, 2)
            txt(row["title"], 16, y + 39, 314, prefs["font"], fg, True)
            if prefs["preview"]:
                txt(
                    row["preview"] or "点击查看对话",
                    16,
                    y + 69,
                    314,
                    prefs["font"] - 1,
                    muted,
                )

    def scrollWheel_(self, event):
        dy = event.scrollingDeltaY() * (1 if event.hasPreciseScrollingDeltas() else 24)
        self.scrollPoint_((0, self.visibleRect().origin.y - dy))

    def mouseDown_(self, event):
        x, y = self.convertPoint_fromView_(event.locationInWindow(), None)
        if 0 <= y < len(todo_cards) * TODO_HEIGHT:
            row = todo_cards[int(y // TODO_HEIGHT)]
            local = y % TODO_HEIGHT
            if x > 299 and local < 37:
                return change_todo(row, "dismiss")
            if 86 <= local <= 118:
                if 16 <= x <= 172:
                    return change_todo(row, "later")
                if 180 <= x <= 336:
                    return change_todo(row, "done")
                return
            return edit_todo(row)
        y -= len(todo_cards) * TODO_HEIGHT
        i = int(y // card_height())
        if not 0 <= i < len(cards.items):
            return
        row = cards.items[i]
        if not (x > 299 and y % card_height() < 37):
            if row.get("summary"):
                global tab
                dismiss_card()
                if mini:
                    toggle()
                show_settings(False)
                tab = 2
                search.setStringValue_("")
                render(True)
                win.orderFrontRegardless()
                return
            if not open_chat(row):
                return
            monitor.mark([row])
        cards.items.pop(i)
        cards.restart(prefs["notify"], time.monotonic())
        present_card()
        refresh()

    def resetCursorRects(self):
        self.addCursorRect_cursor_(self.visibleRect(), A.NSCursor.pointingHandCursor())


LIST_LEFT = 17
PIN_INSET = 50  # List coordinates start seven points inside the window.


class ListView(A.NSView):
    def isFlipped(self):
        return True

    def drawRect_(self, rect):
        if not shown and tab == 3:
            txt(
                "没有匹配的待办"
                if search.stringValue()
                else "还没有已完成的待办"
                if history_mode
                else "暂无待办，点击右下角新建",
                0,
                90,
                W - 14,
                14,
                muted,
                False,
                2,
            )
            return
        if not shown:
            txt("这里暂时没有对话", 0, 120, W, 14, muted, False, 2)
        for i in range(
            max(0, int(rect.origin.y // ROW)),
            min(len(shown), int(A.NSMaxY(rect) // ROW) + 1),
        ):
            row = shown[i]
            y = i * ROW
            if tab == 3:
                draw_todo(row, y)
                continue
            k = row["status"]
            label, c = ("已超时", "D4AC80") if late(row) else labels[k]
            if k in ("new", "run"):
                box(2, y + 1, W - 18, ROW - 3, "203A36" if k == "new" else "223241", 10)
            pin_x = W - PIN_INSET
            right = pin_x + 7
            unread = k == "new"
            compact_dot = unread and not prefs["preview"]
            font = prefs["font"]
            delta = font - 14
            title_end = pin_x - (40 if compact_dot else 21)
            txt(row["title"], LIST_LEFT, y + 8, title_end - LIST_LEFT, font, fg, True)
            msg = row["preview"] or {
                "run": "正在等待模型回复…",
                "stop": "对话已中断，暂无回复",
                "fail": "请求失败，暂无回复",
            }.get(k, "暂无可用回复")
            if prefs["preview"]:
                txt(
                    msg,
                    LIST_LEFT,
                    y + 30 + delta,
                    (pin_x - 15 if unread else right) - LIST_LEFT,
                    font - 1,
                    "C4D0D6" if row["preview"] else muted,
                    height=18 + delta,
                )
            if unread:
                dot_x = pin_x - 26 if compact_dot else pin_x
                dot_y = y + 19 if compact_dot else y + 38 + delta * 1.5
                box(dot_x - 4, dot_y - 4, 8, 8, "FA5151", 4)
            pin_icon(pin_x, y + 19, row["id"] in pins)
            meta = y + ROW - 25 - delta
            source_x = LIST_LEFT + 52 + 3 * delta
            time_x = right - (72 + 6 * delta)
            txt(label, LIST_LEFT, meta, source_x - LIST_LEFT, 11 + delta, c, True)
            txt(
                source_label(row) + " · " + row["project"],
                source_x,
                meta,
                time_x - source_x - 6,
                11 + delta,
                muted,
            )
            txt(
                age(row["ts"]),
                time_x,
                meta,
                right - time_x,
                11 + delta,
                muted,
                False,
                1,
            )
            if k not in ("new", "run"):
                box(LIST_LEFT, y + ROW - 1, right - LIST_LEFT, 1, "293239")

    def mouseDown_(self, e):
        x, y = self.convertPoint_fromView_(e.locationInWindow(), None)
        i = int(y // ROW)
        if 0 <= i < len(shown):
            row = shown[i]
            if tab == 3:
                if x <= 40:
                    return change_todo(row, "undo" if history_mode else "done")
                if history_mode:
                    if x >= W - 95:
                        return change_todo(row, "delete")
                    alert = A.NSAlert.new()
                    alert.setMessageText_(row["title"])
                    alert.setInformativeText_(row["details"] or "无详情")
                    alert.addButtonWithTitle_("关闭")
                    alert.addButtonWithTitle_("恢复待办")
                    if alert.runModal() == A.NSAlertSecondButtonReturn:
                        change_todo(row, "undo")
                    return
                return edit_todo(row)
            if abs(x - (W - PIN_INSET)) <= 17 and y % ROW < 31:
                return flip_pin(row["id"])
            opened = open_chat(row)
            if opened is None:
                return
            if opened:
                monitor.mark([row])
                refresh()
            else:
                A.NSBeep()

    def resetCursorRects(self):
        self.addCursorRect_cursor_(self.visibleRect(), A.NSCursor.pointingHandCursor())


class Back(A.NSView):
    sizing = None

    def resetCursorRects(self):
        if mini:
            return
        if settings and page == 3:
            self.addCursorRect_cursor_(
                R((W - 302) / 2, H - 115, 302, 30), A.NSCursor.pointingHandCursor()
            )
        self.addCursorRect_cursor_(R(0, 0, 7, H), A.NSCursor.resizeLeftRightCursor())
        self.addCursorRect_cursor_(
            R(W - 7, 0, 7, H - GRIP), A.NSCursor.resizeLeftRightCursor()
        )
        self.addCursorRect_cursor_(R(0, 0, W, 7), A.NSCursor.resizeUpDownCursor())
        self.addCursorRect_cursor_(
            R(0, H - 7, W - GRIP, 7), A.NSCursor.resizeUpDownCursor()
        )
        diagonal = A.NSCursor.frameResizeCursorFromPosition_inDirections_(
            A.NSCursorFrameResizePositionBottomRight, A.NSCursorFrameResizeDirectionsAll
        )
        self.addCursorRect_cursor_(R(W - GRIP, H - GRIP, GRIP, GRIP), diagonal)

    def acceptsFirstMouse_(self, event):
        return True

    def isFlipped(self):
        return True

    def drawRect_(self, rect):
        w, h = self.bounds().size
        if hidden:
            box(0, 0, w, h, bg, 5)
            box(
                3,
                3,
                w - 6,
                h - 6,
                mint if nnew else "D4AC80" if overdue else blue if nrun else muted,
                2,
            )
            if nnew:
                # Leave a gap between the badge and the status stripe on either axis.
                x, y = (5, 8) if h > w else (8, 5)
                box(x - 5, y - 5, 10, 10, bg, 5)
                box(x - 3.5, y - 3.5, 7, 7, "FA5151", 3.5)
            return
        box(0, 0, w, h, "404D55", 17)
        box(1, 1, w - 2, h - 2, bg, 16)
        logo()
        if mini:
            if message and time.monotonic() < until:
                txt(message, 46, 17, 139, 13, mint, True, 2)
            else:
                txt(f"{nnew} 新回复", 49, 17, 70, 13, mint, True)
                txt(f"{nrun} 回复中", 119, 17, 68, 13, blue, True)
            color(fg).setStroke()
            arrows = A.NSBezierPath.bezierPath()
            arrows.setLineWidth_(1.8)
            arrows.setLineCapStyle_(A.NSLineCapStyleRound)
            arrows.setLineJoinStyle_(A.NSLineJoinStyleRound)
            for d in (-1, 1):

                def pt(x, y):
                    return A.NSMakePoint(194 + d * x, 27 - d * y)

                arrows.moveToPoint_(pt(1, 7))
                arrows.lineToPoint_(pt(7, 7))
                arrows.lineToPoint_(pt(7, 1))
                arrows.moveToPoint_(pt(7, 7))
                arrows.lineToPoint_(pt(2, 2))
            arrows.stroke()
            return
        grip = stroke(muted, 1.5)
        for d in (15, 21):
            grip.moveToPoint_((W - d, H - 9))
            grip.lineToPoint_((W - 9, H - d))
        grip.stroke()
        if message and time.monotonic() < until and not settings:
            txt(message, 51, 16, W - 171, 14, mint, True)
        else:
            txt("AgentPulse", 49, 15, 104, 17, fg, True)
            txt(
                "设置" if settings else NAMES[prefs["provider"]],
                151,
                18,
                W - 269,
                12,
                muted,
            )
        dx = 0 if prefs["show_close"] else 34
        txt("⚙︎", W - 113 + dx, 13, 32, 20, mint if settings else muted, False, 2)
        txt("−", W - 77 + dx, 11, 30, 21, muted, False, 2)
        if prefs["show_close"]:
            txt("×", W - 43, 11, 30, 21, muted, False, 2)
        if settings:
            A.NSGraphicsContext.saveGraphicsState()
            transform = A.NSAffineTransform.transform()
            transform.translateXBy_yBy_((W - 334) / 2, 0)
            transform.concat()
            draw_settings()
            A.NSGraphicsContext.restoreGraphicsState()
            return
        for j, (label, count, c) in enumerate(
            [
                (("全部", "近 7 天", "置顶")[prefs["scope"]], len(filtered), fg),
                ("回复中", nrun, blue),
                ("新回复", nnew, mint),
                (
                    "待办",
                    sum(r["completed"] is None for r in todo_rows),
                    mint if todo_cards else fg,
                ),
            ]
        ):
            step = (W - 22) / 4
            x = 13 + step * j
            if tab == j:
                box(x, 54, step - 5, 31, "354049", 9)
            txt(f"{label}  {count}", x, 60, step - 5, 13, c, tab == j, 2)
        box(15, H - 39, W - 30, 1, "354049")
        if tab == 3:
            txt(
                "‹ 返回待办"
                if history_mode
                else "已完成  "
                + str(sum(r["completed"] is not None for r in todo_rows)),
                20,
                H - 29,
                137,
                13,
                muted,
                True,
            )
            box(W - 132, H - 35, 97, 28, mint, 9)
            txt("＋ 新建待办", W - 132, H - 30, 97, 13, bg, True, 2)
            return
        txt(
            (
                "免打扰中"
                if quiet(prefs["quiet"], time.localtime().tm_hour)
                else "本机同步 · 每 3 秒"
            )
            if online
            else "同步失败，正在重试",
            24,
            H - 27,
            157,
            12,
            muted if online else "FF967F",
        )
        txt("全部标为已读", W - 146, H - 27, 109, 12, mint if nnew else muted, False, 1)

    def mouseDown_(self, e):
        global tab
        x, y = self.convertPoint_fromView_(e.locationInWindow(), None)
        if mini:
            if hidden:
                reveal(prefs["hide"])
            elif x > 174:
                toggle()
            else:
                self.offset = (x, 54 - y)
        elif edges(x, y):
            self.sizing = (
                win.frame(),
                edges(x, y),
                win.convertPointToScreen_(e.locationInWindow()),
                visible(),
            )
        elif y < 50:
            dx = 0 if prefs["show_close"] else 34
            if prefs["show_close"] and x >= W - 44:
                close_panel()
            elif x >= W - 81 + dx:
                toggle()
            elif x >= W - 116 + dx:
                show_settings(not settings)
            elif e.clickCount() == 2:
                toggle()
            else:
                win.performWindowDragWithEvent_(e)
        elif settings:
            settings_click(x - (W - 334) / 2, y)
        elif 53 <= y <= 86:
            next_tab = max(0, min(3, int((x - 13) // ((W - 22) / 4))))
            if (tab == 3) != (next_tab == 3):
                search.setStringValue_("")
            tab = next_tab
            render(True)
        elif tab == 3 and H - 38 < y < H - 7:
            global history_mode
            if W - 135 <= x <= W - 31:
                edit_todo()
            elif x < 155:
                history_mode = not history_mode
                search.setStringValue_("")
                render(True)
        elif H - 37 < y < H - 7 and W - 137 < x < W - 32:
            monitor.mark(filtered)
            refresh()

    offset = None

    def mouseDragged_(self, e):
        if self.sizing:
            f, edge, start, screen = self.sizing
            x, y = win.convertPointToScreen_(e.locationInWindow())
            layout(
                resize_frame(f, edge, round(x - start.x), round(y - start.y), screen)
            )
        elif mini and self.offset:
            x, y = A.NSEvent.mouseLocation()
            win.setFrameOrigin_((x - self.offset[0], y - self.offset[1]))

    def mouseUp_(self, e):
        global restore
        if self.sizing:
            self.sizing = None
            size_file.write_text(json.dumps([W, H]))
            return
        if mini and self.offset:
            self.offset = None
            f = win.frame()
            target = dock(f, visible())
            if f.origin != docked.origin:
                restore = fit(target, visible(), W, H)
            snap(target)

    def hover_(self, timer):
        if pending_tabs:
            check_tabs()
        if hotkey and hotkey.pending:
            hotkey.pending = False
            shortcut()
        if cards.items:
            if cards.tick(
                time.monotonic(),
                A.NSPointInRect(A.NSEvent.mouseLocation(), popup.frame()),
            ):
                return
            dismiss_card()
        if win.isVisible() and mini and self.offset is None:
            check_hover(A.NSEvent.mouseLocation(), time.monotonic())

    def tick_(self, timer):
        poll_todos()
        if prefs["theme"] == 2:
            apply_theme()
        flag = base / "show"
        if flag.exists():
            flag.unlink()
            if mini:
                toggle()
            win.orderFrontRegardless()
        refresh()

    def search_(self, sender):
        render(True)


def visible():
    return (win.screen() or A.NSScreen.mainScreen()).visibleFrame()


def fit(f, s, w, h):
    x = max(s.origin.x + 18, min(f.origin.x, A.NSMaxX(s) - w - 18))
    y = max(s.origin.y, min(A.NSMaxY(f), A.NSMaxY(s)) - h)
    return R(x, y, w, h)


def dock(f, s):
    small = fit(f, s, 214, 54)
    x, y = small.origin
    l, b = s.origin
    r, t = A.NSMaxX(s), A.NSMaxY(s)
    options = [
        (f.origin.x - l, l, y),
        (r - A.NSMaxX(f), r - 214, y),
        (t - A.NSMaxY(f), x, t - 54),
        (f.origin.y - b, x, b),
    ]
    _, x, y = min(options, key=lambda a: a[0])
    return R(x, y, 214, 54)


hidden = False
deadline = 0


def handle(f, s):
    x, y = f.origin
    if x == s.origin.x:
        return R(x, y, 10, 54)
    if A.NSMaxX(f) == A.NSMaxX(s):
        return R(x + 204, y, 10, 54)
    return R(x + 80, y if y == s.origin.y else y + 44, 54, 10)


def reveal(seconds=1.3):
    global hidden, deadline
    if hidden:
        hidden = False
        win.setFrame_display_animate_(docked, True, True)
        back.setNeedsDisplay_(True)
        win.invalidateShadow()
    deadline = time.monotonic() + seconds


def check_hover(point, now):
    global hidden, deadline
    if not prefs["hide"]:
        return
    if A.NSPointInRect(point, win.frame()):
        if hidden:
            reveal(prefs["hide"])
        deadline = max(deadline, now + prefs["hide"])
    elif not hidden and now >= deadline:
        hidden = True
        win.setFrame_display_animate_(handle(docked, visible()), True, True)
        back.setNeedsDisplay_(True)
        win.invalidateShadow()


def snap(target):
    global docked
    docked = target
    reveal(prefs["hide"])
    win.setFrame_display_animate_(target, True, True)


def toggle():
    dismiss_card()
    global mini, restore, hidden
    hidden = False
    s = visible()
    if not mini:
        if settings:
            show_settings(False)
        restore = win.frame()
        mini = True
        scroll.setHidden_(True)
        search.setHidden_(True)
        win.setFrame_display_animate_(fit(restore, s, 214, 54), True, True)
        snap(dock(restore, s))
    else:
        target = fit(restore, s, W, H)
        win.setFrame_display_animate_(fit(target, s, 214, 54), True, True)
        mini = False
        win.setFrame_display_animate_(target, True, True)
        scroll.setHidden_(False)
        search.setHidden_(False)
    back.setNeedsDisplay_(True)
    win.invalidateShadow()


def late(r):
    return (
        prefs["timeout"]
        and r["status"] == "run"
        and time.time() - r["ts"] >= prefs["timeout"] * 60
    )


def render(reset=False):
    global shown, nnew, nrun, filtered, overdue
    filtered = scoped(
        [
            r
            for r in rows
            if not prefs["provider"] or r["source"] == NAMES[prefs["provider"]]
        ],
        pins,
        prefs["scope"],
        time.time(),
    )
    overdue = any(late(r) for r in filtered)
    nnew = sum(r["status"] == "new" for r in filtered)
    update_menu_badge(nnew)
    nrun = sum(r["status"] == "run" for r in filtered)
    q = search.stringValue().strip().casefold()
    if tab == 3:
        shown = [
            r
            for r in todo_rows
            if (r["completed"] is not None) == history_mode
            and q in (r["title"] + " " + r["details"]).casefold()
        ]
    else:
        shown = [
            r
            for r in filtered
            if (not tab or r["status"] == ("run" if tab == 1 else "new"))
            and q in (r["title"] + " " + r["project"] + " " + r["source"]).casefold()
        ]
        order = {i: j for j, i in enumerate(pins)}
        shown.sort(key=lambda r: order.get(r["id"], len(order)))
    search.setPlaceholderString_(
        "搜索待办标题或详情" if tab == 3 else "搜索对话、项目或智能体"
    )
    listing.setFrameSize_(A.NSMakeSize(W - 14, max(H - 172, ROW * len(shown))))
    if reset:
        listing.scrollPoint_(A.NSMakePoint(0, 0))
    listing.setNeedsDisplay_(True)
    back.setNeedsDisplay_(True)


def refresh():
    global rows, online, message, until
    try:
        rows = monitor.scan(prefs["desktop"])
        online = True
    except Exception:
        traceback.print_exc()
        online = False
    render()
    if not online:
        return
    alerts = reminders.poll(filtered, prefs, time.time())
    if alerts and (mini or not win.isVisible()):
        cards.push(alerts, prefs["notify"], time.monotonic(), prefs["cards"], nnew)
        if cards.items:
            present_card()
            sound()
            return
    if alerts and win.isVisible():
        title, r = alerts[0]
        message = (
            title
            + " · "
            + (r["title"] if len(alerts) == 1 else str(len(alerts)) + " 条对话")
        )
        until = time.monotonic() + (prefs["notify"] if prefs["notify"] > 0 else 5)
        sound()
        if mini and back.offset is None and prefs["notify"]:
            reveal(prefs["notify"] if prefs["notify"] > 0 else 5)
        if not mini and not settings and not search.stringValue() and tab == 0:
            render(True)
        win.orderFrontRegardless()
        back.setNeedsDisplay_(True)


def close_panel():
    if prefs["close_action"]:
        return app.terminate_(None)
    dismiss_card()
    if settings:
        show_settings(False)
    win.orderOut_(None)


def restore_panel():
    dismiss_card()
    if mini:
        toggle()
    if settings:
        show_settings(False)
    win.orderFrontRegardless()


class MenuActions(A.NSObject):
    def showPanel_(self, sender):
        restore_panel()

    def newTodo_(self, sender):
        edit_todo()

    def showPreferences_(self, sender):
        global page
        restore_panel()
        page = 3
        show_settings(True)

    def quitPulse_(self, sender):
        app.terminate_(None)


status_item = None
menu_unread = None


def update_menu_badge(count):
    global menu_unread
    if status_item is None or menu_unread == count:
        return
    button = status_item.button()
    symbol = "bubble.left.and.bubble.right" + (".fill" if count else "")
    tip = f"AgentPulse · {count} 条未读" if count else "AgentPulse"
    icon = A.NSImage.imageWithSystemSymbolName_accessibilityDescription_(symbol, tip)
    if icon:
        button.setImage_(icon)
        button.setImagePosition_(A.NSImageLeft)
    button.setTitle_(("" if icon else "AP") + (" •" if count else ""))
    button.setToolTip_(tip)
    menu_unread = count


def install_menu():
    item = A.NSStatusBar.systemStatusBar().statusItemWithLength_(
        A.NSVariableStatusItemLength
    )
    menu = A.NSMenu.alloc().initWithTitle_("AgentPulse")
    for label, selector in [
        ("展开 AgentPulse", "showPanel:"),
        ("新建待办…", "newTodo:"),
        ("设置…", "showPreferences:"),
        ("退出 AgentPulse", "quitPulse:"),
    ]:
        if selector == "quitPulse:":
            menu.addItem_(A.NSMenuItem.separatorItem())
        entry = menu.addItemWithTitle_action_keyEquivalent_(label, selector, "")
        entry.setTarget_(menu_actions)
    item.setMenu_(menu)
    return item


monitor = Monitor()
rows = []
shown = []
mini = False
online = True
tab = nnew = nrun = 0
screen = A.NSScreen.mainScreen().visibleFrame()
try:
    width, height = json.loads(size_file.read_text())
    W = max(334, min(int(width), int(screen.size.width) - 22))
    H = max(410, min(int(height), int(screen.size.height) - 30))
except (OSError, ValueError, TypeError):
    pass
win = Panel.alloc().initWithContentRect_styleMask_backing_defer_(
    R(A.NSMaxX(screen) - W - 22, A.NSMaxY(screen) - H - 30, W, H),
    A.NSWindowStyleMaskBorderless | A.NSWindowStyleMaskNonactivatingPanel,
    A.NSBackingStoreBuffered,
    False,
)
win.setOpaque_(False)
win.setBackgroundColor_(A.NSColor.clearColor())
win.setHasShadow_(True)
win.setLevel_(A.NSFloatingWindowLevel)
win.setHidesOnDeactivate_(False)
win.setCollectionBehavior_(
    A.NSWindowCollectionBehaviorCanJoinAllSpaces
    | A.NSWindowCollectionBehaviorFullScreenAuxiliary
)
apply_theme()
popup = Panel.alloc().initWithContentRect_styleMask_backing_defer_(
    R(0, 0, 348, 106),
    A.NSWindowStyleMaskBorderless | A.NSWindowStyleMaskNonactivatingPanel,
    A.NSBackingStoreBuffered,
    False,
)
popup.setOpaque_(False)
popup.setBackgroundColor_(A.NSColor.clearColor())
popup.setHasShadow_(True)
popup.setLevel_(A.NSFloatingWindowLevel + 1)
popup.setHidesOnDeactivate_(False)
popup.setCollectionBehavior_(win.collectionBehavior())
cardscroll = A.NSScrollView.alloc().initWithFrame_(R(0, 0, 352, 110))
cardscroll.setHasVerticalScroller_(False)
cardscroll.setHasHorizontalScroller_(False)
cardscroll.setBorderType_(A.NSNoBorder)
cardscroll.setScrollerStyle_(A.NSScrollerStyleOverlay)
cardscroll.setDrawsBackground_(False)
cardlist = ReplyView.alloc().initWithFrame_(R(0, 0, 352, 110))
cardscroll.setDocumentView_(cardlist)
popup.setContentView_(cardscroll)
back = Back.alloc().initWithFrame_(R(0, 0, W, H))
win.setContentView_(back)
search = A.NSSearchField.alloc().initWithFrame_(R(16, 96, W - 32, 26))
search.setPlaceholderString_("搜索对话、项目或智能体")
search.setTarget_(back)
search.setAction_("search:")
search.setSendsSearchStringImmediately_(True)
back.addSubview_(search)
scroll = A.NSScrollView.alloc().initWithFrame_(R(7, 130, W - 14, H - 172))
scroll.setHasVerticalScroller_(True)
scroll.setScrollerStyle_(A.NSScrollerStyleOverlay)
scroll.setDrawsBackground_(False)
listing = ListView.alloc().initWithFrame_(R(0, 0, W - 14, H - 172))
scroll.setDocumentView_(listing)
back.addSubview_(scroll)
win.setAlphaValue_(prefs["opacity"] / 100)
if not data_override:
    from features import migrate_login

    try:
        migrate_login()
    except OSError:
        traceback.print_exc()
prefs["login"] = int(agent.exists())
refresh()
timer = A.NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
    3, back, "tick:", None, True
)
hoverTimer = A.NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
    0.12, back, "hover:", None, True
)
menu_actions = MenuActions.new()
status_item = install_menu()
update_menu_badge(nnew)
win.orderFrontRegardless()
hotkey = Hotkey()
poll_todos()
if not hotkey.set(prefs["key"]):
    prefs["key"] = 0
    feedback = "快捷键被占用，请换一个"
print("AgentPulse started, shortcut:", hotkey.key)
app.run()
