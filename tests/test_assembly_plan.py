"""Exercise the common LDraw and plan reader without rendering dependencies."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import json

from cad.step_plan import assembly_lines, load, part_rows, reader, resolve


def frame(name, key, **extra):
    return dict(id=name, refs=[key], text=[[name]] * 4, eye=[1, -1, 1],
                pull=[[[key], [0, 20, 0]]], **extra)


class AssemblyPlan(TestCase):
    def setUp(self):
        self.plan = {"source": "model.ldr", "reader": {"name": "Pins"}, "steps": [
            frame("base", 17), frame("loose", 42, only=[]),
            dict(id="attach", refs=[], join=[42], text=[["Attach"]] * 4,
                 eye=[1, -1, 1], pull=[[[42], [50, 0, 0]]]),
        ]}
        self.parts = {k: f"1 0 {x} 0 0 1 0 0 0 1 0 0 0 1 2780.dat" for k, x in [(42, 20), (17, 0)]}

    def test_refs_identify_specific_parts(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / "plan.json").write_text(json.dumps(self.plan))
            (home / "model.ldr").write_text("".join(
                f"0 !BRICKSTUDIO ID {k}\n{v}\n" for k, v in self.parts.items()))
            plan, rows, frames = load(home)
            self.assertEqual(frames[0].assembled, [17])
            self.assertEqual(frames[1].assembled, [42])
            self.assertEqual(frames[2].before, [17])
            self.assertEqual(dict(part_rows(assembly_lines(frames[-1], rows, []))), self.parts)
            self.assertEqual([s["parts"] for s in reader(plan, rows)["steps"]], ["2780-0:1", "2780-0:1", ""])

    def test_early_join_rejected(self):
        self.plan["steps"].reverse()
        with self.assertRaisesRegex(ValueError, "attach.*loose assembly"):
            resolve(self.plan, set(self.parts))

    def test_missing_join_rejected(self):
        self.plan["steps"].pop()
        with self.assertRaisesRegex(ValueError, "Unjoined parts.*42"):
            resolve(self.plan, set(self.parts))

    def test_unidentified_placement_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing placement"):
            list(part_rows(["0 !BRICKSTUDIO ID 7", "0 STEP", self.parts[17]]))
