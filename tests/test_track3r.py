"""Projections and connections for TRACK3R's interchangeable tools."""
from collections import Counter
from math import atan2, degrees, dist
from pathlib import Path
from unittest import TestCase

from cad.step_plan import load


MODEL = Path(__file__).resolve().parents[1] / "cad/lessons/geometry/models/track3r"


def centre(rows, key):
    return tuple(map(float, rows[key].split()[2:5]))


def along(rows, key, axis, length):
    row = rows[key].split()
    return tuple(x + length * float(row[5 + 3*i + axis])
                 for i, x in enumerate(centre(rows, key)))


class TrackedGuides(TestCase):
    def test_exclusive_tools_and_hardware(self):
        for tool in ("base", "spinner", "claw", "ball", "hammer"):
            with self.subTest(tool=tool):
                plan, rows, frames = load(MODEL, tool)
                self.assertCountEqual(rows, frames[-1].assembled)
                steps = {f.step["id"] for f in frames}
                self.assertEqual({key for key, ids in plan["choices"].items() if steps.intersection(ids)}, {tool})
                counts = Counter(row.split()[-1] for row in rows.values())
                self.assertEqual(counts["95646c01.dat"], 1)
                self.assertEqual(counts["95658.dat"], 2)
                self.assertEqual(counts["95654.dat"], 1)
                self.assertEqual(counts["99455.dat"], int(tool != "base"))
                self.assertEqual(counts["95650.dat"], int(tool == "spinner"))
                self.assertEqual(counts["54821.dat"], 3 if tool == "ball" else 0)
                self.assertEqual(counts["41239.dat"], 4)
                belts = [f.step for f in frames if f.step["id"].endswith("-belt")]
                self.assertEqual(len(belts), 2)
                for step in belts:
                    self.assertEqual(Counter(rows[k].split()[-1] for k in step["refs"]),
                                     {"53992k01.dat": 24, "53992k02.dat": 12})

    def test_ports_and_exploded_plugs(self):
        for tool in ("base", "spinner", "ball", "claw", "hammer"):
            plan, rows, frames = load(MODEL, tool)
            ports = set("BC4" if tool == "base" else "ABC4")
            self.assertEqual(set(plan["cover"]["routes"]), ports)
            if tool == "spinner":
                ports.add("3")
            self.assertEqual({p for p in plan["routes"] if len(p) == 1}, ports)
            self.assertEqual(set(plan["routes"]), set(plan["flat"]))
            plugs = [i for p in ports for i in plan["flat"][p]["plugs"]]
            self.assertCountEqual(plugs, [k for k, row in rows.items() if row.endswith("933c01.dat")])
            leads = Counter()
            for frame in frames:
                leads.update(frame.step.get("cables", {}))
            self.assertEqual(leads, Counter({"11145": 3 if tool == "base" else 4,
                                             "11146": int(tool == "spinner")}))
            for name, spec in plan["flat"].items():
                path = plan["routes"][name]
                for i, offset, point in zip(spec["plugs"], spec["offsets"], [path[0], path[-1]], strict=True):
                    expected = tuple(x+y for x, y in zip(along(rows, i, 2, 14), offset, strict=True))
                    self.assertLess(dist(expected, point), .1, name)

    def test_battery_rails_and_service(self):
        for tool in ("base", "spinner", "ball", "claw", "hammer"):
            plan, rows, frames = load(MODEL, tool)
            self.assertEqual(centre(rows, 28), (0, -120, 0))
            for rail, pins in ((245, (21, 22)), (246, (23, 24))):
                self.assertTrue(rows[rail].endswith("32316.dat"))
                for pin, end in zip(pins, (40, -40), strict=True):
                    self.assertTrue(rows[pin].endswith("6558.dat"))
                    self.assertEqual(centre(rows, pin), along(rows, rail, 2, end))
            finished, stop, lift, lid, refit = frames[-5:]
            self.assertEqual(stop.assembled, finished.assembled)
            self.assertEqual(refit.assembled, finished.assembled)
            self.assertEqual(plan["reader"]["extra"], [stop.step["chapter"]])
            for frame in (stop, lift, lid, refit):
                self.assertEqual(frame.step["optional"], 1)
                self.assertFalse(frame.step["refs"] or frame.step.get("cables"))
                self.assertNotIn("page", frame.step)
            self.assertEqual(lid.assembled, lift.assembled)
            plugs = {lead["plugs"][0] for name, lead in plan["flat"].items() if len(name) == 1}
            self.assertEqual(set(stop.assembled) - set(lift.assembled), {28, *plugs})
            self.assertEqual(lift.step["off"][0][1], [0, -175, 0])
            for port in plan["cover"]["routes"] + (["3"] if tool == "spinner" else []):
                flat = plan["flat"]
                self.assertEqual(flat[port + "-up"]["plugs"], flat[port]["plugs"])
                self.assertEqual(flat[port + "-up"]["offsets"], [[0, -175, 0], [0, 0, 0]])

    def test_extension_and_colour_sensor(self):
        _, rows, frames = load(MODEL, "spinner")
        mount = next(f.step for f in frames if f.step["id"] == "tool-mount")
        self.assertCountEqual(mount["slide"][0][0], mount["join"])
        for start in (247, 253):
            self.assertEqual([centre(rows, i)[0] for i in range(start, start+6)],
                             [-100, -140, -100, -140, -160, -180])
            self.assertTrue(rows[start+4].endswith("43093.dat"))
        for i in (147, 148, 182, 185):
            self.assertTrue(rows[i].endswith("32054.dat"))
        self.assertEqual(centre(rows, 614)[2], 40)

    def test_claw_pivot_clearance(self):
        _, rows, _ = load(MODEL, "claw")
        self.assertEqual(sum(r.endswith("99008.dat") for r in rows.values()), 3)
        for side, axle, block, jaw, bracket, link in (
                (-40, 431, 405, 414, 241, 446), (40, 432, 406, 424, 242, 447)):
            self.assertTrue(rows[axle].endswith("99008.dat"))
            self.assertEqual(centre(rows, axle), (-366, -168, side))
            # Short cross in jaw, smooth middle in carrier, long cross keyed
            # in the support and extending through the white mounting panel.
            for depth, part in [(30, jaw), (10, 410), (-10, block), (-30, bracket)]:
                self.assertEqual(along(rows, axle, 0, depth)[0], centre(rows, part)[0])
            self.assertEqual(centre(rows, block)[1:], (-168, side))
            # Links swing only in y/z. The full nominal shaft must not stand proud.
            self.assertGreaterEqual(along(rows, axle, 0, 40)[0], centre(rows, link)[0] + 10)

    def test_bent_arms_and_slider(self):
        _, jaw, _ = load(MODEL, "claw")
        for base in (411, 421):
            for offset in (0, 8):
                hole = along(jaw, base+offset, 0, 80)
                self.assertLess(dist(hole[1:], centre(jaw, base+5)[1:]), .01)
                for pin, depth in ((base+1, -80), (base+2, -140)):
                    hole = along(jaw, base+offset, 2, depth)
                    self.assertLess(dist(hole[1:], centre(jaw, pin)[1:]), .01)
        _, launcher, _ = load(MODEL, "ball")
        self.assertEqual(centre(launcher, 328)[1:], centre(launcher, 315)[1:])
        self.assertEqual(dist(centre(launcher, 314)[:2], centre(launcher, 306)[:2]), 20)
        self.assertLess(dist(along(launcher, 348, 1, -10), (-526.85, -274.2, 0)), .1)

    def test_claw_start_index(self):
        _, rows, _ = load(MODEL, "claw")
        _, y, z = centre(rows, 435)
        _, upper_y, upper_z = centre(rows, 439)
        self.assertAlmostEqual(degrees(atan2(z - upper_z, y - upper_y)), -10, places=3)

    def test_forks_use_gear_side_holes(self):
        # Keep the gear-side fork holes and extend the two outer rails.
        # The original three-stud spacing lets a tooth graze the barrel.
        _, rows, _ = load(MODEL, "ball")
        for pin, fork, axle in ((301, 316, 326), (320, 317, 327)):
            x, y, z = centre(rows, fork)
            self.assertEqual(centre(rows, pin)[:2], (x + 10, y + 20))
            self.assertEqual(centre(rows, axle), (x, y, z))
            self.assertEqual((x, y), centre(rows, 315)[:2])
            self.assertEqual(centre(rows, 306)[0] - centre(rows, pin)[0], 80)
        for rail, pin in ((300, 301), (319, 320)):
            self.assertTrue(rows[rail].endswith("32524.dat"))
            self.assertEqual(centre(rows, rail)[0] - centre(rows, pin)[0], 40)
        self.assertTrue(rows[328].endswith("44294.dat"))
        self.assertEqual(centre(rows, 329)[0] - centre(rows, 328)[0], 80)
        self.assertEqual(centre(rows, 347)[0], centre(rows, 315)[0] - 20)

    def test_hammer_head_pins_straddle_both_faces(self):
        _, hammer, _ = load(MODEL, "hammer")
        for pin, elbow, panel in ((523, 517, 546), (524, 519, 545)):
            collar = centre(hammer, pin)
            self.assertEqual(collar[0], centre(hammer, elbow)[0]+10)
            self.assertEqual(collar[0], centre(hammer, panel)[0]-10)

    def test_short_end_of_drive_axle_faces_tool(self):
        for tool, key in (("ball", 311), ("claw", 433), ("hammer", 530)):
            _, rows, _ = load(MODEL, tool)
            self.assertTrue(rows[key].endswith("99008.dat"))
            # Its cylindrical sleeve spans local X = 0 to 20, followed by the short end.
            self.assertEqual(centre(rows, key), (-366, -148, 0))
            self.assertEqual(along(rows, key, 0, 20), (-386, -148, 0))
            self.assertEqual(along(rows, key, 0, -40), (-326, -148, 0))

    def test_spinner_running_gap_and_depth(self):
        _, rows, _ = load(MODEL, "spinner")
        face, y, z = centre(rows, 149)
        # The rear of each 32184 is 10 LDU behind the centre.
        for k in (214, 219):
            self.assertEqual(rows[k].split()[-1], "32184.dat")
            self.assertAlmostEqual(face - (centre(rows, k)[0] + 10), 2.5)
        # 6587 projects 29.5 LDU along local -X. Keep 6 mm past the face.
        self.assertEqual(rows[224].split()[-1], "6587.dat")
        self.assertEqual(along(rows, 224, 0, -29.5), (face + 15, y, z))

    def test_panel_teeth_tilt_clear_of_motor_roofs(self):
        _, rows, _ = load(MODEL, "base")
        for pin, tooth, sign in ((204, 205, 1), (212, 213, -1)):
            self.assertEqual(along(rows, pin, 0, 10), centre(rows, tooth))
            # Local -Z points outwards on both sides.
            # Check the measured five-degree setting of both keyed pairs.
            p, t = rows[pin].split(), rows[tooth].split()
            self.assertAlmostEqual(abs(float(p[9])), .08668, places=4)
            self.assertAlmostEqual(float(t[10]), -.08668, places=4)
            self.assertAlmostEqual(float(t[13]), -sign * .996236, places=5)
