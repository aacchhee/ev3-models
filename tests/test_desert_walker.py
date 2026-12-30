"""Offline checks for the two motors sharing the camel's shaft."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for
from tests.test_profiles import snippet


class Jammed(Simulator):
    def advance(self, seconds):
        super().advance(seconds)
        self.position["B"] = 0


class Slipping(Simulator):
    def advance(self, seconds):
        before = self.position.get("C", 0)
        super().advance(seconds)
        self.position["C"] = (self.position.get("C", 0) + before) / 2


class WalkerTest(TestCase):
    def run_file(self, name, gap=500, device=Simulator):
        path = Path(__file__).resolve().parents[1] / "robots" / "desert-walker" / (name + ".py")
        lesson = Lesson(from_python(path.read_text(encoding="utf8"), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        sim = device({"distance4": gap})
        result = Machine(lesson.program, sim).run(38)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        self.assertEqual(set(sim.stopped), {"B", "C"})
        speeds = [e[3][0] for e in result["events"] if e[1] == "move"]
        self.assertEqual(speeds[::2], speeds[1::2])
        self.assertTrue(set(speeds) <= {9, 12})
        return tuple(round(sim.position[k]) for k in "BC"), speeds[::2]

    def test_walk_and_compare(self):
        self.assertEqual(self.run_file("walk"), ((1085, 1085), [12]))
        self.assertEqual(self.run_file("stride"), ((2165, 2165), [9, 12]))

    def test_echo(self):
        for gap in (-1, 0, 180, 2550):
            self.assertEqual(self.run_file("stop", gap), ((0, 0), []))
        self.assertEqual(self.run_file("stop", 181), self.run_file("walk"))
        for gap in (0, 179, 2550):
            (a, b), speeds = self.run_file("stop", [(0, 500), (1.2, gap)])
            self.assertEqual(speeds, [12])
            self.assertEqual(a, b)
            self.assertTrue(140 <= a <= 160)

    def test_motors_stop_together(self):
        for name in ("walk", "stop", "stride"):
            for device in (Jammed, Slipping):
                (a, b), speeds = self.run_file(name, device=device)
                self.assertEqual(len(speeds), 1)
                self.assertLess(max(a, b), 65)

    def test_ports(self):
        cls = robot_for("desert-walker", right="A", ultrasonic=2)
        self.assertEqual(cls.profile.roles, {"left": "C", "right": "A", "ultrasonic": "2"})
        self.assertTrue(snippet(cls, ["r.forward()"]).compile_with_ports()[0])
        for ports in ({"right": "C"}, {"left": "2"}, {"ultrasonic": "B"}):
            with self.assertRaises(ValueError):
                robot_for("desert-walker", **ports)
