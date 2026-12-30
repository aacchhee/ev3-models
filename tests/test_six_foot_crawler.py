"""Foot cycles and the one-sided turn with virtual tachometers."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for
from tests.test_profiles import snippet


class Jammed(Simulator):
    def advance(self, seconds):
        super().advance(seconds)
        self.position["B"] = 0


class CrawlerTest(TestCase):
    def run_file(self, name, gap=100, device=Simulator):
        path = Path(__file__).resolve().parents[1] / "robots" / "six-foot-crawler" / (name + ".py")
        lesson = Lesson(from_python(path.read_text(encoding="utf8"), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        sim = device({"distance4": gap})
        result = Machine(lesson.program, sim).run(20)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        self.assertEqual(set(sim.stopped), {"B", "C"})
        self.assertTrue(all(e[3] == [-15] for e in result["events"] if e[1] == "move"))
        return tuple(round(sim.position[k]) for k in "CB")

    def test_walk_and_phase(self):
        self.assertEqual(self.run_file("walk"), (-648, -648))
        self.assertEqual(self.run_file("phase"), (-864, -1080))

    def test_range(self):
        for invalid in (0, 2550):
            self.assertEqual(self.run_file("turn", invalid), (0, 0))
        self.assertEqual(self.run_file("turn", 161), (-648, -648))
        self.assertEqual(self.run_file("turn", 160), (-432, 0))
        a, b = self.run_file("turn", [(0, 500), (1.2, 120)])
        self.assertEqual(a - b, -432)
        self.assertLess(b, 0)

    def test_jammed_right_stops_both(self):
        for name in ("walk", "turn", "phase"):
            self.assertEqual(self.run_file(name, 500, Jammed), (-45, 0))

    def test_ports(self):
        cls = robot_for("six-foot-crawler", left="D", ultrasonic=2)
        self.assertEqual(cls.profile.roles, {"left": "D", "right": "B", "ultrasonic": "2"})
        self.assertTrue(snippet(cls, ["r.forward()", "r.turn_right()"]).compile_with_ports()[0])
        with self.assertRaises(ValueError):
            robot_for("six-foot-crawler", right="C")
