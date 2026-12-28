"""Cross-check the Endeavour assembly, physical trays and controller assignments."""
from collections import Counter
from pathlib import Path
import re
import unittest

from cad.step_plan import load
from models import PROFILES


MODEL = Path(__file__).resolve().parents[1] / "cad/lessons/geometry/models/endeavour"
# The LXF has captive red motor hubs and a touch button as separate components.
CAPTIVE = {"99617c01", "99543", "99386"}
WHOLE = {"99550c01": "95658", "99535c01": "99455", "99385c01": "95648"}
CABLE = {25: "11145", 35: "11146", 50: "11147"}


class Endeavour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, lines, frames = load(MODEL)
        cls.parts = {key: line.split() for key, line in lines.items()}
        cls.frames = {frame.step["id"]: frame for frame in frames}

    def test_physical_tray_for_each_step(self):
        self.assertCountEqual(self.parts, range(1, 90))
        self.assertCountEqual(self.frames["final-check"].assembled, self.parts.keys())
        self.assertCountEqual(self.plan["cover"]["refs"], self.parts.keys())
        chapters = (MODEL / "public.yml").read_text(encoding="utf8")
        pages = chapters.split("        - plate: endeavour-step-")[1:]
        total = Counter()
        for n, (page, step) in enumerate(zip(pages, self.plan["steps"], strict=True), 1):
            self.assertEqual(page.splitlines()[0], f"{n:02}")
            tray = Counter()
            for key in step["refs"]:
                row = self.parts[key]
                design = row[-1].removesuffix(".dat")
                if design not in CAPTIVE:
                    tray[f"{WHOLE.get(design, design)}-{row[1]}"] += 1
            for design, count in self.plan["drawing"].get(step["id"], {}).get("cables", {}).items():
                tray[design+"-0"] += count
            printed = Counter({k: int(v) for k, v in re.findall(r"(\d+-\d+):(\d+)", page)})
            self.assertEqual(tray, printed, step["id"])
            total.update(tray)
        self.assertEqual(total.total(), 92)
        self.assertEqual([total[d+"-0"] for d in CABLE.values()], [4, 2, 1])
        self.assertEqual(total["99948-494"], 1)

    def test_roles_socket_order_and_lengths(self):
        profile = PROFILES["endeavour"]
        routes = {name: r for name, r in self.plan["routes"].items() if "port" in r}
        ends = Counter()
        for name, key, role, kind in (
            ("left", 29, "left_motor", "large"), ("right", 19, "right_motor", "large"),
            ("medium", 51, "tool_motor", "medium"), ("touch", 70, "touch", "touch"),
            ("gyro", 76, "gyro", "gyro"), ("colour", 54, "center_color", "color"),
            ("range", 9, "ultrasonic", "ultrasonic"),
        ):
            lead = routes[name]
            self.assertEqual(lead["device"], key)
            self.assertEqual(lead["port"], profile.roles[role])
            self.assertEqual(profile.wiring[lead["port"]], kind)
            ends.update([str(key), "1:"+lead["port"]])
        self.assertEqual(len(ends), 14)
        self.assertCountEqual(routes, self.frames["final-check"].step["routes"])
        for name in ("touch", "colour", "range", "left", "right"):
            loose = self.plan["routes"][name+"-loose"]
            self.assertEqual([loose["device"], loose["cm"]], [routes[name]["device"], routes[name]["cm"]])
        plugs, unplugged, cables = Counter(), Counter(), Counter()
        for step in self.plan["steps"]:
            settings = self.plan["drawing"].get(step["id"], {})
            plugs.update(map(str, settings.get("plugs", [])))
            unplugged.update(settings.get("unplug", []))
            cables.update(settings.get("cables", {}))
        self.assertEqual(ends, plugs)
        self.assertEqual(unplugged, Counter("1:"+p for p in profile.wiring))
        self.assertEqual(cables, Counter(CABLE[r["cm"]] for r in routes.values()))

    def test_sensor_directions_and_axle_seating(self):
        def at(key):
            return [round(float(v)) for v in self.parts[key][2:5]]

        def axis(key, column):
            return [round(float(v)) for v in self.parts[key][5+column:14:3]]

        # Positive X is forward, positive Z to the robot's left and Y down.
        self.assertEqual(at(9)[2], at(29)[2])
        self.assertEqual(at(70)[2], at(19)[2])
        self.assertLess(at(70)[2], at(54)[2])
        self.assertLess(at(54)[2], at(9)[2])
        self.assertEqual(axis(70, 2), [-1, 0, 0])
        self.assertEqual(axis(9, 2), [-1, 0, 0])
        self.assertEqual(axis(54, 2), [0, -1, 0])
        self.assertEqual(axis(76, 1), [0, 1, 0])
        self.assertEqual(at(53)[2], at(54)[2])
        self.assertGreater(at(72)[0], at(70)[0])
        for axle, bush, motor in [(20, 21, 19), (30, 31, 29)]:
            self.assertEqual(abs(at(axle)[2]-at(bush)[2]), 8)
            self.assertEqual(abs(at(motor)[2]-at(bush)[2]), 40)

    def test_sections_reference_real_visible_parts(self):
        for name, frame in self.frames.items():
            detail = self.plan["drawing"].get(name, {}).get("section")
            if detail:
                self.assertLessEqual({detail["shaft"], *detail["through"]}, set(frame.assembled), name)
