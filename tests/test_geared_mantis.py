"""Run the illustrated programs with simulated sensors and motor encoders."""

from math import pi
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from ev3libs.devices import DEVICE_TYPES

from models import robot_for
from tests.test_profiles import snippet


class Stalled(Simulator):
    def read(self, kind, port=0):
        return 0 if kind == "degrees" else super().read(kind, port)


class Floor(Simulator):
    """Roll on a level bench, then squeeze a deformable ball between two pads."""

    def __init__(self, diameter, slack=0, slip=0, rate=1, fault="", confirm=True):
        super().__init__()
        self.ball = diameter
        self.slack, self.slip, self.rate = slack, slip, rate
        self.fault, self.confirm = fault, confirm
        self.nose, self.centre = 0, 38
        self.contact = self.released = False
        self.press = None

    def read(self, kind, port=0):
        if kind == "button":
            if self.fault == "stuck":
                return 3
            # A pull must resist both floor drag and acceleration of the paper.
            if self.light == "orange" and self.press is None and self.contact and self.confirm:
                self.press = self.now + 0.6
            if self.press and self.press <= self.now < self.press + 0.16:
                return 3
        return super().read(kind, port)

    def advance(self, seconds):
        old = self.position.copy()
        super().advance(seconds)
        for port in self.running:
            factor = 0 if self.fault == port else self.rate
            self.position[port] = old[port] + (self.position[port] - old[port]) * factor
        roll = sum(self.position[k] - old[k] for k in "BC") * pi * 28 / 360 * (1 - self.slip)
        self.nose += roll
        if self.contact:
            self.centre += roll
        if "A" in self.running:
            angle = self.position["A"]
            # At most 2 mm of elastic compression for this soft sample.
            stop = (30.71 - self.ball + 2) / 3.89 + self.slack
            if abs(self.centre - self.nose) < 8 and self.ball and angle >= stop:
                self.position["A"] = stop
                self.contact = True
            if self.contact and angle < stop - 1:
                self.contact, self.released = False, True
        if self.fault == "creep" and self.light == "orange":
            self.position["A"] = 4


class GearedMantisTest(TestCase):
    def program(self, name, gap=100, device=Simulator):
        path = Path(__file__).resolve().parents[1] / "robots" / "geared-mantis" / (name + ".py")
        lesson = Lesson(from_python(path.read_text(encoding="utf8"), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        machine = device if isinstance(device, Simulator) else device({"distance4": gap})
        result = Machine(lesson.program, machine).run(20)
        self.assertTrue(result["complete"])
        self.assertFalse(machine.running)
        self.assertEqual(set(machine.stopped), set("ABC"))
        self.assertTrue(all(abs(v) <= 12 for _, op, _, *rest in result["events"]
                            if op == "move" for v in rest[0]))
        return [(e[2], e[3][0]) for e in result["events"] if e[1] == "move"]

    def test_strokes(self):
        self.assertEqual(self.program("snap"), [("A", -4), ("C", 10), ("B", 10), ("A", 3)])
        for gap in (0, 49, 181, 2550):
            self.assertEqual(self.program("catch", gap), [("A", -4)])
        for gap in (50, 180, [(0, 450), (4, 140)]):
            self.assertEqual(self.program("catch", gap), [("A", -4), ("A", 3)])

    def test_pickup_travel_and_release(self):
        for size in (32, 34):
            for slack in (0, 0.75, 1.5):
                for slip in (0, 0.10, 0.15):
                    for rate in (0.8, 1.12):
                        with self.subTest(mm=size, play=slack, slip=slip, rate=rate):
                            floor = Floor(size, slack, slip, rate)
                            self.program("carry", device=floor)
                            self.assertTrue(floor.released)
                            self.assertFalse(floor.contact)
                            self.assertGreaterEqual(38 - floor.centre, 40)
                            self.assertGreater(floor.centre - floor.nose, 20)
                            self.assertGreater(2 * .35 * .020, .002 * (9.81 * .45 + 1))

    def test_empty_jam_drift_and_no_proof(self):
        for floor in (Floor(0), Floor(34, confirm=False), Floor(32, fault="stuck"),
                      Floor(32, fault="creep"), Floor(32, fault="A"), Floor(32, fault="B"),
                      Floor(32, fault="C"), Floor(32, slack=4)):
            moves = self.program("carry", device=floor)
            self.assertNotIn(("C", -10), moves)
            self.assertNotIn(("B", -10), moves)
            if floor.fault in ("B", "C"):
                self.assertLess(max(floor.position.values()), 10)

    def test_stall_deadlines(self):
        for name in ("snap", "catch", "carry"):
            self.assertNotIn(("B", 10), self.program(name, device=Stalled))

    def test_ports(self):
        cls = robot_for("geared-mantis", arms="D", ultrasonic=2)
        self.assertEqual(cls.profile.roles, {"arms": "D", "left": "C", "right": "B", "ultrasonic": "2"})
        image, ports = snippet(cls, ["r.mission()", "r.drive_straight(0.05)"]).compile_with_ports()
        self.assertTrue(image)
        self.assertEqual(ports.devices, {p: DEVICE_TYPES[k] for p, k in cls.profile.wiring.items()})
        with self.assertRaises(ValueError):
            robot_for("geared-mantis", arms="C")
