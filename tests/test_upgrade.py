from pathlib import Path
import plistlib
from tempfile import TemporaryDirectory
from unittest import TestCase

from features import import_preferences, migrate_login


class Upgrade(TestCase):
    def test_copy_once(self):
        with TemporaryDirectory() as tmp:
            old, new = Path(tmp) / "AgentShelf", Path(tmp) / "AgentPulse"
            old.mkdir()
            new.mkdir()
            for name in (
                "size.json",
                "settings.json",
                "pins.json",
                "seen.json",
                "float.py",
            ):
                (old / name).write_text("original")
            (new / "settings.json").write_text("new")
            import_preferences(new)
            self.assertEqual((new / "settings.json").read_text(), "new")
            self.assertFalse((new / "float.py").exists())
            for name in ("size.json", "pins.json", "seen.json"):
                self.assertEqual((new / name).read_text(), "original")
            (new / "pins.json").unlink()
            import_preferences(new)
            self.assertFalse((new / "pins.json").exists())
            self.assertTrue((old / "pins.json").exists())

    def test_auto_start_preserved(self):
        with TemporaryDirectory() as tmp:
            new = Path(tmp) / "io.agentpulse.login.plist"
            old = Path(tmp) / "io.agentshelf.login.plist"
            migrate_login(new)
            self.assertFalse(new.exists())
            old.touch()
            migrate_login(new)
            self.assertFalse(old.exists())
            self.assertTrue(
                plistlib.loads(new.read_bytes())["ProgramArguments"][-1].endswith(
                    "AgentPulse.app"
                )
            )
