"""Exercise Flipper Sumo with the leads moved and the border guard active."""
from unittest import TestCase

from ev3libs.testing import simulate
from examples.catalog import DEMOS
from models import robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet


class FlipperWiring(TestCase):
    def test_remapped_guard_and_lift(self):
        settings = dict(flipper_motor="D", left_motor="C", right_motor="A", edge_sensor=1, infrared=2)
        cls = robot_for("flipper-sumo", **settings)
        self.assertEqual(cls.profile.wiring, {"D": "medium", "C": "large", "A": "large",
                                              "1": "color", "2": "infrared"})
        lesson = DEMOS["flipper-sumo"].lesson(**settings)
        self.assertEqual(lesson.compile(), snippet(cls, ["r.mission()"]).compile())
        for light, key, expected in (
            (30, 0, []), (30, 5, [(5, 15, 45)]),
            (30, 9, [(8, -15, 25), (8, 15, 25)]),
            (60, 9, [(5, -15, 45)]), (80, 5, [(5, -15, 45)]),
        ):
            with self.subTest(light=light, key=key):
                events, status, _ = simulate(lesson, inputs={1: (29, [light]), 2: (33, [key])},
                                             motor_types={0: 7, 2: 7, 3: 8})
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), expected)

    def test_required_devices(self):
        cls = robot_for("flipper-sumo")
        connected = {"A": 8, "B": 7, "C": 7, "3": 29, "4": 33}
        self.assertEqual(cls.profile.mismatches(connected), [])
        for port in connected:
            for kind in (126, 7 if connected[port] != 7 else 8):
                self.assertTrue(cls.profile.mismatches({**connected, port: kind}))
        for role in cls.profile.roles:
            with self.assertRaises(ValueError):
                robot_for("flipper-sumo", **{role: None})
        for settings in (dict(flipper_motor="C"), dict(left_motor="C"), dict(infrared=3),
                         dict(edge_sensor="A"), dict(flipper_motor=4)):
            with self.assertRaises(ValueError):
                robot_for("flipper-sumo", **settings)
