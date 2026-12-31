"""Match the relay course to the EV3 carried with its inputs at the rear."""

from . import CoreVehicle
from examples.fllcasts import relay as example


class RelayRover(CoreVehicle):
    roles = {**CoreVehicle.roles, "touch": "1", "color": "3", "ultrasonic": "4"}
    track_width = 0.168


MODEL = RelayRover.model("Relay Rover", "relay-rover")
DESCRIPTION = "Follow a stripe to a waiting runner and require the flag signal"
MAX_ITERATIONS = 32
INPUTS = {
    1: (16, (100, 0)),
    3: (29, (45, 44, 41, 46, 49, 45)),
    4: (30, (225, 223, 214, 205, 196, 187, 178, 177, 177, 237, 236, 237)),
}
