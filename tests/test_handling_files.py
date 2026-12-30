"""Brick Studio opens a whole file. Its Python decorator reads just the function."""

import ast
from pathlib import Path
from unittest import TestCase

from ev3libs.compiler import build
from ev3libs.language import from_python


class HandlingFiles(TestCase):
    def test_decorated_function_has_the_complete_port_map(self):
        root = Path(__file__).resolve().parents[1] / "robots"
        for filename in ("color-sorter/batch.py", "sh3ll-game/shuffle.py",
                         "ev3ram-candy-machine/dispense.py", "track3r/carry.py"):
            with self.subTest(filename=filename):
                source = (root / filename).read_text(encoding="utf-8")
                lesson, = (item for item in ast.parse(source).body
                           if isinstance(item, ast.FunctionDef) and item.name == "lesson")
                first = lesson.decorator_list[0].lineno - 1
                function = "".join(source.splitlines(keepends=True)[first:lesson.end_lineno])
                full = from_python(source, wrapper_module="studio")
                local = from_python(function, wrapper_module="studio")
                self.assertEqual(local, full)
                self.assertEqual(build(local).compile(), build(full).compile())
