"""Exercise the three standalone programs without motor hardware."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for
from tests.test_profiles import snippet


class Stops(Simulator):
    def advance(self, seconds):
        super().advance(seconds)
        self.position["A"] = min(20, self.position["A"])
        self.position["B"] = max(-2, self.position["B"])
        self.position["C"] = max(-27, self.position["C"])


class Stuck(Stops):
    def advance(self, seconds):
        super().advance(seconds)
        self.position["A"] = 0


class ThreeAxisGrabberTest(TestCase):
    def run_file(self, name, gap=100, device=Stops, initial=None):
        folder = Path(__file__).resolve().parents[1] / "robots" / "three-axis-grabber"
        lesson = Lesson(from_python((folder / (name + ".py")).read_text(), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        sim = device({"distance4": gap})
        sim.position.update(initial or {})
        result = Machine(lesson.program, sim).run(20)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        self.assertEqual(set(sim.stopped), set("ABC"))
        moves = [(p, v[0]) for _, op, p, *v in result["events"] if op == "move"]
        self.assertTrue(all(abs(v[0]) <= 5 for p, v in moves))
        if device is Stops:
            for port, angle in zip("ABC", (1, 26, 0)):
                self.assertAlmostEqual(sim.position[port], angle, delta=2, msg=name)
        return "".join(p for p, v in moves)

    def test_start_poses(self):
        for pose in (None, {"A": 1, "B": 26, "C": 0}, {"A": -8, "B": 15, "C": 21}):
            self.assertEqual(self.run_file("calm", initial=pose), "AABBCC")

    def test_warning_and_grip(self):
        for gap in (50, 180, [(0, 450), (6, 140)]):
            self.assertEqual(self.run_file("grab", gap), "AABBCCABBA")
            self.assertEqual(self.run_file("warn", gap), "AABBCCCCABBA")
        for gap in (0, 49, 181, 2550):
            self.assertEqual(self.run_file("warn", gap), "AABBCC")

    def test_no_stop_and_jam(self):
        for name in ("calm", "grab", "warn"):
            self.assertEqual(self.run_file(name, device=Simulator), "A")
            self.assertEqual(self.run_file(name, device=Stuck), "AA")

    def test_remap(self):
        cls = robot_for("three-axis-grabber", jaw="D", tail="B", ultrasonic=2)
        self.assertEqual(cls.profile.roles, {"finger": "A", "jaw": "D", "tail": "B", "ultrasonic": "2"})
        self.assertTrue(snippet(cls, ["r.mission()"]).compile_with_ports()[0])
        with self.assertRaises(ValueError):
            robot_for("three-axis-grabber", jaw="C")
