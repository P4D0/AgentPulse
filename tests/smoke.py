import os, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
tmp = tempfile.TemporaryDirectory()
os.environ["AGENTSHELF_DATA"] = tmp.name
import monitor

monitor.home = Path(tmp.name)
monitor.db = monitor.home / "empty.sqlite"
import windows

root = windows.tk.Tk()
windows.Shelf.shortcut = lambda *_: None
app = windows.Shelf(root)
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
root.destroy()
tmp.cleanup()
print("Windows UI smoke passed")
