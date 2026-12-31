"""Twin geared forelegs above a direct drive."""

from ev3libs.devices import DEVICE_TYPES
from model_base import Model
from robot import command

from . import RangeVehicle


class GearedMantis(RangeVehicle):
    roles = {"left": "C", "right": "B", "arms": "A", "ultrasonic": "4"}
    track_width = 0.120

    def compile_with_ports(self):
        image, ports = super().compile_with_ports()
        motor = getattr(self, "connections", {}).get(self.roles["arms"], self.roles["arms"])
        if motor in ports.devices:
            ports.devices[motor] = DEVICE_TYPES["medium"]
        return image, ports

    @command
    def snap(self):
        """Make one brief, empty practice stroke from the illustrated home pose."""
        self.motor(self.roles["arms"], seconds=0.07, speed=-4)
        self.wait(0.3)
        self.motor(self.roles["arms"], seconds=0.07, speed=4)


MODEL = Model(45544, "Geared Mantis", GearedMantis, "geared-mantis",
              {"A": "medium", "B": "large", "C": "large", "4": "ultrasonic"},
              roles=GearedMantis.roles)
DESCRIPTION = "Hold a card at eye level to trigger one small practice snap."
INPUTS = GearedMantis.range_inputs(150)


def example(robot):
    """Use the high sensor to signal a snap, with the wheels stopped."""
    gap = robot.distance_mm()
    if gap >= 50 and gap <= 180:
        robot.snap()
