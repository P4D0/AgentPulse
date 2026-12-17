"""Local reminders. A dismissed occurrence stays silent until rescheduled."""

import sqlite3
import time
import uuid


class Todos:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=1)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS todos (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, details TEXT NOT NULL,
            due INTEGER NOT NULL, completed INTEGER, dismissed INTEGER DEFAULT 0
        )""")

    def save(self, title, details, due, ident=None):
        title = title.strip()
        if not title:
            raise ValueError("请填写待办标题")
        with self.db:
            if ident is None:
                ident = uuid.uuid4().hex
                self.db.execute(
                    "INSERT INTO todos(id,title,details,due) VALUES(?,?,?,?)",
                    (ident, title, details.strip(), int(due)),
                )
            else:
                self.db.execute(
                    """UPDATE todos SET title=?,details=?,due=?,dismissed=0
                                  WHERE id=? AND completed IS NULL""",
                    (title, details.strip(), int(due), ident),
                )
        return ident

    def change(self, ident, action, now=None):
        now = int(time.time() if now is None else now)
        query = {
            "later": (
                "UPDATE todos SET due=?,dismissed=0 WHERE id=? AND completed IS NULL",
                (now + 600, ident),
            ),
            "done": ("UPDATE todos SET completed=? WHERE id=?", (now, ident)),
            "undo": (
                "UPDATE todos SET completed=NULL,dismissed=0 WHERE id=?",
                (ident,),
            ),
            "dismiss": ("UPDATE todos SET dismissed=1 WHERE id=?", (ident,)),
            "delete": ("DELETE FROM todos WHERE id=?", (ident,)),
        }[action]
        with self.db:
            self.db.execute(*query)

    def rows(self):
        return [
            dict(r)
            for r in self.db.execute(
                "SELECT * FROM todos ORDER BY completed IS NOT NULL, completed DESC, due, rowid"
            )
        ]

    @staticmethod
    def due(rows, now, muted=False):
        return [
            r
            for r in rows
            if not muted
            and r["completed"] is None
            and not r["dismissed"]
            and r["due"] <= now
        ]
