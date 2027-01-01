"""Offline program and wiring checks for DroidBot Model C."""
from math import pi
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from ev3libs.testing import simulate
from examples.builders import test_sockets as package_lesson
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import types
from models import PROFILES, robot_for
from tests.test_profiles import snippet

MODEL = "droidbot-model-c"
SOURCE = (Path(__file__).parents[1] / "robots" / MODEL / "dock.py").read_text("utf8")
PROGRAM = from_python(SOURCE, wrapper_module="studio")


class Box(Simulator):
    """Static friction threshold, free box and level lane. All lengths are mm."""

    def __init__(self, gap=50, force=0.9, friction=0.85, mass=0.20, stroke=1.6, button=2):
        super().__init__({"button0": [[.25, button], [.6, 0]]})
        self.gap, self.stroke = gap, stroke
        self.slides = mass * 9.81 * friction < force
        self.slide = self.peak = 0

    def read(self, kind, port=0):
        if (kind, port) == ("touch", 4):
            travel = -(self.position["B"] + self.position["C"]) * 28 * pi / 360
            self.peak = max(self.peak, travel)
            if self.slides:
                self.slide = max(self.slide, travel - self.gap)
            return int(travel >= self.gap + self.slide + self.stroke)
        return super().read(kind, port)


def run(sim):
    events = Machine(PROGRAM, sim, 1).run(10)["events"]
    return [event for event in events if event[1] == "move"]


def package(touch):
    events, status, _ = simulate(package_lesson(), buttons=(2, 0), inputs={4: (16, touch)},
                                 motor_types=types(PROFILES[MODEL]))
    if status[-1] != Result.DONE:
        raise AssertionError(status)
    return moves(events)


class ModelC(TestCase):
    def test_compile_and_centre_interlock(self):
        self.assertTrue(Lesson(PROGRAM).compile().startswith(b"LEGO"))
        for key in (0, 1, 3, 4, 5):
            self.assertFalse(run(Box(button=key)))
        self.assertFalse(run(Box(gap=-3)))
        self.assertFalse(package([100]))
        self.assertFalse(package([0, 100]))

    def test_early_pulse_never_operates_the_sockets(self):
        for step in range(27):
            # Test a 20 ms pulse at every check through the final 116 degrees.
            t = .85 + .1*min(step, 8) + max(step-8, 0)/30 - .005
            sim = Simulator({"button0": [[.1, 2], [.35, 0]], "touch4": [[t, 1], [t+.02, 0]]})
            result = Machine(PROGRAM, sim, 1).run(10)
            commands = [e for e in result["events"] if e[1] == "move"]
            self.assertEqual([e[2] for e in commands], ["BC"] * step)
            self.assertIn("Check bumper", [e[2] for e in result["events"] if e[1] == "write"])
            self.assertFalse(sim.running)
            self.assertEqual(package([0] * (2+step) + [100, 0, 0]), [(6, -10, 10)] * min(step, 8) + [(6, -6, 2)] * max(step-8, 0))

    def test_packaged_replay_confirms_the_press(self):
        from examples.__main__ import replay
        events = replay(MODEL).events
        self.assertIn(("show", "Docked", 0), events)
        self.assertEqual(moves(events)[-3:], [(6, 10, 24), (8, 10, 45), (1, -10, 45)])

    def test_three_docks_and_release(self):
        for gap, force, stroke in [(49, .6, 1), (50, .9, 1.6), (51, 1, 1.8)]:
            sim = Box(gap=gap, force=force, stroke=stroke)
            commands = run(sim)
            self.assertGreaterEqual(sim.peak, gap + stroke)
            self.assertLess(sim.peak, gap + 3.2)
            self.assertEqual(sim.slide, 0)
            self.assertEqual(commands[-3][2:4], ["BC", [10, 10]])
            self.assertFalse(sim.read("touch", 4))
            self.assertLess(-sim.position["B"] * 28 * pi / 180, gap - 8)
            self.assertAlmostEqual(sim.position["B"], sim.position["C"])
            self.assertAlmostEqual(sim.position["A"], -45)
            self.assertAlmostEqual(sim.position["D"], 45)
            self.assertFalse(sim.running)
        # 2 initial readings, 21 approach steps, contact at 102 degrees.
        self.assertEqual(package([0] * 23 + [100, 100, 0, 0, 0]),
                         [(6, -10, 10)] * 8 + [(6, -6, 2)] * 13 +
                         [(6, 10, 24), (8, 10, 45), (1, -10, 45)])

    def test_missing_and_sliding_box_never_count_as_docked(self):
        for sim in (Box(gap=100), Box(mass=.1, friction=.3, force=.6)):
            commands = run(sim)
            self.assertEqual(len(commands), 26)
            self.assertAlmostEqual(sim.peak, 116 * pi * 28 / 180, places=4)
            self.assertEqual(sim.position["A"], 0)
            self.assertEqual(sim.position["D"], 0)
            self.assertFalse(sim.running)
        self.assertGreater(sim.slide, 6)
        self.assertEqual(package([0] * 29), [(6, -10, 10)] * 8 + [(6, -6, 2)] * 18)

    def test_last_step_and_stuck_bumper(self):
        # Only the last allowed step can reach this simulated switch.
        sim = Box(gap=54.8)
        self.assertEqual([e[2] for e in run(sim)], ["BC"] * 27 + ["D", "A"])
        self.assertEqual(package([0] * 28 + [100, 100, 0, 0, 0])[-3:],
                         [(6, 10, 24), (8, 10, 45), (1, -10, 45)])
        for end in ([], [[2.6, 0], [2.74, 1]]):
            sim = Simulator({"button0": [[.25, 2], [.6, 0]], "touch4": [[2.3, 1], *end]})
            commands = run(sim)
            self.assertEqual(commands[-1][2:4], ["BC", [10, 10]])
            self.assertFalse(sim.running)
        for readings in ([100], [0, 100]):
            self.assertEqual(package([0] * 23 + [100, 100, *readings])[-1], (6, 10, 24))

    def test_duplicate_roles_in_studio_inhibit_start(self):
        for old, new in [('LEFT_SOCKET = "D"', 'LEFT_SOCKET = "B"'),
                         ('LEFT_SOCKET = "D"', 'LEFT_SOCKET = "AD"'),
                         ('RIGHT_SOCKET = "A"', 'RIGHT_SOCKET = "BC"'),
                         ('RIGHT_SOCKET = "A"', 'RIGHT_SOCKET = "AB"'),
                         ('LEFT_SOCKET = "D"', 'LEFT_SOCKET = "C"'),
                         ('LEFT_SOCKET = "D"', 'LEFT_SOCKET = "A"'),
                         ('RIGHT_SOCKET = "A"', 'RIGHT_SOCKET = "B"'),
                         ('RIGHT_SOCKET = "A"', 'RIGHT_SOCKET = "C"'),
                         ('RIGHT_FLOOR = 3', 'RIGHT_FLOOR = 1')]:
            with self.subTest(new=new):
                program = from_python(SOURCE.replace(old, new), wrapper_module="studio")
                Lesson(program).compile()
                result = Machine(program, Box(), 1).run(10)
                self.assertTrue(result["complete"])
                self.assertFalse(any(event[1] == "move" for event in result["events"]))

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
