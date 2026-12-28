"""Named Enterprise wiring follows the fitted sensors, independent of port order."""
from unittest import TestCase

from examples.catalog import DEMOS
from ev3libs.testing import simulate
from models import robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet


class EnterpriseWiring(TestCase):
    def test_home_set_and_sensor_choices(self):
        for key, optional, devices, kit in [
            ("enterprise", "A1234", {}, 31313),
            ("enterprise-range", "A123", {"4": 33}, 31313),
            ("enterprise-dual", "A24", {"1": 29, "3": 29}, "31313 + 95650"),
        ]:
            with self.subTest(key=key):
                spec = robot_for(key).profile
                self.assertEqual((spec.kit, spec.optional), (kit, optional))
                connected = {"B": 7, "C": 7, **devices}
                self.assertEqual(spec.mismatches(connected), [])
                for port in connected:
                    self.assertTrue(spec.mismatches({**connected, port: 126}))
                self.assertTrue(spec.mismatches({**connected, "B": 8}))
                self.assertTrue(spec.mismatches({**connected, "4": 30}))
                self.assertTrue(spec.mismatches({**connected, "2": 29}))

    def test_drive_and_attachment(self):
        settings = dict(left_motor="D", right_motor="A", tool_motor="B", gyro=None)
        cls = robot_for("enterprise", **settings)
        self.assertEqual(cls.profile.roles["tool_motor"], "B")
        self.assertNotIn("heading", cls.api())
        lesson = DEMOS["enterprise"].lesson(**settings)
        self.assertEqual(lesson.compile(), snippet(cls, ["r.mission()"]).compile())
        events, status, _ = simulate(lesson, motor_types={3: 7, 0: 7})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(9, 20, 180), (9, -20, 180)])
        self.assertNotIn("tool", robot_for("enterprise", tool_motor=None).api())

    def test_physical_left_and_right_survive_remapping(self):
        settings = dict(left_color=4, right_color=2, gyro=None, infrared=None)
        cls = robot_for("enterprise-dual", **settings)
        self.assertNotIn("pressed", cls.api())
        lesson = DEMOS["enterprise-dual"].lesson(**settings)
        events, status, log = simulate(lesson, inputs={4: (29, [25, 75]), 2: (29, [50, 75])})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(tuple(row[1:] for row in log.rows), ((25, 50, 20, 50), (75, 75, 0, 0)))
        self.assertEqual(len(moves(events)), 1)
        probe = DEMOS["enterprise-range"].lesson(infrared=1, touch=None)
        events, status, _ = simulate(probe, inputs={1: (33, [25])})
        self.assertEqual(status[-1], Result.DONE)
        self.assertFalse(moves(events))

    def test_invalid_wiring(self):
        for key, settings in (
            ("enterprise", dict(right_motor="B")), ("enterprise", dict(gyro=3)),
            ("enterprise", dict(tool_motor=2)), ("enterprise", dict(right_color="A")),
            ("enterprise-dual", dict(left_color=None)), ("enterprise-dual", dict(touch=1)),
            ("enterprise-range", dict(infrared=None)), ("enterprise", dict(left_motor=None)),
        ):
            with self.subTest(key=key, settings=settings), self.assertRaises(ValueError):
                robot_for(key, **settings)
