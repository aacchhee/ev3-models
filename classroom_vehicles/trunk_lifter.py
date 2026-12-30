"""Stationary elephant with independent trunk and ears."""

from ev3libs.devices import DEVICE_TYPES
from model_base import Mechanism, Model
from robot import command


class TrunkLifter(Mechanism):
    roles = {"ears": "A", "trunk": "B", "ultrasonic": "4"}

    @command
    def greet(self):
        """From a level trunk and upright ears, make one short wave."""
        self.motor(self.roles["trunk"], seconds=0.22, speed=-5)
        self.motor(self.roles["ears"], seconds=0.25, speed=6)
        self.motor(self.roles["ears"], seconds=0.25, speed=-6)
        self.motor(self.roles["trunk"], seconds=0.22, speed=5)


MODEL = Model(45544, "Trunk Lifter", TrunkLifter, "trunk-lifter",
              {"A": "large", "B": "large", "4": "ultrasonic"}, roles=TrunkLifter.roles)
DESCRIPTION = "Bring a book up to the eyes and watch the trunk and ears."
INPUTS = {4: (DEVICE_TYPES["ultrasonic"][0], (170,))}


def example(robot):
    """Use a flat target at eye height."""
    gap = robot.distance_mm()
    if gap >= 70 and gap <= 250:
        robot.greet()
