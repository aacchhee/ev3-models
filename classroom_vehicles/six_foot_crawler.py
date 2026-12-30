"""Two geared pairs of moving feet and a fixed sole on each side."""

from ev3libs.devices import DEVICE_TYPES
from model_base import Mechanism, Model
from robot import command


class SixFootCrawler(Mechanism):
    roles = {"left": "C", "right": "B", "ultrasonic": "4"}

    @command
    def forward(self):
        """Shuffle towards the eyes. The outer gears reverse shaft direction."""
        self.motors(self.roles["left"], self.roles["right"],
                    seconds=0.8, first_speed=-15, second_speed=-15)

    @command
    def turn_right(self):
        """Advance only the left pair of feet for a short turn."""
        self.motor(self.roles["left"], seconds=0.8, speed=-15)


MODEL = Model(45544, "Six-foot Crawler", SixFootCrawler, "six-foot-crawler",
              {"B": "large", "C": "large", "4": "ultrasonic"}, roles=SixFootCrawler.roles)
DESCRIPTION = "Shuffle towards the head or turn with just the left pair of feet."
INPUTS = {4: (DEVICE_TYPES["ultrasonic"][0], (120,))}


def example(robot):
    """Face a broad card and make one short movement."""
    gap = robot.distance_mm()
    if gap > 160 and gap < 2550:
        robot.forward()
    elif gap > 0 and gap <= 160:
        robot.turn_right()
