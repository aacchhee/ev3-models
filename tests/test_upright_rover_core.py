"""Offline checks for the single-core-set Upright Rover."""

from hashlib import sha256
from unittest import TestCase

from ev3libs.testing import simulate

from classroom_vehicles.upright_rover_core import UprightRoverCore
from examples.catalog import DEMOS
from models import robot_for
from outcomes import Result
from tests.test_models import moves
from tests.vehicle_cases import check_vehicle


class UprightRoverCoreTest(TestCase):
    name = "upright-rover-core"

    def test_mission_image_and_wait_advice(self):
        lesson = DEMOS[self.name].lesson()
        self.assertEqual(sha256(lesson.compile()).hexdigest(),
                         "9f708a98c8fbd322c59c90cd55a4bbf885c1153ee3b98660924e2827d2ac161f")
        self.assertFalse(any("Add a wait" in step for step in lesson.steps()))

    def test_profile_and_wiring(self):
        check_vehicle(self, self.name, track=0.128, forward=-1, has_range=True)

    def test_direct_and_configured_geometric_motion(self):
        cases = ((UprightRoverCore, -10, 205, 206),
                 (robot_for(self.name), -10, 205, 206),
                 (robot_for(self.name, gear_ratio=2), 10, 409, 411))
        for factory, speed, distance, turn in cases:
            with self.subTest(factory=factory, speed=speed):
                robot = factory()
                robot.drive_straight(0.10, speed=10)
                robot.drive_turn(90, speed=10)
                robot.drive(0.35, speed=10)
                events, status, _ = simulate(robot)
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), [(6, speed, distance), (6, speed, turn), (6, 10, 350)])

    def test_bounded_negative_drive_and_range_stops(self):
        lesson = DEMOS[self.name].lesson()
        for samples, pulses, message in (((900, 600, 250), 2, "Object ahead"),
                                         ((2550,), 0, "No echo"),
                                         ((250,), 0, "Object ahead"),
                                         ((900,) * 4, 4, None)):
            with self.subTest(samples=samples):
                events, status, _ = simulate(lesson, inputs=UprightRoverCore.range_inputs(*samples))
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), [(6, -15, 350)] * pulses)
                self.assertIn(("stop", 0, 6, 0), events)
                if message:
                    self.assertIn(("show", message, 0), events)
