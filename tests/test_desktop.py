from unittest import TestCase
from desktop import DesktopChats, parse_controls
from settings import definitions
from sources import NAMES


class DesktopTests(TestCase):
    def test_options(self):
        self.assertEqual(definitions["provider"][-1], NAMES)
        self.assertEqual(definitions["desktop"][1], 0)
        self.assertFalse(list(DesktopChats().poll(0)))

    def test_read(self):
        self.assertEqual(
            parse_controls([("text", "sidebar"), ("button", "Stop generating")]),
            (True, ""),
        )
        self.assertEqual(
            parse_controls(
                [
                    ("text", "Gemini said"),
                    ("text", "hello"),
                    ("text", "there"),
                    ("button", "Copy response"),
                ]
            ),
            (False, "hello there"),
        )
        self.assertEqual(
            parse_controls(
                [("text", "你好"), ("button", "复制"), ("button", "停止生成")]
            ),
            (True, "你好"),
        )

    def test_lifecycle(self):
        chats = DesktopChats()

        def scan(now, busy=False, text="old", title="Thread"):
            chats.update(
                [(name, title, (1, 2), busy, text) for name in ("Gemini", "DeepSeek")],
                now,
            )
            self.assertEqual(len(chats.rows), 2)
            return next(iter(chats.rows.values()))

        self.assertEqual(scan(1)["status"], "idle")
        self.assertEqual(scan(2, True)["status"], "run")
        self.assertEqual(scan(3, False, "reply")["status"], "done")
        self.assertEqual(scan(4, False, "reply")["ts"], 3)
        self.assertEqual(scan(5, False, "history", "Other")["status"], "idle")
        chats.update([], 6)
        self.assertFalse(chats.rows)
