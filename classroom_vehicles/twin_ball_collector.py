"""A floor collector with two paddle rows on a common shaft."""
from model_base import Model
from . import CoreVehicle


class TwinBallCollector(CoreVehicle):
    """B and C drive. The classroom projects also use D for both gates."""

    roles = {"left": "B", "right": "C", "paddles": "D"}
    track_width = 0.1688


MODEL = Model(45544, "Twin Ball Collector", TwinBallCollector, "twin-ball-collector",
              {"B": "large", "C": "large", "D": "medium"}, roles=TwinBallCollector.roles)
DESCRIPTION = "Check the drive with the lanes empty before collecting two 40 mm balls."
INPUTS = None


def example(robot):
    """Measure a short advance. Use the illustrated projects for the loaded cycle."""
    robot.drive_straight(0.05, speed=8)
