"""A raised-load cart supported by front rollers when it dips."""

from . import CoreVehicle


class RaisedLoadCart(CoreVehicle):
    """Hard braking can tip the cart onto its front rollers."""

    track_width = 0.120


MODEL = RaisedLoadCart.model("Raised-load Cart", "raised-load-cart")
DESCRIPTION = "Roll slowly on level ground. Hard braking can tip the cart onto its front rollers."
INPUTS = None


def example(robot):
    """Make one slow, short run on level ground with the load secured."""
    robot.drive_straight(0.10, speed=10)
