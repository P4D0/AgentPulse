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
app.rows = [row]
for f in (12, 14, 16, 18):
    app.setopt("font", f)
    root.update()
for i in range(4):
    app.settings(i)
    root.update()
app.settings(None)
app.minimize()
root.update()
app.cards.push([("new", dict(row, id=str(i))) for i in range(3)], 5, time.time())
app.show_card()
root.update()
assert app.popup.winfo_viewable() and len(app.cards.items) == 3
app.cards.items.clear()
app.show_card()
app.minimize()
root.update()
assert not app.mini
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
tmp.cleanup()
print("Windows UI smoke passed")
