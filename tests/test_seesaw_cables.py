"""Seesaw's cables pass through the shared drawing code. Stand-ins replace the geometry and the renderer."""
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

MODEL = Path(__file__).resolve().parents[1] / "cad/lessons/geometry/models/seesaw"
ORANGE, BLUE, BLACK = 25, 1, 0


class Drawn(Exception):
    """The drawings have reached the renderer."""


class SeesawCables(TestCase):
    def drawings(self, steps):
        """The rows that reach the renderer, by step."""
        found = {}

        def render(tasks, _source):
            found.update({int(Path(task[0]).stem[-2:]): task[2] for task in tasks})
            raise Drawn

        def pulled(_library, job, step):
            return *job, [], [job[3]] if step.get("seated") else None

        names = "numpy", "PIL", "yaml", "ribbon", "flat_cable", "prepare", "guides", "sight", "views"
        stubs = {name: MagicMock() for name in names}
        stubs["connections"] = SimpleNamespace(Library=object, placed=None, unit=None)
        with patch.dict(sys.modules, stubs), patch.object(sys, "path", list(sys.path)), TemporaryDirectory() as folder:
            for name in ("buildsteps", "lesson"):
                sys.modules.pop(name, None)
            spec = importlib.util.spec_from_file_location("seesaw_generate", MODEL / "generate.py")
            seesaw = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(seesaw)
            seesaw.Library, seesaw.cords = MagicMock(), MagicMock()
            seesaw.sheets.render, seesaw.sheets.pulled = render, pulled
            seesaw.sheets.seen = lambda *_: ([1, 0, 0], None)
            with self.assertRaises(Drawn):
                seesaw.draw(Path(folder), Path(folder), ",".join(map(str, steps)))
            # Another robot without colours in its plan keeps black cables.
            self.assertEqual(sys.modules["lesson"].routed([], ["B"]), [["cord-B", BLACK]])
        return found

    def test_cable_steps_reach_the_renderer_in_their_colours(self):
        found = self.drawings([41, 42, 44, 46])
        for step, state in ((41, ""), (42, ""), (44, "-lifted"), (46, "-lifted")):
            with self.subTest(step=step):
                self.assertEqual([row for row in found[step] if row[0].startswith("cord-")],
                                 [[f"cord-B{state}", ORANGE], [f"cord-C{state}", BLUE]])
