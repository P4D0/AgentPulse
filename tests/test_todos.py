from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from todos import Todos


class TodoTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "todos.sqlite3"
        self.tasks = Todos(self.path)
        self.addCleanup(self.tasks.db.close)

    def due(self, now, muted=False):
        return [r["id"] for r in Todos.due(self.tasks.rows(), now, muted)]

    def test_schedule(self):
        with self.assertRaises(ValueError):
            self.tasks.save("  ", "details", 99)
        second = self.tasks.save("b", "", 200)
        first = self.tasks.save("a", "notes", 100)
        self.assertEqual(self.due(99), [])
        self.assertEqual(self.due(100), [first])
        self.assertEqual(self.due(200, True), [])
        self.assertEqual(self.due(201), [first, second])
        self.tasks.change(first, "later", 201)
        self.assertEqual(self.due(800), [second])
        self.assertEqual(self.due(801), [second, first])

    def test_restart_and_dismiss(self):
        a = self.tasks.save("a", "", 100)
        b = self.tasks.save("b", "", 110)
        self.tasks.change(a, "dismiss")
        again = Todos(self.path)
        self.addCleanup(again.db.close)
        self.assertEqual([r["id"] for r in again.due(again.rows(), 200)], [b])
        self.tasks.save("new", "notes", 250, a)
        self.assertEqual(self.due(250), [b, a])
        self.tasks.change(b, "done", 255)
        self.assertEqual(self.due(300), [a])
        self.tasks.change(b, "undo")
        self.tasks.change(a, "delete")
        self.assertEqual(self.due(300), [b])
