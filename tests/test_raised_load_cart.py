"""Offline checks for the sensorless Raised-load Cart."""

from hashlib import sha256
from unittest import TestCase

from examples.__main__ import replay
from examples.catalog import DEMOS
from models import robot_for
from tests.test_models import moves
from tests.test_profiles import snippet
from tests.vehicle_cases import check_vehicle


class RaisedLoadCartTest(TestCase):
    name = "raised-load-cart"

    def test_mission_image_and_wait_advice(self):
        lesson = DEMOS[self.name].lesson()
        self.assertEqual(sha256(lesson.compile()).hexdigest(),
                         "2045254a95ceff5e6aef39d867e0001cca37c66c049eeb64521f63fa7bcba586")
        self.assertFalse(any("Add a wait" in step for step in lesson.steps()))

    def test_profile_and_wiring(self):
        check_vehicle(self, self.name, track=0.120, forward=1, has_range=False)

    def test_slow_forward_lesson_with_no_sensor_or_all_output_brake(self):
        cls = robot_for(self.name)
        self.assertNotIn("distance_mm", cls.api())
        with self.assertRaisesRegex(ValueError, "configured ultrasonic"):
            snippet(cls, ["mm = r.distance_mm()"])
        events = replay(self.name).events
        self.assertEqual(moves(events), [(6, 10, 205)])
        self.assertEqual([event for event in events if event[0] == "stop"], [("stop", 0, 6, 0)])
