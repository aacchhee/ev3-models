"""Offline checks for the fixed Passive Scoop."""

from hashlib import sha256
from unittest import TestCase

from ev3libs.testing import simulate

from classroom_vehicles.passive_scoop import PassiveScoop
from examples.catalog import DEMOS
from models import robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet
from tests.vehicle_cases import check_vehicle


class PassiveScoopTest(TestCase):
    name = "passive-scoop"

    def test_mission_image_and_wait_advice(self):
        lesson = DEMOS[self.name].lesson()
        self.assertEqual(sha256(lesson.compile()).hexdigest(),
                         "c1307b4edc672ab689bb938e11a765978bc14130569e37d2e596a6a72464d1e9")
        self.assertFalse(any("Add a wait" in step for step in lesson.steps()))

    def test_profile_and_wiring(self):
        check_vehicle(self, self.name, track=0.168, forward=1, has_range=True)

    def test_one_wheel_move_or_stop_for_tall_obstacle(self):
        lesson = DEMOS[self.name].lesson()
        for reading, expected, message in ((600, [(6, 12, 164)], None),
                                            (300, [], "Tall obstacle"),
                                            (2550, [], "No echo")):
            with self.subTest(reading=reading):
                events, status, _ = simulate(lesson, inputs=PassiveScoop.range_inputs(reading))
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), expected)
                if message:
                    self.assertIn(("show", message, 0), events)
        with self.assertRaisesRegex(ValueError, "motor A is not configured"):
            snippet(robot_for(self.name), ['r.motor("A", seconds=0.3)'])
