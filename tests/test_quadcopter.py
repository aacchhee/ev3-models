"""Offline checks for the stationary Quadcopter and its optional gyro input."""
import unittest

from ev3libs.testing import simulate
from ev3lessons import QUADCOPTER, Quadcopter, QuadcopterWiring
from models import KINDS, PROFILES, robot_for
from tests.test_profiles import snippet


class QuadcopterTests(unittest.TestCase):
    def test_profile_inventory_and_optional_gyro(self):
        model = PROFILES["quadcopter"]
        self.assertEqual(model.kit, "2 × 45544")
        self.assertEqual(model.wiring, QUADCOPTER.devices())
        self.assertEqual(model.optional, "2")
        connected = dict.fromkeys("ABCD", KINDS["large"][0])
        self.assertEqual(model.mismatches(connected), [])
        self.assertEqual(model.mismatches(dict(connected, D=KINDS["medium"][0])), ["D expects large"])
        self.assertEqual(model.mismatches({**connected, "2": KINDS["touch"][0]}), ["2 expects gyro"])
        self.assertEqual(model.mismatches({**connected, "2": KINDS["gyro"][0]}), [])
        connected.pop("A")
        self.assertEqual(model.mismatches(connected), ["A expects large"])

    def test_virtual_labels_and_direction(self):
        alternate = QuadcopterWiring(front="D", rear="C", left="A", right="B", gyro=4)
        for layout in (QUADCOPTER, alternate, QuadcopterWiring(gyro=None)):
            cls = robot_for("quadcopter", ports=layout.ports())
            self.assertEqual(tuple(cls.connections[k] for k in "ABCD"), layout.channels())
            self.assertEqual("angle" in cls.api(), layout.gyro is not None)
            self.assertFalse(set(cls.api()) & {"drive", "motor", "motors", "stop_all", "motor_to"})
            lesson = snippet(cls, ["r.mix(20, 5, -5)", "r.mix(10, -3, 2)"])
            self.assertEqual(lesson.motor_mask, 0)
            events, _, data = simulate(lesson)
            self.assertFalse(any(e[0] in {"stop", "time", "step", "step_sync", "sync"} for e in events))
            self.assertEqual([r[1:] for r in data.rows], [(15, 25, 25, 15), (13, 7, 8, 12)])
        cls = robot_for("quadcopter", ports=alternate.ports())
        _, _, data = simulate(snippet(cls, ["angle = r.angle()", "r.log(angle)"]), inputs={4: (KINDS["gyro"][0], [17])})
        self.assertEqual(data.rows[0][1], 17)

    def test_display_follows_the_pair_that_changes(self):
        from examples.__main__ import replay
        samples = replay("quadcopter")
        lines = [event[1:] for event in samples.events if event[0] == "show"]
        self.assertEqual(lines, [
            ("Front rear", 0, 15, 25), ("Front rear", 0, 25, 15),
            ("Left right", 0, 15, 25), ("Left right", 0, 25, 15),
            ("Front rear", 0, 20, 20),
        ])

    def test_reject_duplicates_wrong_ports_and_output(self):
        for bad in ({"front": "B"}, {"left": "E"}, {"gyro": 5}, {"right": None}):
            with self.assertRaises(ValueError):
                QuadcopterWiring(**bad)
        for cls in (Quadcopter, robot_for("quadcopter")):
            with self.assertRaises(ValueError):
                cls().stop_all()
            with self.assertRaises(ValueError):
                cls().motor("B", seconds=1)
            with self.assertRaises(ValueError):
                cls().motors("A", "C", seconds=1, first_speed=1, second_speed=1)
