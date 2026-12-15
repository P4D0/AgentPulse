from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from routing import recent_origin, client, urls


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
        with patch.object(Path, "glob", return_value=[Path("package.json")]):
            self.assertEqual(urls(row)[0], "vscode://openai.chatgpt/local/" + row["id"])
            self.assertEqual(urls(row, True)[0], "codex://threads/" + row["id"])
        row["client"] = "Desktop"
        self.assertTrue(urls(row)[0].startswith("codex:"))
        self.assertTrue(urls(row, True)[0].startswith("vscode:"))
        self.assertFalse(urls(dict(id="/?query")))
