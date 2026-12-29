"""Check the authoring sources and verification tools without a rendering environment."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
from unittest import TestCase

from cad.step_plan import assembly_lines, choose, load, part_rows, reader, resolve

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "cad/variants/simple-sugo-standard"


class StepPlan(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.rows, cls.frames = load(MODEL)

    def test_rebuild_saved_guide(self):
        saved = ROOT / "robots/simple-sugo-standard/guide/model.json"
        self.assertEqual(reader(self.plan, self.rows), json.loads(saved.read_text(encoding="utf8")))
        self.assertEqual(len(self.frames), 39)
        self.assertEqual(len(self.rows), 138)
        self.assertEqual([sum(len(f.step["refs"]) for f in self.frames if f.step.get("optional") == k)
                          for k in (None, 1, 2)], [111, 6, 21])

    def test_wheels_and_optional_boundaries(self):
        steps = self.plan["steps"]
        self.assertEqual([s["id"] for s in steps[5:8]], ["wheel-discs", "wheel-blue-pins", "mount-wheels"])
        self.assertCountEqual(steps[5]["refs"], [43, 33])
        self.assertCountEqual(steps[6]["refs"], [44, 45, 34, 35])
        self.assertEqual(steps[36]["id"], "flag-axle")
        self.assertEqual([s.get("optional") for s in steps], [None]*31 + [1]*3 + [2]*5)

    def test_stable_part_ids_and_drawing_subset(self):
        frame = next(f for f in self.frames if f.step["id"] == "flag-axle")
        self.assertEqual(len(frame.before), 111)
        self.assertCountEqual(frame.assembled, [*range(1, 112), 129, 130, 131])
        lines = list(assembly_lines(frame, self.rows, []))[1:]
        reordered = lines[-2:] + lines[:-2]
        self.assertEqual(dict(part_rows(reordered)), {i: self.rows[i] for i in frame.assembled})
        support = next(f for f in self.frames if f.step["id"] == "support-pin")
        self.assertGreater(len(support.assembled), len(support.before) + 2)
        self.assertEqual(len(support.assembled), 110)

    def test_split_and_rejoin_preserve_ids_after_the_edit(self):
        split = deepcopy(self.plan)
        at = next(i for i, s in enumerate(split["steps"]) if s["id"] == "flag-axle")
        original = split["steps"][at]
        first = {**original, "refs": [129], "pull": original["pull"][:1]}
        second = {**original, "id": "flag-arm", "refs": [130, 131], "pull": original["pull"][1:]}
        del second["detail"]
        split["steps"][at:at+1] = [first, second]
        frames = resolve(split, set(self.rows))
        self.assertEqual(frames[at+1].assembled, self.frames[at].assembled)
        self.assertEqual(frames[at+2], self.frames[at+1])
        split["steps"][at:at+2] = [original]
        self.assertEqual(resolve(split, set(self.rows)), self.frames)

    def test_partial_axle(self):
        common = {"eye": [1, -1, 1], "text": [["Fit the axle."]] * 4}
        start = dict(common, id="start", refs=[1], chapter=["Axle"] * 4, stay=[[[1], [0, 0, 50]]])
        finish = dict(common, id="finish", refs=[], back=[[[1], [0, 0, 50]]])
        plan = {"format": "lessons", "steps": [start, finish]}
        self.assertEqual(resolve(plan, {1})[-1].assembled, [1])
        for steps in ([start], [dict(start, stay=[]), finish],
                      [start, dict(finish, back=[[[1], [0, 0]]])]):
            with self.assertRaises(ValueError):
                resolve(dict(plan, steps=steps), {1})

    def test_invalid_references(self):
        for key, value in (("id", "drive-motors"), ("join", [111]), ("refs", [129, 129, 131]),
                           ("refs", [129, 130, 300]), ("pull", []), ("text", [[], [], [], []])):
            plan = deepcopy(self.plan)
            next(s for s in plan["steps"] if s["id"] == "flag-axle")[key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Step "):
                resolve(plan, set(self.rows))
        with self.assertRaisesRegex(ValueError, "unused parts"):
            resolve(self.plan, set(self.rows) | {999})

    def test_duplicate_or_missing_part_ids(self):
        with self.assertRaises(ValueError):
            list(part_rows([self.rows[1]]))
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "plan.json").write_text('{"source":"model.ldr","steps":[]}', encoding="utf8")
            (folder / "model.ldr").write_text(("0 !BRICKSTUDIO ID 1\n" + self.rows[1] + "\n") * 2, encoding="utf8")
            with self.assertRaisesRegex(ValueError, "Duplicate part ID"):
                load(folder)

    def test_exclude_shared_module_on_one_variant(self):
        plan = {"steps": [{"id": name, "refs": [i]} for i, name in
                          enumerate(["frame", "motor", "fork", "claw"], 1)],
                "choices": {"base": [], "lift": ["fork"], "grab": ["claw"]},
                "exclude": {"base": ["motor"]}}
        parts = dict.fromkeys(range(1, 5))
        for name, ids in (("base", {1}), ("lift", {1, 2, 3}), ("grab", {1, 2, 4})):
            projected, rows = choose(plan, parts, name)
            self.assertEqual(rows.keys(), ids)
            self.assertEqual(len(projected["steps"]), len(ids))
        for invalid in ({"base": ["fork"]}, {"unknown": []}, {"base": ["motor", "motor"]}):
            with self.assertRaisesRegex(ValueError, "shared step"):
                choose(dict(plan, exclude=invalid), parts, "base")

    def test_omitted_tool_hides_every_cable_pose(self):
        plan = {
            "steps": [{"id": "chassis", "refs": [1]}, {"id": "tool", "refs": [2, 3]}],
            "choices": {"base": [], "full": ["tool"]},
            "cover": {"refs": [1, 2, 3], "routes": ["drive", "A"], "fixedRoutes": ["A"]},
            "routeParts": {"drive": [1], "A": [2, 3], "A-fit": [2, 3]},
        }
        for field in ("routes", "flat", "routeEnds"):
            plan[field] = dict.fromkeys(plan["routeParts"], {})
        parts = dict.fromkeys([1, 2, 3])
        base, _ = choose(plan, parts, "base")
        full, _ = choose(plan, parts, "full")
        for field in ("routes", "flat", "routeEnds", "routeParts"):
            self.assertEqual(set(base[field]), {"drive"})
            self.assertEqual(set(full[field]), {"drive", "A", "A-fit"})
        self.assertEqual(base["cover"], {"refs": [1], "routes": ["drive"], "fixedRoutes": []})
