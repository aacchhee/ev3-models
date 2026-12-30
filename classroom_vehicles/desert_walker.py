"""A four-legged camel with one driven axle and two rolling soles."""

from ev3libs.devices import DEVICE_TYPES
from model_base import Mechanism, Model
from robot import command


class DesertWalker(Mechanism):
    roles = {"left": "C", "right": "B", "ultrasonic": "4"}

    @command
    def forward(self):
        """Walk towards the head with both motors helping the same shaft."""
        self.motors(self.roles["left"], self.roles["right"],
                    seconds=0.8, first_speed=12, second_speed=12)


MODEL = Model(45544, "Desert Walker", DesertWalker, "desert-walker",
              {"B": "large", "C": "large", "4": "ultrasonic"}, roles=DesertWalker.roles)
DESCRIPTION = "Walk on alternating pairs of legs towards the ultrasonic eyes."
INPUTS = {4: (DEVICE_TYPES["ultrasonic"][0], (320,))}


def example(robot):
    """Take a short walk only when there is room ahead."""
    gap = robot.distance_mm()
    if gap > 180 and gap < 2550:
        robot.forward()
