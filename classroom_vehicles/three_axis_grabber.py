"""A stationary scorpion with three direct drives and fixed feet."""

from ev3libs.devices import DEVICE_TYPES
from model_base import Mechanism, Model
from robot import command


class ThreeAxisGrabber(Mechanism):
    roles = {"finger": "A", "jaw": "B", "tail": "C", "ultrasonic": "4"}

    @command
    def warn(self):
        """One short tail flick from upright, well behind the forward stop."""
        self.motor(self.roles["tail"], seconds=0.26, speed=5)
        self.wait(0.15)
        self.motor(self.roles["tail"], seconds=0.26, speed=-5)


MODEL = Model("2 × 45544", "Three-axis Grabber", ThreeAxisGrabber, "three-axis-grabber",
              {"A": "medium", "B": "large", "C": "large", "4": "ultrasonic"},
              roles=ThreeAxisGrabber.roles)
DESCRIPTION = "Hold a card in front of the eyes to trigger one small tail movement."
INPUTS = {4: (DEVICE_TYPES["ultrasonic"][0], (140,))}


def example(robot):
    """Try this from upright with the space behind the tail clear."""
    gap = robot.distance_mm()
    if gap >= 50 and gap <= 180:
        robot.warn()
