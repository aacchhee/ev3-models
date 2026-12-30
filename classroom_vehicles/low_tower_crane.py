"""Fixed tower with a counterbalanced tilting arm."""

from model_base import Mechanism, Model
from robot import command


class LowTowerCrane(Mechanism):
    roles = {"gripper": "A", "arm": "D"}

    @command
    def tilt(self):
        """Lift slightly from horizontal with both wheels fitted and return."""
        self.motor(self.roles["arm"], seconds=0.15, speed=-6)
        self.wait(0.3)
        self.motor(self.roles["arm"], seconds=0.15, speed=6)

    @command
    def open_jaw(self):
        """From the hanging position, swing the red jaw forward."""
        self.motor(self.roles["gripper"], seconds=0.24, speed=5)


MODEL = Model(45544, "Low Tower Crane", LowTowerCrane, "low-tower-crane",
              {"A": "medium", "D": "large"}, roles=LowTowerCrane.roles)
DESCRIPTION = "Start empty with both wheels on. Lift the level arm and open the jaw."
INPUTS = {}


def example(robot):
    """One empty lift from level, followed by a short opening movement."""
    robot.tilt()
    robot.open_jaw()
