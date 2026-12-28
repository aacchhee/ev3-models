"""A wide fixed scoop moved by the two drive wheels."""

from . import RangeVehicle


class PassiveScoop(RangeVehicle):
    """The high ultrasonic sensor sees tall obstacles. Check small cargo by eye."""

    track_width = 0.168


MODEL = PassiveScoop.model("Passive Scoop", "passive-scoop")
DESCRIPTION = "Advance the fixed scoop once, using range for tall obstacles only"
INPUTS = PassiveScoop.range_inputs(600)


def example(robot):
    """Mark a clear route for small loose cargo and face a tall target beyond it."""
    distance = robot.distance_mm()
    robot.log(distance)
    if distance == 2550:
        robot.show("No echo")
    elif distance <= 300:
        robot.show("Tall obstacle")
    else:
        robot.drive_straight(0.08, speed=12)
