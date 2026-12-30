"""Exercise the three on-brick programs without hardware."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for
from tests.test_profiles import snippet


class Elephant(Simulator):
    def advance(self, seconds):
        super().advance(seconds)
        assert abs(self.position["A"]) < 27
        assert abs(self.position["B"]) < 23


class Blocked(Elephant):
    def advance(self, seconds):
        super().advance(seconds)
        self.position.update(A=0, B=0)


class TrunkTests(TestCase):
    def run_lesson(self, name, gap=150, device=Elephant):
        folder = Path(__file__).resolve().parents[1] / "robots" / "trunk-lifter"
        lesson = Lesson(from_python((folder / (name + ".py")).read_text(), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        sim = device({"distance4": gap})
        result = Machine(lesson.program, sim).run(20)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        self.assertEqual(set(sim.stopped), set("AB"))
        moves = [(e[2], e[3]) for e in result["events"] if e[1] == "move"]
        self.assertTrue(all(abs(v[0]) <= 6 for p, v in moves))
        for port in "AB":
            self.assertAlmostEqual(sim.position[port], 0, delta=4)
        return [(p, v[0]) for p, v in moves]

    def test_greeting(self):
        self.assertEqual(self.run_lesson("greet", [(0, 350), (2, 200)]),
                         [("B", -5), ("A", 6), ("A", -6), ("A", 6), ("B", 5)])
        for gap in (0, 32, 315, 2550):
            self.assertEqual(self.run_lesson("greet", gap), [])

    def test_leaf(self):
        self.assertEqual(self.run_lesson("lift"), [("B", 5), ("B", -5), ("B", 5)])

    def test_statue(self):
        for gap in (310, 2550, [(0, 350), (2, 315)], [(0, 550), (1, 420), (1.09, 550)]):
            self.assertEqual(self.run_lesson("statue", gap), [])
        self.assertEqual(self.run_lesson("statue", [(0, 330), (1, 410)]),
                         [("A", -6), ("A", 6), ("B", -5), ("B", 5)])

    def test_jam(self):
        for name in ("lift", "statue", "greet"):
            self.assertEqual(len(self.run_lesson(name, [(0, 180), (1, 260)], Blocked)), 1)

    def test_remap(self):
        cls = robot_for("trunk-lifter", trunk="D", ears="C", ultrasonic=2)
        self.assertEqual(cls.profile.roles, {"trunk": "D", "ears": "C", "ultrasonic": "2"})
        self.assertTrue(snippet(cls, ["r.mission()"]).compile_with_ports()[0])
