"""Profiles for classroom vehicles built from one Education Core Set 45544."""

from importlib import import_module
from pkgutil import iter_modules

from ev3libs.devices import DEVICE_TYPES

from model_base import Model
from vehicle import TwoWheelVehicle


class CoreVehicle(TwoWheelVehicle):
    """Direct drive on 56 mm tyres with two EV3 large motors."""

    roles = {"left": "B", "right": "C"}
    ratio = 1

    def __init__(self):
        super().__init__(self.roles["left"] + self.roles["right"],
                         wheel_diameter=0.056, track_width=self.track_width)

    def _path(self, *, degrees, speed, turn=0):
        self._drive_wheels(degrees=degrees, speed=speed, turn=turn)

    def compile_with_ports(self):
        """Declare the fitted motor size for the host's device check."""
        image, ports = super().compile_with_ports()
        for logical in (self.roles["left"], self.roles["right"]):
            physical = getattr(self, "connections", {}).get(logical, logical)
            if physical in ports.devices:
                ports.devices[physical] = DEVICE_TYPES["large"]
        return image, ports

    @classmethod
    def model(cls, name, lesson):
        wiring = {port: "large" if role in ("left", "right") else role
                  for role, port in cls.roles.items()}
        return Model(45544, name, cls, lesson, wiring, roles=cls.roles)


class RangeVehicle(CoreVehicle):
    roles = {**CoreVehicle.roles, "ultrasonic": "4"}

    @classmethod
    def range_inputs(cls, *distances):
        """Synthetic readings for the offline example on the suggested input."""
        return {int(cls.roles["ultrasonic"]): (DEVICE_TYPES["ultrasonic"][0], distances)}


# Each module contributes one build and its example independently.
VEHICLES = tuple(import_module(f"{__name__}.{item.name}") for item in iter_modules(__path__))
VEHICLE_MODELS = {module.MODEL.lesson: module.MODEL for module in VEHICLES}
