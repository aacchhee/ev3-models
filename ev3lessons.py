"""EV3Lessons builds. NXT chassis use an EV3 brick, motors and compatible inputs."""

from dataclasses import dataclass

from guidance import ClassroomBase, Inputs, _value, check_wiring
from model_base import BASE, Mechanism, Model, rock, travel
from robot import Robot, command, brick_method
from vehicle import TwoWheelVehicle


class _ModularBase(TwoWheelVehicle):
    """EV3Lessons chassis. Supply measured geometry only for distance and arc commands."""

    tool_motor = "A"

    def __init__(self, *, wheel_diameter=None, track_width=None):
        super().__init__("BC", wheel_diameter=wheel_diameter, track_width=track_width)

    @command
    def tool(self, degrees):
        """Move the optional front motor by signed motor degrees."""
        self.motor(self.tool_motor, degrees=travel(degrees, 180), speed=15 if degrees > 0 else -15)


class _StripeReadings:
    @_value
    def left_reflection(self):
        """Read the downward color sensor at the left edge of the stripe."""
        return self._colors()[0]

    @_value
    def right_reflection(self):
        """Read the downward color sensor at the right edge of the stripe."""
        return self._colors()[1]


class Enterprise(_StripeReadings, ClassroomBase, _ModularBase):
    """EV3Lessons Home build. Proximity is a relative infrared reading."""

    range_sensor = "infrared"


class Discovery(_StripeReadings, ClassroomBase, _ModularBase):
    """EV3Lessons Education build. Ultrasonic distance is measured in mm."""

    range_sensor = "ultrasonic"


class DroidBot2(_StripeReadings, Inputs, _ModularBase):
    """Use both downward color sensors, with an optional attachment motor."""

    sensors = {"color": (1, 3), "gyro": (2,), "ultrasonic": (4,)}


class Cor3(Robot):
    @command
    def dip(self):
        rock(self, "A", 25)


class DroidBotJr(_ModularBase):
    """Home version with one color sensor. The infrared sensor on 4 looks backwards."""


class Homi3(_ModularBase):
    """The build guide puts the downward color sensor on 1."""


class Endeavour(_ModularBase):
    """Use the front touch sensor and ultrasonic module together."""


class DrivingBas3(_ModularBase):
    @command
    def try_fork(self):
        rock(self, "A", 35)


class CompactBot(Robot):
    @command
    def try_attachment(self):
        rock(self, "A", 20)


class Cyberbot(Robot):
    @command
    def back_away(self):
        self._drive_wheels(degrees=60, speed=-15)


class NxtRov3r(Robot):
    @command
    def clear_bumper(self):
        self._drive_wheels(degrees=45, speed=-15)


class NxtBot(Robot):
    """One touch sensor in front on 1 and one at the back on 2. Drive away from the end that was hit."""

    @command
    def back_out(self):
        self._drive_wheels(0.2, speed=-15, turn=70)

    @command
    def pull_away(self):
        self._drive_wheels(0.2, speed=15, turn=70)


class NxtDrivingBase(TwoWheelVehicle):
    """Use measured geometry for an NXT chassis with an EV3 brick."""


class NxtCampBot(Robot):
    @command
    def nudge(self):
        self._drive_wheels(degrees=60, speed=15)


class DomaBot(Robot):
    @command
    def reverse(self):
        self.led("orange")
        self._drive_wheels(0.3, speed=-15)
        self.led("off")


class TripleTorque(Robot):
    ratio = -3

    @command
    def quarter_wheel(self):
        # One 12:36 mesh reverses the output and divides travel by three.
        self._drive_wheels(degrees=270, speed=15)

    @command
    def try_flipper(self):
        rock(self, "A", 20)


@dataclass(frozen=True, kw_only=True)
class SumoWiring:
    """Set physical sockets once, before compiling an edge or distance lesson."""

    left_motor: str
    right_motor: str
    edge_sensor: int
    second_edge: int | None = None
    ultrasonic: int | None = None
    flag_motor: str | None = None

    def __post_init__(self):
        edges = (self.edge_sensor,) if self.second_edge is None else (self.edge_sensor, self.second_edge)
        ranges = () if self.ultrasonic is None else (self.ultrasonic,)
        motors = [self.left_motor, self.right_motor]
        if self.flag_motor is not None:
            motors.append(self.flag_motor)
        check_wiring({"color": edges, "ultrasonic": ranges}, motors)

    def devices(self):
        devices = {self.left_motor: "large", self.right_motor: "large", str(self.edge_sensor): "color"}
        if self.second_edge is not None:
            devices[str(self.second_edge)] = "color"
        if self.ultrasonic is not None:
            devices[str(self.ultrasonic)] = "ultrasonic"
        if self.flag_motor is not None:
            devices[self.flag_motor] = "medium"
        return devices


ORIGINAL_SUGO = SumoWiring(left_motor="A", right_motor="D", edge_sensor=1, second_edge=4)


class _SumoDrive(Robot):
    def __init__(self):
        super().__init__(self.wiring.left_motor + self.wiring.right_motor)

    @command
    def retreat(self):
        self._drive_wheels(degrees=60, speed=-15)


def sumo_class(layout):
    """Bind scalar defaults for the lesson compiler. No socket numbers in the actions."""
    if not isinstance(layout, SumoWiring):
        raise TypeError("use SumoWiring for Simple SuGO")

    class SimpleSuGo(_SumoDrive):
        wiring = layout

        if layout.second_edge is None:
            @brick_method
            def at_edge(self, level=60, *, edge=layout.edge_sensor):
                return self.reflection(edge) >= level

            @brick_method
            def mission(self, *, edge=layout.edge_sensor):
                light = self.reflection(edge)
                self.log(light)
                if light >= 60:
                    self.retreat()
                else:
                    self.show("Inside ring")
        else:
            @brick_method
            def at_edge(self, level=60, *, left=layout.edge_sensor, right=layout.second_edge):
                return self.reflection(left) >= level or self.reflection(right) >= level

            @brick_method
            def mission(self, *, left_edge=layout.edge_sensor, right_edge=layout.second_edge):
                left = self.reflection(left_edge)
                right = self.reflection(right_edge)
                self.log(left, right)
                if max(left, right) >= 60:
                    self.retreat()
                else:
                    self.show("Inside ring")

        if layout.flag_motor is not None:
            @command
            def move_flag(self, degrees=15):
                self.motor(self.wiring.flag_motor, degrees=travel(degrees, 90),
                           speed=15 if degrees > 0 else -15)

    return SimpleSuGo


SimpleSuGo = sumo_class(ORIGINAL_SUGO)


class SamBot(Robot):
    @command
    def face_left(self):
        self._drive_wheels(0.15, speed=15, turn=100)

    @command
    def face_right(self):
        self._drive_wheels(0.15, speed=15, turn=-100)


class FourWheelSumo(Robot):
    @command
    def retreat(self):
        self._drive_wheels(degrees=45, speed=-15)


class FlipperSumo(Robot):
    @command
    def try_flipper(self):
        rock(self, "A", 25)


class Quadcopter(Mechanism):
    """A motor mixer experiment with no physical rotor commands."""

    def motor(self, *args, **kwargs):
        raise ValueError("the quadcopter lesson only logs requests")


class Wytch3(Robot):
    @command
    def twirl(self):
        self._drive_wheels(0.25, speed=15, turn=200)


class Seesaw(Mechanism):
    """The legs reach about 10° to 65° below level, by calculation. Raise both by hand before a run.

    Positive power is meant to push a leg down, as in the author's own program.
    """

    @command
    def rock_once(self):
        rock(self, "B", 20)
        rock(self, "C", 20)


class Porter(Mechanism):
    @command
    def step(self):
        self.motor("D", degrees=90, speed=15)

    @command
    def steer_barrow(self):
        rock(self, "A", 15)


class ImPossibleToo(Mechanism):
    """The first 120 degrees each way only lean the robot over. The rest swings the lifted foot."""

    @command
    def advance_crank(self):
        rock(self, "A", 240)


class Roost3r(Mechanism):
    @command
    def advance_crank(self):
        self.motor("B", degrees=90, speed=15)


class East3rBunny(Robot):
    @command
    def twitch(self):
        rock(self, "A", 25)

    @command
    def flex(self):
        self.drive(degrees=20, speed=15)
        self.drive(degrees=20, speed=-15)


def _community(kit, robot):
    # A project convention. The two EV3Lessons assembly guides omit cable routing.
    return Model(kit, robot.__name__, robot, robot.__name__.lower(),
                 {"A": "medium", **BASE, "1": "touch", "2": "gyro",
                  "3": "color", "4": robot.range_sensor}, "A1234")


def _rover(name, robot, lesson, optional, *, dual_color=False, color_role="right_color"):
    port_one_role, port_one_type = ("left_color", "color") if dual_color else ("touch", "touch")
    layout = {
        "tool_motor": ("A", "medium"),
        "left_motor": ("B", "large"),
        "right_motor": ("C", "large"),
        port_one_role: ("1", port_one_type),
        "gyro": ("2", "gyro"),
        color_role: ("3", "color"),
        "ultrasonic": ("4", "ultrasonic"),
    }
    kit = "45544 + 95650" if dual_color else 45544
    return Model(kit, name, robot, lesson, dict(layout.values()), optional,
                 roles={role: socket for role, (socket, _) in layout.items()})


MODULAR = {
    "enterprise": _community(31313, Enterprise),
    "discovery": _rover("Discovery", Discovery, "discovery", "A1234"),
}


def _configurations(model):
    """Keep the two sensor configurations distinct from the bare robot."""
    if model.lesson == "discovery":
        yield _rover("Discovery range", Discovery, "discovery-range", "A123")
        yield _rover("Discovery dual", Discovery, "discovery-dual", "A24", dual_color=True)
        return
    yield Model(model.kit, model.name + " range", model.robot, model.lesson + "-range",
                model.wiring, "A123")
    yield Model(model.kit, model.name + " dual", model.robot, model.lesson + "-dual",
                {**model.wiring, "1": "color"}, "A24")


# EV3 large motors do not fit the mounts of these NXT chassis, so the NXT motors stay.
NXT = {"B": "motor", "C": "motor"}


# The key is also the offline example name. NXT+EV3 means a conversion, never an NXT target.
def _builds():
    yield from MODULAR.values()
    tool = {"A": "medium", **BASE}
    large_tool = {"A": "large", **BASE}
    yield _rover("DroidBot 2.0", DroidBot2, "droidbot-2", "A24", dual_color=True)
    yield Model(45544, "COR3", Cor3, "cor3", tool)
    yield Model(31313, "DroidBot Jr", DroidBotJr, "droidbot-jr",
                {**tool, "1": "touch", "3": "color", "4": "infrared"}, "A13")
    yield Model(31313, "HOMI3", Homi3, "homi3", {**tool, "1": "color"}, "A")
    yield _rover("Endeavour", Endeavour, "endeavour", "A23", color_role="center_color")
    yield Model(31313, "Driving Bas3", DrivingBas3, "driving-bas3", tool)
    yield Model(45544, "Compact Bot", CompactBot, "compact-bot", {**large_tool, "2": "gyro"}, "2")

    yield Model("NXT+EV3", "Cyberbot", Cyberbot, "cyberbot",
                {**NXT, "A": "motor", "1": "touch", "3": "color", "4": "ultrasonic"}, "A34")
    bumpers = {**BASE, "1": "touch", "2": "touch"}
    yield Model("NXT+EV3", "NXT Rov3r", NxtRov3r, "nxt-rov3r", {**bumpers, "A": "large"}, "A")
    yield Model("NXT+EV3", "NXTBot", NxtBot, "nxtbot", {**bumpers, **NXT, "3": "color"}, "3")
    yield Model("NXT+EV3", "NXT Driving Base", NxtDrivingBase, "nxt-driving-base", NXT)
    yield Model("NXT+EV3", "NXT Camp Bot", NxtCampBot, "nxt-camp-bot", NXT)
    yield Model("NXT+EV3", "DomaBot", DomaBot, "domabot", {**BASE, "1": "touch"})

    edges = {"1": "color", "3": "color"}
    yield Model(45544, "Triple Torque Battlebot", TripleTorque, "triple-torque",
                {**large_tool, **edges, "4": "ultrasonic"})
    yield Model("EV3", "Simple SuGo Bot", SimpleSuGo, "simple-sugo",
                ORIGINAL_SUGO.devices())
    yield Model("EV3", "SamBot", SamBot, "sambot", {**BASE, "2": "ultrasonic", "4": "ultrasonic"})
    yield Model("NXT+EV3", "4WD Sumo Bot", FourWheelSumo, "four-wheel-sumo",
                {**NXT, "3": "color", "4": "ultrasonic"})
    yield Model(31313, "Flipper SumoBot", FlipperSumo, "flipper-sumo",
                {**tool, "3": "color", "4": "infrared"})

    yield Model(45544, "Quadcopter", Quadcopter, "quadcopter", {p: "large" for p in "ABCD"})
    yield Model(31313, "Wytch3", Wytch3, "wytch3", {**tool, "4": "infrared"}, "A")
    yield Model("45544 + 45560", "Seesaw", Seesaw, "seesaw", BASE)
    yield Model(31313, "Porter Robot", Porter, "porter", {"A": "medium", "D": "large", "4": "infrared"})
    yield Model("EV3", "I'm Possible Too", ImPossibleToo, "im-possible-too", {"A": "medium"})
    yield Model(31313, "Roost3r", Roost3r, "roost3r", {"B": "large", "4": "infrared"})
    yield Model(31313, "East3r Bunny", East3rBunny, "east3r-bunny", tool)


COMMUNITY_MODELS = {model.lesson: model for model in _builds()}
COMMUNITY_PROFILES = COMMUNITY_MODELS.copy()
for base in MODULAR.values():
    COMMUNITY_PROFILES.update((profile.lesson, profile) for profile in _configurations(base))
