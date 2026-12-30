"""Run the illustrated programs with simulated sensors and motor encoders."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from ev3libs.devices import DEVICE_TYPES

from models import robot_for
from tests.test_profiles import snippet


class Stalled(Simulator):
    def read(self, kind, port=0):
        return 0 if kind == "degrees" else super().read(kind, port)


class GearedMantisTest(TestCase):
    def program(self, name, gap=100, device=Simulator):
        path = Path(__file__).resolve().parents[1] / "robots" / "geared-mantis" / (name + ".py")
        lesson = Lesson(from_python(path.read_text(encoding="utf8"), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        machine = device({"distance4": gap})
        result = Machine(lesson.program, machine).run(15)
        self.assertTrue(result["complete"])
        self.assertFalse(machine.running)
        self.assertEqual(set(machine.stopped), set("ABC"))
        self.assertTrue(all(abs(v) <= 12 for _, op, _, *rest in result["events"]
                            if op == "move" for v in rest[0]))
        return [(e[2], e[3][0]) for e in result["events"] if e[1] == "move"]

    def test_strokes(self):
        self.assertEqual(self.program("snap"), [("A", -4), ("BC", 12), ("A", 4)])
        self.assertEqual(self.program("carry"), [("A", -4), ("A", 4), ("BC", -12),
                                                 ("A", -4), ("BC", -12), ("A", 4)])
        for gap in (0, 49, 181, 2550):
            self.assertEqual(self.program("catch", gap), [("A", -4)])
        for gap in (50, 180, [(0, 450), (4, 140)]):
            self.assertEqual(self.program("catch", gap), [("A", -4), ("A", 4)])

    def test_stall_deadlines(self):
        for name in ("snap", "catch", "carry"):
            self.program(name, device=Stalled)

    def test_ports(self):
        cls = robot_for("geared-mantis", arms="D", ultrasonic=2)
        self.assertEqual(cls.profile.roles, {"arms": "D", "left": "C", "right": "B", "ultrasonic": "2"})
        image, ports = snippet(cls, ["r.mission()", "r.drive_straight(0.05)"]).compile_with_ports()
        self.assertTrue(image)
        self.assertEqual(ports.devices, {p: DEVICE_TYPES[k] for p, k in cls.profile.wiring.items()})
        with self.assertRaises(ValueError):
            robot_for("geared-mantis", arms="C")
