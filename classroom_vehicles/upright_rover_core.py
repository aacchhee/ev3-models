"""The tall Upright Rover in its single-core-set configuration."""

from . import RangeVehicle


class UprightRoverCore(RangeVehicle):
    """The lookout faces ahead when both drive shafts run in reverse."""

    track_width = 0.128
    ratio = -1


MODEL = UprightRoverCore.model("Upright Rover, one core set", "upright-rover-core")
DESCRIPTION = "Approach a tall target in up to four short moves, checking range before each"
INPUTS = UprightRoverCore.range_inputs(800, 620, 440, 250)


def example(robot):
    """Face a tall target on a level floor. Stop on a close echo or no echo."""
    for _ in range(4):
        distance = robot.distance_mm()
        robot.log(distance)
        if distance == 2550:
            robot.show("No echo")
            break
        if distance <= 250:
            robot.show("Object ahead")
            break
        robot.move(0.35, speed=15)
