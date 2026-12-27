"""Device checks and common commands shared by model collections."""

from dataclasses import dataclass, field

from ev3libs.devices import DEVICE_TYPES as KINDS

from robot import Robot


def travel(degrees, maximum):
    if type(degrees) is not int or not 1 <= abs(degrees) <= maximum:
        raise ValueError(f"choose nonzero whole degrees up to {maximum}")
    return abs(degrees)


class Mechanism(Robot):
    """A mechanism does not have a differential drive pair."""

    def drive(self, *args, **kwargs):
        raise ValueError("this build has no two-wheel drive")


def rock(robot, port, degrees):
    """One small excursion and return from a manually centered position."""
    robot.motor(port, degrees=degrees, speed=15)
    robot.motor(port, degrees=degrees, speed=-15)


@dataclass(frozen=True)
class Model:
    kit: int | str
    name: str
    robot: type[Robot]
    lesson: str
    wiring: dict[str, str]
    optional: str = ""
    roles: dict[str, str] = field(default_factory=dict)
    _bound_wiring: bool = field(default=False, repr=False, compare=False)

    def configure(self, **settings):
        """Make a lesson class bound to this build and its logical wiring."""
        from profiles import configure
        return configure(self, **settings)

    def ports(self):
        return "  ".join(f"{p} {role}" + ("*" if p in self.optional else "")
                         for p, role in self.wiring.items())

    def mismatches(self, connected):
        """Report missing or wrong devices. Ignore unused ports and absent add-ons."""
        errors = []
        for port, role in self.wiring.items():
            kind = connected.get(port, 126)
            if kind == 126 and port in self.optional:
                continue
            if kind not in KINDS[role]:
                errors.append(f"{port} expects {role}")
        return errors


BASE = {"B": "large", "C": "large"}
