"""Offline program and wiring checks for DroidBot Model C."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from ev3libs.testing import simulate
from models import PROFILES, robot_for
from tests.test_profiles import snippet

MODEL = "droidbot-model-c"
SOURCE = (Path(__file__).parents[1] / "robots" / MODEL / "dock.py").read_text("utf8")
PROGRAM = from_python(SOURCE, wrapper_module="studio")


def lesson(button=2, touch=100):
    sim = Simulator({"button0": [[.25, button], [.6, 0]], "touch4": [[touch, 1]]})
    events = Machine(PROGRAM, sim, 1).run(10)["events"]
    return sim, [event for event in events if event[1] == "move"]


class ModelC(TestCase):
    def test_compile_and_centre_interlock(self):
        self.assertTrue(Lesson(PROGRAM).compile().startswith(b"LEGO"))
        for key in (0, 1, 3, 4, 5):
            self.assertFalse(lesson(key)[1])
        self.assertFalse(lesson(touch=.1)[1])

    def test_contact_and_distance_limit(self):
        sim, moves = lesson(touch=1.5)
        self.assertGreaterEqual(moves[0][0], 1.1)
        self.assertEqual([m[2] for m in moves[-3:]], ["BC", "D", "A"])
        self.assertEqual(moves[-3][3], [10, 10])
        self.assertAlmostEqual(sim.position["A"], -45)
        self.assertAlmostEqual(sim.position["D"], 45)
        sim, moves = lesson()
        self.assertEqual(len(moves), 16)
        for port in "BC":
            self.assertAlmostEqual(sim.position[port], -192)

    def test_rewiring(self):
        cls = robot_for(MODEL, left_tool="A", right_tool="D")
        events, _, _ = simulate(snippet(cls, ["r.try_sockets()"]))
        self.assertEqual([e[2] for e in events if e[0] == "step"], [1, 8])
        for bad in ({"left_tool": "C"}, {"gyro": "B"}, {"right_floor": None}):
            with self.assertRaises(ValueError):
                robot_for(MODEL, **bad)
        ports = {"A": 8, "B": 7, "C": 7, "D": 8, "1": 29, "2": 32, "3": 29, "4": 16}
        self.assertFalse(PROFILES[MODEL].mismatches(ports))
        for port in ports:
            self.assertTrue(PROFILES[MODEL].mismatches({**ports, port: 126}))
