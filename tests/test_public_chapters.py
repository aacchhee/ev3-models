"""The guide page shows the same chapters that each model's own files hold."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


def entries(text, indent):
    """Cut a YAML text at the keys with this indent. The public test run has no YAML reader."""
    text = re.sub(r"(?m)^ *#.*\n", "", text)
    keys = [*re.finditer(rf"(?m)^ {{{indent}}}([\w/-]+):", text)]
    names = [key[1] for key in keys]
    if len(set(names)) < len(names):
        raise ValueError(f"A key stands twice: {sorted(names)}")
    ends = [key.start() for key in keys[1:]] + [len(text)]
    return {key[1]: text[key.end():end].rstrip() for key, end in zip(keys, ends)}


class PublicChaptersTest(unittest.TestCase):
    def test_reader_has_the_chapters_of_every_model(self):
        lessons = entries((ROOT / "studio/guides/lessons/ev3lessons.yml").read_text(encoding="utf8"), 0)
        files = sorted(ROOT.glob("cad/*/geometry/models/*/public.yml"))
        self.assertTrue(files)
        for path in files:
            robot = path.parent.name
            with self.subTest(robot=robot):
                own = entries(path.read_text(encoding="utf8"), 2)
                self.assertIn("chapters", own)
                shown = entries(lessons[robot], 2)
                for key, value in own.items():
                    self.assertTrue(value and shown.get(key) == value, f"Copy {key} of {path.relative_to(ROOT)} into {robot} in ev3lessons.yml")


if __name__ == "__main__":
    unittest.main()
