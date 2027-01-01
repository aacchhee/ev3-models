"""EV3Lessons builds. NXT chassis use an EV3 brick, motors and compatible inputs."""

from dataclasses import dataclass, replace

from guidance import ClassroomBase, Inputs, _integer, _predicate, _value, check_wiring
from logic import Assign, Block, Compare, Expr, Logic, Marker, Test
from examples.checked_motors import CheckedMotors
from methods import wheel_method
from model_base import BASE, Mechanism, Model, rock, travel
from motion import STEP_TIMEOUT_MS, Drive
from robot import Robot, _PORTS, _Zero, command, brick_method
from sensors import REFLECTION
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


@dataclass(frozen=True, kw_only=True)
class Cor3Wiring:
    """Seen from behind the brick, left is the button side and right the colour side."""

    left_motor: str = "B"
    right_motor: str = "C"
    tool_motor: str = "A"
    bumper: int = 1
    floor_sensor: int = 4

    def __post_init__(self):
        check_wiring({"touch": (self.bumper,), "color": (self.floor_sensor,)},
                     (self.left_motor, self.right_motor, self.tool_motor))

    def devices(self):
        return {self.tool_motor: "medium", self.left_motor: "large", self.right_motor: "large",
                str(self.bumper): "touch", str(self.floor_sensor): "color"}

    def ports(self):
        """Pass this map to robot_for("cor3", ports=...)."""
        return dict(zip(COR3_WIRING.devices(), self.devices()))


COR3_WIRING = Cor3Wiring()


class Cor3(CheckedMotors, Robot):
    """Direct wheel drive. All three passive tools share the geared 1:1 output."""

    _motor_families = tuple((port, family) for port, family in COR3_WIRING.devices().items()
                            if port in "ABCD")

    def __init__(self):
        self.layout = COR3_WIRING
        super().__init__(self.layout.left_motor + self.layout.right_motor)

    @command
    def attachment(self, degrees=15):
        """Lower an empty tool from the guide's 34° setup and return by the same travel."""
        if type(degrees) is not int or not 1 <= degrees <= 15:
            raise ValueError("choose a downward excursion from 1 to 15 degrees")
        shaft = self.layout.tool_motor
        # The EV3 stops each relative stroke before starting the next. The
        # library aborts the sequence on a stalled or disconnected motor.
        self.motor(shaft, degrees=degrees, speed=10)
        self.motor(shaft, degrees=degrees, speed=-10)

    @command
    def dip(self):
        self.attachment()

    @command
    def check_motors(self):
        """Read all encoders before requesting any movement."""
        self.reset_motor_angle(self.layout.tool_motor)
        self.reset_motor_angle(self.layout.left_motor)
        self.reset_motor_angle(self.layout.right_motor)

    @wheel_method
    def test_cycle(self, *, bumper=COR3_WIRING.bumper, floor=COR3_WIRING.floor_sensor):
        if self.button(2):
            self.check_motors()
            if not self.pressed(bumper):
                light = self.reflection(floor)
                self.log(light)
                self.drive(degrees=30, speed=15)
                if not self.pressed(bumper):
                    self.dip()
                    self.drive(degrees=30, speed=-15)
                else:
                    self.show("Bumper pressed")
            else:
                self.show("Bumper pressed")
        else:
            self.show("Restart holding Enter")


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


@dataclass(frozen=True, kw_only=True)
class CompactWiring:
    """Assign the entire chassis at setup. Pass ports() to robot_for."""

    left_motor: str = "B"
    right_motor: str = "C"
    tool_motor: str = "A"
    gyro: int | None = 2

    def __post_init__(self):
        check_wiring({"gyro": () if self.gyro is None else (self.gyro,)},
                     [self.left_motor, self.right_motor, self.tool_motor])

    def ports(self):
        return {COMPACT.left_motor: self.left_motor, COMPACT.right_motor: self.right_motor,
                COMPACT.tool_motor: self.tool_motor, COMPACT.gyro: self.gyro}


COMPACT = CompactWiring()


class CompactBot(Robot):
    wiring = COMPACT

    def __init__(self, motors=COMPACT.left_motor + COMPACT.right_motor):
        super().__init__(motors)
        self.wiring = CompactWiring(left_motor=motors[0], right_motor=motors[1],
                                    tool_motor=self.wiring.tool_motor, gyro=self.wiring.gyro)

    @command
    def try_attachment(self):
        rock(self, self.wiring.tool_motor, 20)

    @command
    def attachment(self, degrees=20):
        self.motor(self.wiring.tool_motor, degrees=travel(degrees, 90), speed=15 if degrees > 0 else -15)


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


@dataclass(frozen=True, kw_only=True)
class TorqueWiring:
    """Assign the entire chassis at setup. Pass ports() to robot_for."""

    left_motor: str = "B"
    right_motor: str = "C"
    lift_motor: str = "A"
    left_edge: int = 3
    right_edge: int = 1
    range_sensor: int = 4

    def __post_init__(self):
        check_wiring({"color": (self.left_edge, self.right_edge), "ultrasonic": (self.range_sensor,)},
                     [self.left_motor, self.right_motor, self.lift_motor])

    def ports(self):
        return {TORQUE.left_motor: self.left_motor, TORQUE.right_motor: self.right_motor,
                TORQUE.lift_motor: self.lift_motor, TORQUE.left_edge: self.left_edge,
                TORQUE.right_edge: self.right_edge, TORQUE.range_sensor: self.range_sensor}


TORQUE = TorqueWiring()


class TripleTorque(Robot):
    wiring = TORQUE

    def __init__(self, motors=None):
        configured = self.wiring.left_motor + self.wiring.right_motor
        super().__init__(configured if motors is None else motors)
        if motors is not None and motors != configured:
            self.wiring = replace(self.wiring, left_motor=motors[0], right_motor=motors[1])

    # The motors are inverted. One external 12:36 mesh restores forward travel.
    ratio = 3

    @_value
    def left_border_light(self):
        """Read the configured left downward color sensor."""
        return Expr("reflection", self._sensor_port("reflection", self.wiring.left_edge, None) - 1)

    @_value
    def right_border_light(self):
        """Read the configured right downward color sensor."""
        return Expr("reflection", self._sensor_port("reflection", self.wiring.right_edge, None) - 1)

    @_value
    def front_distance_mm(self):
        """Read the configured ultrasonic sensor in millimeters."""
        return Expr("distance_mm", self._sensor_port("distance_mm", self.wiring.range_sensor, None) - 1)

    @_predicate
    def at_edge(self, level=60):
        """Test the configured border sensors at a fixed reflection level (0–100)."""
        level = _integer(level, 0, 100, "reflection threshold")
        return Logic("or", tuple(
            Test(REFLECTION, self._sensor_port("reflection", pin, None) - 1, ">=", level)
            for pin in (self.wiring.left_edge, self.wiring.right_edge)))

    @brick_method(max_iterations=31)
    def mission(self):
        # Arm from the centre button only. Allow time to take hands away.
        running = 0
        ticks = 0
        while running == 0 and ticks < 25:
            ticks += 1
            if self.button(2):
                running = 1
                self.wait(1)
            else:
                self.wait(0.2)
        last = 0
        steps = 0
        while running == 1 and steps < 30:
            steps += 1
            self.wait(0.1)
            # Read the floor first. A bad echo must never suppress escape.
            if self.left_border_light() >= 60 or self.right_border_light() >= 60:
                running = 2
            else:
                mm = self.front_distance_mm()
                if mm < 44 or mm >= 2550:
                    running = 0
                elif mm > 240 or (last == 0 and mm < 90):
                    running = 0
                elif last > 0 and (mm >= last or last - mm > 17):
                    # Lost target, frozen reading, slip or obstruction.
                    running = 0
                elif mm > 67:
                    last = mm
                    self.close_gap()
                elif mm > 51:
                    last = mm
                    self.creep()
                else:
                    # Confirm the overlap with the wheels stopped.
                    self.wait(0.1)
                    if self.left_border_light() >= 60 or self.right_border_light() >= 60:
                        running = 2
                    else:
                        check = self.front_distance_mm()
                        if check >= 44 and check <= 51 and abs(mm - check) <= 2:
                            running = 3
                        else:
                            running = 0
        # The last permitted move can still reach the white strip.
        if running == 1:
            self.wait(0.1)
            if self.left_border_light() >= 60 or self.right_border_light() >= 60:
                running = 2
        if running == 3:
            self.motor("A", degrees=5, speed=15)
            if self.left_border_light() >= 60 or self.right_border_light() >= 60:
                self.motor("A", degrees=5, speed=-15)
            else:
                self.motor("A", degrees=5, speed=15)
                self.wait(0.15)
                self.motor("A", degrees=10, speed=-15)
        # Lower before reversing. Three short moves free the tool.
        # Keep checking the floor until all eyes see dark or the limit is hit.
        if running == 2 or running == 3:
            backs = 0
            floor = 100
            while backs < 11 and (backs < 3 or floor >= 40):
                backs += 1
                self.retreat()
                self.wait(0.1)
                left_light = self.left_border_light()
                right_light = self.right_border_light()
                floor = max(left_light, right_light)
            if floor >= 40:
                self.led("red")
                self.wait(2)

    @command
    def close_gap(self):
        self._drive_wheels(degrees=60, speed=15)

    @command
    def creep(self):
        self._drive_wheels(degrees=24, speed=12)

    @command
    def retreat(self):
        self._drive_wheels(degrees=84, speed=-12)

    @command
    def advance_step(self):
        self._drive_wheels(degrees=30, speed=15)

    @command
    def quarter_wheel(self):
        # One 12:36 mesh reverses the output and divides travel by three.
        self._drive_wheels(degrees=270, speed=15)

    @command
    def try_flipper(self):
        rock(self, self.wiring.lift_motor, 10)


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


STANDARD_SUGO = SumoWiring(left_motor="B", right_motor="C", edge_sensor=3,
                           second_edge=1, ultrasonic=4, flag_motor="D")


class _SumoDrive(Robot):
    def __init__(self):
        super().__init__(self.wiring.left_motor + self.wiring.right_motor)

    @command
    def retreat(self):
        self._drive_wheels(degrees=60, speed=-15)


class _FlagZero(_Zero):
    """Software zero established by the explicit upright command."""


class _FlagMove(Drive):
    """Motor movement preceded by the flag's encoder limits."""


class _SumoFlag:
    _flag_min = -80
    _flag_max = 30

    def _record(self, action):
        if isinstance(action, (Drive, _Zero)) and not isinstance(action, (_FlagMove, _FlagZero)):
            ports = action.ports if isinstance(action, Drive) else (action.port,)
            if self._encoder_port(self.wiring.flag_motor) in ports:
                raise ValueError("use zero_flag() and move_flag() for the flag motor")
        super()._record(action)

    @command
    def zero_flag(self):
        """Record the current position as upright at the start of the lesson."""
        if self._actions:
            raise ValueError("put zero_flag() first, with the flag upright by hand")
        self._record(_FlagZero(self._encoder_port(self.wiring.flag_motor)))

    @command
    def motor_to(self, port, angle, *, speed=15, tolerance=3):
        """Move another motor to a position relative to its software zero."""
        if port == self.wiring.flag_motor:
            raise ValueError("use zero_flag() and move_flag() for the flag motor")
        super().motor_to(port, angle, speed=speed, tolerance=tolerance)

    @command
    def move_flag(self, degrees=15):
        """Move by signed degrees, staying between −80° and +30° from upright."""
        amount = travel(degrees, self._flag_max - self._flag_min)
        if not self._actions or not isinstance(self._actions[0], _FlagZero):
            raise ValueError("put zero_flag() first, with the flag upright by hand")
        self._check_flag_position(max(self._flag_min, self._flag_min - degrees),
                                  min(self._flag_max, self._flag_max - degrees))
        self._record(_FlagMove(15 if degrees > 0 else -15, STEP_TIMEOUT_MS,
                               (_PORTS[self.wiring.flag_motor],), degrees=amount))
        self._check_flag_position(self._flag_min, self._flag_max)

    def _check_flag_position(self, lower, upper):
        reading = self._motor_angle(self.wiring.flag_motor)
        position = Expr("var", "flag.position")
        self._record(Assign(position.value, reading, "Read flag angle from upright"))
        out_of_range = Logic("or", (Compare(position, "<", Expr("int", lower)),
                                    Compare(position, ">", Expr("int", upper))))
        start = len(self._actions) + 1
        self._record(Block("if", "if flag travel is outside −80° to +30°", out_of_range))
        self._record(Assign("goal.result", Expr("int", 0), "Flag travel outside limits"))
        self._require_target()
        self._record(Marker("end", start))


def sumo_class(layout, *, standard=False):
    """Bind the setup layout to lesson methods for the selected chassis."""
    if not isinstance(layout, SumoWiring):
        raise TypeError("use SumoWiring for Simple SuGO")

    bases = (_SumoDrive,) if layout.flag_motor is None else (_SumoFlag, _SumoDrive)

    class SimpleSuGo(*bases):
        wiring = layout

        if standard:
            @_value
            def left_border_light(self):
                """Read the configured primary downward color sensor."""
                return Expr("reflection", self._sensor_port("reflection", self.wiring.edge_sensor, None) - 1)

            if layout.second_edge is None:
                @_predicate
                def at_edge(self, level=60):
                    """Test the configured border sensors at a fixed reflection level (0–100)."""
                    level = _integer(level, 0, 100, "reflection threshold")
                    pin = self._sensor_port("reflection", self.wiring.edge_sensor, None)
                    return Test(REFLECTION, pin - 1, ">=", level)

                @brick_method
                def mission(self):
                    light = self.left_border_light()
                    self.log(light)
                    if light >= 60:
                        self.retreat()
                    else:
                        self.show("Inside ring")
            else:
                @_value
                def right_border_light(self):
                    """Read the configured second downward color sensor."""
                    return Expr("reflection", self._sensor_port("reflection", self.wiring.second_edge, None) - 1)

                @_predicate
                def at_edge(self, level=60):
                    """Test the configured border sensors at a fixed reflection level (0–100)."""
                    level = _integer(level, 0, 100, "reflection threshold")
                    return Logic("or", tuple(
                        Test(REFLECTION, self._sensor_port("reflection", pin, None) - 1, ">=", level)
                        for pin in (self.wiring.edge_sensor, self.wiring.second_edge)))

                @brick_method
                def mission(self):
                    left = self.left_border_light()
                    right = self.right_border_light()
                    self.log(left, right)
                    if max(left, right) >= 60:
                        self.retreat()
                    else:
                        self.show("Inside ring")
        elif layout.second_edge is None:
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

    return SimpleSuGo


SimpleSuGo = sumo_class(ORIGINAL_SUGO)
SimpleSuGoStandard = sumo_class(STANDARD_SUGO, standard=True)
SimpleSuGoStandard.__name__ = "SimpleSuGoStandard"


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


class FlipperSumoCore(TwoWheelVehicle):
    """One 56 mm wheel per side and two equal bevel gears."""

    def __init__(self):
        super().__init__("BC", wheel_diameter=.056, track_width=.136)


class FlipperSumo(Robot):
    flipper_motor = "A"

    @command
    def try_flipper(self):
        """Lift from the lowered position and return through the bevel reduction."""
        self.motor(self.flipper_motor, degrees=25, speed=-15)
        self.motor(self.flipper_motor, degrees=25, speed=15)


@dataclass(frozen=True, kw_only=True)
class QuadcopterWiring:
    """Virtual channels for the desk exercise. Keep the display model unplugged."""

    front: str = "A"
    rear: str = "B"
    left: str = "C"
    right: str = "D"
    gyro: int | None = 2

    def __post_init__(self):
        inputs = () if self.gyro is None else (self.gyro,)
        check_wiring({"gyro": inputs}, self.channels())

    def channels(self):
        return self.front, self.rear, self.left, self.right

    def ports(self):
        """Pass as ports=... to robot_for. The log always uses front, rear, left, right."""
        return {**dict(zip(QUADCOPTER.channels(), self.channels())), QUADCOPTER.gyro: self.gyro}

    def devices(self):
        devices = dict.fromkeys(self.channels(), "large")
        if self.gyro is not None:
            devices[str(self.gyro)] = "gyro"
        return devices


QUADCOPTER = QuadcopterWiring()


class Quadcopter(Mechanism):
    """Unpowered model. Only simulated channel requests are logged."""

    def stop_all(self):
        raise ValueError("the quadcopter lesson leaves every output idle")

    def motor(self, *args, **kwargs):
        raise ValueError("the quadcopter lesson only logs requests")


class Wytch3(Robot):
    """Positive power drives the broom end first by calculation. The witch and the infrared
    sensor face the other way, so C is on her left and forward power is negative.
    """

    ratio = -1

    def __init__(self):
        super().__init__("CB")

    @command
    def twirl(self):
        self._drive_wheels(0.25, speed=15, turn=200)

    @command
    def ride(self):
        self._drive_wheels(0.2, speed=15)

    @command
    def sweep(self):
        """Turn the broom blades a quarter turn."""
        self.motor("A", degrees=90, speed=20)


class Seesaw(CheckedMotors, Mechanism):
    """Start both links at 16° below the beam, with 19 ±1 mm landing platforms."""

    screen_motor = "B"
    far_motor = "C"
    _motor_families = ((screen_motor, "large"), (far_motor, "large"))

    @command
    def rock_once(self):
        for port in (self.screen_motor, self.far_motor):
            self.motor(port, degrees=32, speed=10)
            self.wait(0.2)
            self.motor(port, degrees=32, speed=-10)
            self.wait(0.4)


class Porter(CheckedMotors, Mechanism):
    """Page 16 roller pair above its shaft at rest. Positive A lowers the left pad."""

    _coupled_motion = True
    steering_motor = "A"
    crank_motor = "D"
    _motor_families = ((steering_motor, "medium"), (crank_motor, "large"))

    # Internal calculated travel for the beacon program. Public crank
    # exercises use the fixed step, never timed or differential drive.
    unavailable = ("drive",)

    @command
    def drive(self, *, degrees, speed=-20, turn=0):
        if speed != -20 or turn != 0:
            raise ValueError("Porter has a single crank drive")
        self.motor(self.crank_motor, degrees=degrees, speed=-20)

    @command
    def step(self):
        """One sixth of a revolution. Monitor the beacon during the pulse."""
        self.motor(self.crank_motor, degrees=60, speed=-20)

    @command
    def turn_roller(self, direction=1):
        """Move between neutral and one side. Use the opposite sign to return."""
        if type(direction) is not int or direction not in (-1, 1):
            raise ValueError("choose -1 or 1")
        self.motor(self.steering_motor, degrees=87, speed=20 * direction)

    @command
    def steer_barrow(self):
        """One isolated steering check with the cart supported."""
        self.turn_roller(1)
        self.turn_roller(-1)


class ImPossibleToo(CheckedMotors, Mechanism):
    """From square soles, move through +15°, −15° and back using the 3:1 drive."""

    feet_motor = "A"
    _motor_families = ((feet_motor, "medium"),)

    @command
    def advance_crank(self):
        for degrees in (45, -90, 45):
            self.motor(self.feet_motor, degrees=abs(degrees), speed=10 if degrees > 0 else -10)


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


def _rover(name, robot, lesson, optional, *, dual_color=False, color_role="right_color"):
    port_one_role, port_one_type = ("left_color", "color") if dual_color else ("touch", "touch")
    home = robot is Enterprise
    distance = "infrared" if home else "ultrasonic"
    layout = {
        "tool_motor": ("A", "medium"),
        "left_motor": ("B", "large"),
        "right_motor": ("C", "large"),
        port_one_role: ("1", port_one_type),
        "gyro": ("2", "gyro"),
        color_role: ("3", "color"),
        distance: ("4", distance),
    }
    kit = 31313 if home else 45544
    if dual_color:
        kit = f"{kit} + 95650"
    return Model(kit, name, robot, lesson, dict(layout.values()), optional,
                 roles={role: socket for role, (socket, _) in layout.items()})


MODULAR = {
    "enterprise": _rover("Enterprise", Enterprise, "enterprise", "A1234"),
    "discovery": _rover("Discovery", Discovery, "discovery", "A1234"),
}


def _configurations(model):
    """Keep the two sensor configurations distinct from the bare robot."""
    yield _rover(model.name + " range", model.robot, model.lesson + "-range", "A123")
    yield _rover(model.name + " dual", model.robot, model.lesson + "-dual", "A24", dual_color=True)


# EV3 large motors do not fit the mounts of these NXT chassis, so the NXT motors stay.
NXT = {"B": "motor", "C": "motor"}


# The key is also the offline example name. NXT+EV3 means a conversion, never an NXT target.
def _builds():
    yield from MODULAR.values()
    tool = {"A": "medium", **BASE}
    yield _rover("DroidBot 2.0", DroidBot2, "droidbot-2", "A24", dual_color=True)
    yield Model(45544, "COR3", Cor3, "cor3", COR3_WIRING.devices())
    yield Model(31313, "DroidBot Jr", DroidBotJr, "droidbot-jr",
                {**tool, "1": "touch", "3": "color", "4": "infrared"}, "A13")
    yield Model(31313, "HOMI3", Homi3, "homi3", {**tool, "1": "color"}, "A")
    yield _rover("Endeavour", Endeavour, "endeavour", "A23", color_role="center_color")
    yield Model(31313, "Driving Bas3", DrivingBas3, "driving-bas3", tool)
    yield Model("45544 + 1 large motor", "Compact Bot", CompactBot, "compact-bot",
                {COMPACT.tool_motor: "large", COMPACT.left_motor: "large", COMPACT.right_motor: "large",
                 str(COMPACT.gyro): "gyro"}, str(COMPACT.gyro))

    yield Model("NXT+EV3", "Cyberbot", Cyberbot, "cyberbot",
                {**NXT, "A": "motor", "1": "touch", "3": "color", "4": "ultrasonic"}, "A34")
    bumpers = {**BASE, "1": "touch", "2": "touch"}
    yield Model("NXT+EV3", "NXT Rov3r", NxtRov3r, "nxt-rov3r", {**bumpers, "A": "large"}, "A")
    yield Model("NXT+EV3", "NXTBot", NxtBot, "nxtbot", {**bumpers, **NXT, "3": "color"}, "3")
    yield Model("NXT+EV3", "NXT Driving Base", NxtDrivingBase, "nxt-driving-base", NXT)
    yield Model("NXT+EV3", "NXT Camp Bot", NxtCampBot, "nxt-camp-bot", NXT)
    yield Model("NXT+EV3", "DomaBot", DomaBot, "domabot", {**BASE, "1": "touch"})

    yield Model("45544 + 1 large motor + 1 colour sensor", "Triple Torque Battlebot", TripleTorque, "triple-torque",
                {TORQUE.lift_motor: "large", TORQUE.left_motor: "large", TORQUE.right_motor: "large",
                 str(TORQUE.left_edge): "color", str(TORQUE.right_edge): "color",
                 str(TORQUE.range_sensor): "ultrasonic"})
    yield Model("EV3", "Simple SuGo Bot", SimpleSuGo, "simple-sugo",
                ORIGINAL_SUGO.devices())
    yield Model(45544, "Simple SuGO with standard parts", SimpleSuGoStandard,
                "simple-sugo-standard", STANDARD_SUGO.devices(),
                STANDARD_SUGO.flag_motor + str(STANDARD_SUGO.second_edge))
    yield Model("EV3", "SamBot", SamBot, "sambot", {**BASE, "2": "ultrasonic", "4": "ultrasonic"})
    yield Model("NXT+EV3", "4WD Sumo Bot", FourWheelSumo, "four-wheel-sumo",
                {**NXT, "3": "color", "4": "ultrasonic"})
    yield Model(45544, "Flipper Sumo Core", FlipperSumoCore, "flipper-sumo-core",
                {**tool, "3": "color", "4": "ultrasonic"},
                roles=dict(flipper_motor="A", left_motor="B", right_motor="C",
                           edge_sensor="3", ultrasonic="4"))
    yield Model(31313, "Flipper SumoBot", FlipperSumo, "flipper-sumo",
                {**tool, "3": "color", "4": "infrared"},
                roles=dict(flipper_motor=FlipperSumo.flipper_motor, left_motor="B", right_motor="C",
                           edge_sensor="3", infrared="4"))

    yield Model("2 × 45544", "Quadcopter", Quadcopter, "quadcopter",
                QUADCOPTER.devices(), str(QUADCOPTER.gyro))
    yield Model(31313, "Wytch3", Wytch3, "wytch3", {**tool, "4": "infrared"}, "A")
    yield Model("45544 + 45560", "Seesaw", Seesaw, "seesaw", BASE)
    yield Model(31313, "Porter Robot", Porter, "porter", {"A": "medium", "D": "large", "4": "infrared"})
    yield Model("EV3", "I'm Possible Too", ImPossibleToo, "im-possible-too", {"A": "medium", "4": "infrared"}, "4")
    yield Model(31313, "Roost3r", Roost3r, "roost3r", {"B": "large", "4": "infrared"})
    yield Model(31313, "East3r Bunny", East3rBunny, "east3r-bunny", tool)


COMMUNITY_MODELS = {model.lesson: model for model in _builds()}
COMMUNITY_PROFILES = COMMUNITY_MODELS.copy()
for base in MODULAR.values():
    COMMUNITY_PROFILES.update((profile.lesson, profile) for profile in _configurations(base))
