"""Compile and run the classroom examples on a simulated stand."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for
from tests.test_profiles import snippet


class Crane(Simulator):
    def advance(self, seconds):
        super().advance(seconds)
        self.position["A"] = max(-8, self.position["A"])
        self.position["D"] = min(45, self.position["D"])


class FixedArm(Crane):
    limit = 0

    def advance(self, seconds):
        super().advance(seconds)
        self.position["D"] = min(self.limit, self.position["D"])


class LowTowerCraneTests(TestCase):
    def run_file(self, name, key=0, device=Crane, initial=None):
        folder = Path(__file__).resolve().parents[1] / "robots" / "low-tower-crane"
        lesson = Lesson(from_python((folder / (name + ".py")).read_text(), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        sim = device({"button0": key})
        sim.position.update(initial or {})
        result = Machine(lesson.program, sim).run(82)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        self.assertEqual(set(sim.stopped), {"A", "D"})
        moves = [(e[2], e[3]) for e in result["events"] if e[1] == "move"]
        self.assertTrue(all(abs(v[0]) <= 7 for p, v in moves))
        return "".join(p for p, v in moves), sim.position

    def test_transfer(self):
        for name, buttons in (("cup", 2), ("load", [(0, 4), (6, 5)])):
            for start in ({}, {"A": 16, "D": -8}):
                moves, pos = self.run_file(name, buttons, initial=start)
                self.assertEqual(moves, "AADDADA")
                self.assertAlmostEqual(pos["A"], 30, delta=5)
                self.assertAlmostEqual(pos["D"], -10, delta=5)

    def test_buttons(self):
        self.assertEqual(self.run_file("load", 0)[0], "AADD")
        self.assertEqual(self.run_file("load", 4)[0], "AADDAD")
        self.assertEqual(self.run_file("cup", 5)[0], "AADD")

    def test_missing_stop_or_jam(self):
        self.assertEqual(self.run_file("cup", 2, Simulator)[0], "A")
        for deg in (0, 1, 12, 33):
            class EarlyStop(FixedArm):
                limit = deg
            for program, key in (("cup", 2), ("load", 4)):
                self.assertEqual(self.run_file(program, key, EarlyStop)[0], "AAD")

    def test_hand_only(self):
        for buttons in (0, [(0, 3), (6, 1)], [(0, 1), (10, 3)]):
            self.assertEqual(self.run_file("balance", buttons)[0], "")

    def test_remap(self):
        cls = robot_for("low-tower-crane", gripper="B", arm="C")
        self.assertEqual(cls.profile.roles, {"gripper": "B", "arm": "C"})
        self.assertTrue(snippet(cls, ["r.mission()"]).compile_with_ports()[0])
