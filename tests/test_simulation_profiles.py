"""Every checked-in virtual build follows its physical model and port records."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import simulation


class ProfileReview(unittest.TestCase):
    def test_all_reviewed(self):
        root = simulation.ROOT / "robots"
        for path in root.glob("*/simulation.yml"):
            with self.subTest(path=path):
                self.assertTrue(simulation.check(path.parent))

    def test_drift_requires_new_review(self):
        with TemporaryDirectory() as temp, patch.object(simulation, "ROOT", Path(temp)):
            root = Path(temp)
            folder = root / "robots" / "sample"
            folder.mkdir(parents=True)
            (folder / "robot.json").write_text('{"model":"cad/main.ldr","plan":"cad/plan.json"}')
            (folder / "profile.json").write_text("{}")
            (root / "cad").mkdir()
            (folder / "simulation.yml").write_text("sample:\n  ports: BC\n")
            for name in ("main.ldr", "sub.ldr", "plan.json"):
                (root / "cad" / name).write_text("test")
            self.assertTrue(simulation.check(folder, update=True))
            for path in [*folder.glob("*"), *(root / "cad").glob("*")]:
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.subTest(path=path), patch("builtins.print"):
                    self.assertFalse(simulation.check(folder))
                path.write_bytes(original)
                self.assertTrue(simulation.check(folder))
