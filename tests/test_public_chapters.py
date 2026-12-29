"""The guide page shows the same chapters that each model's own files hold."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).parents[1]
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


class PublicChaptersTest(unittest.TestCase):
    def test_reader_has_the_chapters_of_every_model(self):
        read = lambda path: yaml.load(path.read_text(encoding="utf8"), Loader=LOADER)
        lessons = read(ROOT / "studio/guides/lessons/ev3lessons.yml")
        files = sorted(ROOT.glob("cad/*/geometry/models/*/public.yml"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(robot=path.parent.name):
                for key, value in read(path).items():
                    self.assertEqual(lessons[path.parent.name][key], value)


if __name__ == "__main__":
    unittest.main()
