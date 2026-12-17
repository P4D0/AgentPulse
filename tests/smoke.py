import os, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
tmp = tempfile.TemporaryDirectory()
os.environ["AGENTPULSE_DATA"] = tmp.name
import monitor

monitor.home = Path(tmp.name)
monitor.db = monitor.home / "empty.sqlite"
import windows

root = windows.tk.Tk()
windows.Pulse.shortcut = lambda *_: None
app = windows.Pulse(root)
root.update()
row = dict(
    id="example",
    source="Codex",
    title="Example",
    project="Sample",
    ts=time.time(),
    status="new",
    preview="Complete",
)
app.rows = [row, dict(row, id="read", status="done"), dict(row, id="run", status="run")]
for f in (12, 14, 16, 18):
    app.setopt("font", f)
    for preview in (0, 1):
        app.setopt("preview", preview)
        root.update()
        dots = [i for i in app.canvas.find_all() if app.canvas.type(i) == "oval"]
        assert len(dots) == 1
        x, y, right, bottom = app.canvas.coords(dots[0])
        assert x > app.w - 80 and right < app.w - 30
        if preview:
            assert y > 159
app.mark([row])
assert not any(app.canvas.type(i) == "oval" for i in app.canvas.find_all())
row["status"] = "new"
for i in range(4):
    app.settings(i)
    root.update()
app.settings(None)
app.minimize()
root.update()
for side in "lrtb":
    app.side, app.tucked = side, True
    app.position()
    app.draw()
    assert len(app.canvas.find_withtag("unread")) == 1
    if app.tray:
        assert app.tray.unread_icon and app.tray.unread == 1
    app.mark([row])
    assert not app.canvas.find_withtag("unread")
    if app.tray:
        assert app.tray.unread == 0
    row["status"] = "new"
app.tucked = False
app.position()
app.draw()
app.cards.push([("new", dict(row, id=str(i))) for i in range(3)], 5, time.time())
app.show_card()
root.update()
assert app.popup.winfo_viewable() and len(app.cards.items) == 3
app.cards.items.clear()
app.show_card()
app.minimize()
root.update()
assert not app.mini
from types import SimpleNamespace

app.tab = 3
app.reset()
app.edit_task()
root.update()
assert app.editor.winfo_exists()
app.change_task(None, "save", "First", "Details", time.time() - 2)
assert len(app.visible) == 1 and len(app.todo_cards) == 1
app.minimize()
app.change_task(None, "save", "Second", "", time.time() - 1)
app.cards.push([("new", row)], 5, time.time())
app.show_card()
root.update()
assert len(app.todo_cards) == 2 and app.popup.winfo_viewable()
app.card_click(SimpleNamespace(x=68, y=106))
assert len(app.todo_cards) == 1 and abs(app.todo_rows[1]["due"] - time.time() - 600) < 3
app.card_click(SimpleNamespace(x=250, y=106))
assert not app.todo_cards and app.cards.items and app.mini
app.minimize()
app.history_toggle()
assert app.visible[0]["title"] == "Second"
app.change_task(app.visible[0], "undo")
assert len(app.todo_cards) == 1
app.change_task(app.todo_cards[0], "dismiss")
assert not app.todo_cards
app.tab = 0
app.setopt("notify", -1)
app.setopt("show_close", 0)
app.settings(3)
root.update()
assert all(
    root.tk.call(app.canvas._w, "itemcget", i, "-text") != "×"
    for i in app.canvas.find_all()
    if app.canvas.type(i) == "text"
)
app.settings(None)
if sys.platform == "win32":
    assert app.tray.bound
    if app.tray.active:
        app.close_panel()
        root.update()
        assert app.hidden
        app.tray.restore = True
        root.after(350, root.quit)
        root.mainloop()
        assert not app.hidden
app.setopt("show_close", 1)
app.setopt("close_action", 1)
app.close_panel()
try:
    app.tasks.rows()
except windows.sqlite3.ProgrammingError:
    pass
else:
    raise AssertionError("Task database remained open after closing the window")
tmp.cleanup()
print("Windows UI smoke passed")
