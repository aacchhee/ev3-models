"""The guide page shows the same chapters that each model's own files hold."""
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class PublicChaptersTest(unittest.TestCase):
    def test_reader_has_the_chapters_of_every_model(self):
        lessons = (ROOT / "studio/guides/lessons/ev3lessons.yml").read_text(encoding="utf8")
        files = sorted(ROOT.glob("cad/*/geometry/models/*/public.yml"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(robot=path.parent.name):
                self.assertTrue(path.read_text(encoding="utf8").strip() in lessons, f"Copy {path.relative_to(ROOT)} into ev3lessons.yml")


if __name__ == "__main__":
    unittest.main()
