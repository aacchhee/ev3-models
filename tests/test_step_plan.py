"""Check the authoring sources and verification tools without a rendering environment."""
from copy import deepcopy
import json
import re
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
        self.assertEqual(len(self.frames), 45)
        self.assertEqual(len(self.rows), 148)
        self.assertEqual([sum(len(f.step["refs"]) for f in self.frames if f.step.get("optional") == k)
                          for k in (None, 1, 2)], [114, 6, 28])

    def test_overview_skips_only_the_second_sensor(self):
        numbers = {step["id"]: n for n, step in enumerate(self.plan["steps"], 1)}
        notes = (ROOT / "studio/guides/lessons/needs.yml").read_text(encoding="utf8")
        section = notes.split("\nsimple-sugo-standard:\n", 1)[1].split("\n  options:\n", 1)[1]
        sensor, flag = section.splitlines()[:2]
        first, last = numbers["second-bracket"], numbers["second-cable"]
        self.assertEqual(re.findall(r"\d+–\d+", sensor), [f"{first}–{last}"] * 4)
        self.assertEqual(re.findall(r"\d+", flag),
                         [str(numbers["sensor-cables"]), str(numbers["flag-pole"])] * 4)

    def test_standard_cable_lengths_and_drive_path(self):
        cables = self.plan["routes"]
        self.assertEqual({c["to"][1]: c["cm"] for c in cables.values()},
                         {"B": 25, "C": 25, "D": 25, "4": 25, "3": 35, "1": 35})
        for name in ("left", "right"):
            points = cables[name]["points"]
            # Enter the space between the two white beams, then pass over the EV3.
            self.assertTrue(any(abs(x) < 60 and y <= -130 and 50 < z < 110 for x, y, z in points))
            self.assertTrue(any(abs(x) < 75 and y < -20 and -100 < z < 0 for x, y, z in points))

    def test_wheels_and_optional_boundaries(self):
        steps = self.plan["steps"]
        self.assertEqual([s["id"] for s in steps[5:8]], ["wheel-discs", "wheel-blue-pins", "mount-wheels"])
        self.assertCountEqual(steps[5]["refs"], [43, 33])
        self.assertCountEqual(steps[6]["refs"], [44, 45, 34, 35])
        self.assertEqual(steps[41]["id"], "flag-axle")
        self.assertEqual([s.get("optional") for s in steps], [None]*33 + [1]*3 + [2]*9)

    def test_stable_part_ids_and_drawing_subset(self):
        frame = next(f for f in self.frames if f.step["id"] == "flag-axle")
        self.assertEqual(len(frame.before), 119)
        base = [*range(1, 46), *range(66, 101), 106, *range(155, 174),
                *range(177, 181), 183, 184, *range(186, 194)]
        self.assertCountEqual(frame.assembled, [*base, 200, 196, 198, 201, 202, 194])
        self.assertCountEqual(self.plan["cover"]["refs"], base)
        lines = list(assembly_lines(frame, self.rows, []))[1:]
        reordered = lines[-2:] + lines[:-2]
        self.assertEqual(dict(part_rows(reordered)), {i: self.rows[i] for i in frame.assembled})

        # A single wheel is drawn, but both wheels belong in the export.
        wheels = next(f for f in self.frames if f.step["id"] == "wheel-blue-pins")
        self.assertEqual(len(wheels.before), 8)
        self.assertCountEqual(wheels.assembled, range(26, 46))

    def test_caster_is_captured_before_the_motor(self):
        frames = {f.step["id"]: f for f in self.frames}
        self.assertEqual(self.rows[164].split()[-1], "64179.dat")
        self.assertEqual(self.rows[67].split()[2:5], ["0", "120", "-220"])
        self.assertNotIn(64, self.rows)  # The original crossbeam is gone.
        axles = frames["caster-axles"]
        self.assertEqual(axles.step["refs"], [164, 165, 166])
        self.assertEqual(frames["caster-cup"].step["refs"], [66])
        self.assertEqual(frames["caster-spacer"].step["refs"], [173])
        self.assertEqual(frames["caster-close"].step["refs"], [172])
        # A tip stops flush with the last part before the next one is lowered.
        previous = {}
        for stage, x in (("caster-axles", 170), ("caster-frame", 130), ("caster-cup", 110),
                         ("caster-spacer", 90), ("caster-close", 0)):
            frame = frames[stage]
            self.assertEqual(frame.start_offsets, previous)
            snapshot = dict(part_rows(assembly_lines(frame, self.rows, [])))
            for key in (165, 166):
                self.assertEqual(snapshot[key].split()[2], str(x))
            previous = frame.end_offsets
        self.assertFalse(previous)
        for key, z in ((165, "-200"), (166, "-240")):
            row = self.rows[key].split()
            self.assertEqual(row[-1], "3708.dat")
            self.assertEqual(row[2:8], ["0", "80", z, "1", "0", "0"])
        self.assertCountEqual(frames["caster-ball"].assembled, frames["mount-caster"].step["join"])
        chassis = set(frames["right-rail"].assembled)
        self.assertTrue({66, 67, *range(156, 171)} <= chassis)
        self.assertNotIn(106, chassis)
        self.assertTrue(chassis | {155, 183, 184} <= set(frames["flag-motor"].before))
        self.assertIn(106, frames["sensor-cables"].before)

    def test_short_end_drives_flag(self):
        frames = {f.step["id"]: f for f in self.frames}
        self.assertEqual(frames["flag-axle"].step["refs"], [194])
        self.assertEqual(self.rows[194].split()[1:5], ["71", "100", "0", "-280"])
        self.assertEqual(self.rows[194].split()[-1], "4519.dat")
        self.assertEqual(self.rows[195].split()[-1], "32271.dat")
        self.assertCountEqual(frames["flag-arm"].assembled, frames["mount-flag"].step["join"])
        for pin, hole in ((104, 1), (105, 3), (131, 6)):
            self.assertEqual(self.rows[pin].split()[2:5], ["110", str(-24 - 20*(hole-1)), "-312"])
        self.assertEqual(frames["hub-beam"].step["refs"], [185])
        self.assertEqual(self.rows[185].split()[2:5], ["120", "0", "-260"])
        self.assertEqual(self.plan["flagDrive"]["axle"], 194)
        self.assertCountEqual(self.plan["flagDrive"]["fixed"], [196, 200, 198, 202, 201, 185])
        for key, z in [(194, "-280"), (198, "-260"), (201, "-240")]:
            self.assertEqual(self.rows[key].split()[2:5], ["100", "0", z])
        self.assertEqual(frames["flag-link"].step["refs"], [198, 201, 202])
        for key in (198, 201):
            self.assertEqual(self.rows[key].split()[-1], "6558.dat")
        self.assertEqual(self.rows[202].split()[-1], "32523.dat")
        self.assertNotIn(132, self.rows)

    def test_bad_insertion_positions(self):
        for ids, vector in (([165, 165], [1, 0, 0]), ([66], [1, 0, 0]), ([165], [1, 0])):
            plan = deepcopy(self.plan)
            plan["steps"][9]["offsets"] = [[ids, vector]]
            with self.subTest(ids=ids, vector=vector), self.assertRaises(ValueError):
                resolve(plan, set(self.rows))

    def test_motor_brackets_span_both_axles(self):
        frames = {f.step["id"]: f for f in self.frames}
        for name, step in (("caster-posts", "caster-frame"), ("motor-post", "caster-ball")):
            self.assertCountEqual(frames[name].assembled, frames[step].step["join"])
        support = frames["caster-ball"].assembled
        for x, rear, front, pins in ((20, 177, 186, [189]), (40, 178, 187, [190]),
                                     (80, 179, 188, [191, 192])):
            self.assertTrue({rear, front, *pins} <= set(support))
            for block, axle in ((rear, 166), (front, 165)):
                row = self.rows[block].split()
                self.assertEqual(row[-1], "42003.dat")
                self.assertEqual(row[2:5], [str(x), "60", self.rows[axle].split()[4]])
            for pin in pins:
                row = self.rows[pin].split()
                self.assertEqual(row[-1], "6558.dat")
                self.assertEqual(row[2:5], [str(x), "40" if pin == 192 else "60", "-220"])

    def test_split_and_rejoin_preserve_ids_after_the_edit(self):
        split = deepcopy(self.plan)
        at = next(i for i, s in enumerate(split["steps"]) if s["id"] == "flag-arm")
        original = split["steps"][at]
        first = {**original, "refs": [104, 105, 131], "pull": original["pull"][:1]}
        second = {**original, "id": "flag-bend", "refs": [195], "pull": original["pull"][1:],
                  "only": original["only"] + first["refs"]}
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
        for key, value in (("id", "drive-motors"), ("join", [106]), ("refs", [194, 194]),
                           ("refs", [194, 300]), ("pull", []), ("text", [[], [], [], []])):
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


class LessonSnapshots(TestCase):
    def test_cable_car_guide_axles_pause_for_bushes(self):
        _, parts, frames = load(ROOT / "cad/licensed/geometry/models/cable-car")
        stages = {f.step["id"]: f for f in frames}
        for key, side in (("28", -1), ("50", 1)):
            start = stages["rail-shafts-" + key]
            finish = stages["inner-stops-" + key]
            self.assertEqual(start.end_offsets, finish.start_offsets)
            self.assertFalse(finish.end_offsets)
            for stage, z in ((start, 80 * side), (finish, 70 * side)):
                placed = dict(part_rows(assembly_lines(stage, parts, [])))
                for shaft in start.step["refs"]:
                    self.assertEqual(float(placed[shaft].split()[4]), z)
