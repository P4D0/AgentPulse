from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from routing import recent_origin, client, urls, request_editor, editor_result


class Routing(TestCase):
    def test_resume_changes_endpoint(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "thread"
            path.write_text(
                '{"type":"session_meta","payload":{"originator":"Codex Desktop"}}\n'
            )
            self.assertEqual(client(recent_origin(path)), "Desktop")
            with path.open("a") as f:
                f.write(
                    '{"type":"session_meta","payload":{"originator":"codex_vscode"}}\n'
                )
            self.assertEqual(client(recent_origin(path)), "VS Code")
            with path.open("a") as f:
                f.write(
                    '{"type":"user_message","payload":{"originator":"Codex Desktop"}}\n'
                )
            self.assertEqual(client(recent_origin(path)), "VS Code")

    def test_links(self):
        row = dict(id="12345678-1234-4123-8123-123456789abc", client="VS Code")
        self.assertEqual(urls(row), ("openai-codex://route/local/" + row["id"],))
        self.assertEqual(urls(row, True), ("codex://threads/" + row["id"],))
        row["client"] = "Desktop"
        self.assertTrue(urls(row)[0].startswith("codex:"))
        self.assertTrue(urls(row, True)[0].startswith("openai-codex:"))
        self.assertFalse(urls(dict(id="/?query")))

    def test_editor_confirmation(self):
        row = dict(id="12345678-1234-4123-8123-123456789abc")
        with TemporaryDirectory() as folder:
            ticket = request_editor(Path(folder), row)
            self.assertIsNone(editor_result(ticket, False))
            self.assertEqual(ticket.with_suffix(".request").read_text(), row["id"])
            ticket.with_suffix(".result").write_text("opened")
            self.assertTrue(editor_result(ticket, False))
            self.assertFalse(editor_result(ticket, True))
            self.assertFalse(ticket.with_suffix(".request").exists())

    def test_preferences(self):
        from settings import definitions, pages
        from routing import in_editor

        self.assertIn("open_preference", pages[1][1])
        self.assertEqual(definitions["open_preference"][1], 0)
        for client in ("Desktop", "VS Code", "Codex"):
            row = dict(id="12345678-1234-4123-8123-123456789abc", client=client)
            for mode, expected in [(0, client == "VS Code"), (1, True), (2, False)]:
                for shift in (False, True):
                    self.assertEqual(in_editor(row, shift, mode), expected != shift)
                    self.assertEqual(
                        urls(row, shift, mode)[0].startswith("openai-codex:"),
                        expected != shift,
                    )

    def test_local_editor_preview(self):
        import json
        from routing import in_editor

        with TemporaryDirectory() as folder:
            row = dict(id="Gemini:1", source="Gemini", title="标题", preview="回复")
            self.assertTrue(in_editor(row, preference=1))
            self.assertFalse(in_editor(row, preference=2))
            ticket = request_editor(Path(folder), row)
            file = ticket.with_suffix(".request")
            content = json.loads(file.read_text(encoding="utf-8"))
            self.assertIn("回复", content["text"])
            self.assertRegex(content["id"], r"^[a-f0-9]{64}$")
            self.assertFalse(editor_result(ticket, True))
            self.assertFalse(file.exists())
