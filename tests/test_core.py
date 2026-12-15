import tempfile, unittest, json, time
from pathlib import Path
from datetime import datetime, timezone
from sources import LocalChats, transcript
from features import Reminders, quiet, scoped


class Tests(unittest.TestCase):
    def test_adapters(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = LocalChats(root)
            for name, events in [
                (
                    ".copilot/session-state/1/events.jsonl",
                    [
                        ("user.message", {"content": "request"}),
                        ("assistant.message", {"content": "reply"}),
                        ("tool.execution_complete", {"content": "private"}),
                    ],
                ),
                (
                    ".claude/projects/proj/session.jsonl",
                    [
                        ("user", {"content": "request"}),
                        (
                            "assistant",
                            {
                                "content": [
                                    {"type": "thinking", "thinking": "private"},
                                    {"type": "text", "text": "reply"},
                                ]
                            },
                        ),
                    ],
                ),
            ]:
                f = root / name
                f.parent.mkdir(parents=True)
                with f.open("w") as out:
                    for t, data in events:
                        print(
                            json.dumps(
                                dict(
                                    timestamp=datetime.now(timezone.utc).isoformat(),
                                    type=t,
                                    data=data,
                                    message=data,
                                )
                            ),
                            file=out,
                        )
            rows = list(src.scan())
            self.assertEqual(len(rows), 2)
            for r in rows:
                self.assertEqual(r["status"], "done")
                self.assertEqual(r["preview"], "reply")
                self.assertNotIn("private", transcript(r))

    def test_reminders(self):
        p = dict(repeat=5, timeout=5, quiet=0)
        r = Reminders()
        now = time.time()
        item = dict(id="a", ts=now, status="run")
        self.assertFalse(r.poll([item], p, now))
        self.assertTrue(r.poll([item], p, now + 300))
        self.assertFalse(r.poll([item], p, now + 400))
        item.update(status="new", ts=now + 420)
        self.assertTrue(r.poll([item], p, now + 420))
        self.assertTrue(r.poll([item], p, now + 720))
        p["quiet"] = 1
        self.assertFalse(r.poll([item], p, now + 1020))
        self.assertTrue(quiet(2, 23))
        self.assertFalse(scoped([item], [], 2, now))

    def test_card_stack(self):
        from features import ReplyCards

        cards = ReplyCards()
        for i in range(12):
            cards.push([("new", dict(id=str(i), status="new"))], 5, i)
        self.assertEqual(len(cards.items), 12)
        self.assertTrue(cards.tick(15, True))
        self.assertFalse(cards.tick(17))

    def test_card_prefs(self):
        from features import ReplyCards

        cards = ReplyCards()
        alerts = [("new", dict(id=str(i), ts=i, status="new")) for i in range(4)]
        cards.push(alerts, 5, 1, 1)
        self.assertEqual([r["id"] for r in cards.items], ["3"])
        cards.push(alerts, 5, 2, 2, 4)
        self.assertEqual(cards.items[0]["title"], "4 条新回复")
        self.assertTrue(cards.items[0]["summary"])

    def test_permanent_cards(self):
        from features import ReplyCards
        from settings import definitions

        self.assertEqual(definitions["notify"][2][-1], -1)
        cards = ReplyCards()
        alerts = [("new", dict(id=str(i), ts=i, status="new")) for i in range(2)]
        cards.push(alerts, -1, 0)
        self.assertTrue(cards.tick(86400))
        cards.push(alerts, -1, 86400)
        self.assertEqual(len(cards.items), 2)
        cards.items.pop()
        cards.restart(-1, 86401)
        self.assertTrue(cards.tick(8640000))
        cards.restart(5, 8640000)
        self.assertFalse(cards.tick(8640005))
        cards.push(alerts, 0, 8640006)
        self.assertFalse(cards.items)
