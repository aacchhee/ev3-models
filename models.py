"""Reusable classes for standard and community builds using 45544 and 31313.

Command methods record bounded motor actions. Put all decisions that use
live inputs inside the student's @brick_lesson function.
"""

from contextlib import contextmanager
from types import MappingProxyType

from builders import BUILDERS
from classroom_vehicles import VEHICLE_MODELS
from ev3lessons import COMMUNITY_MODELS, COMMUNITY_PROFILES, Discovery, Enterprise
from examples.checked_motors import CheckedMotors
from fllcasts import FLL_MODELS
from logic import Assign, Block, Compare, Expr, Log, Logic, Marker
from model_base import BASE, KINDS, Mechanism, Model, travel
from motion import Drive
from robot import Robot, command
from robotsquare import BONUS_MODELS
from vehicle import TwoWheelVehicle


# Logical connections printed in the three LEGO Education manuals. Remap the
# named roles once at setup. The compiler then translates all actions and reads.
EDUCATOR = MappingProxyType(dict(left="B", right="C", lift="A", touch=1, gyro=2, color=3, ultrasonic=4))
SORTER = MappingProxyType(dict(feeder="A", conveyor="D", index=1, color=3))
GYRO_BOY = MappingProxyType(dict(left="D", right="A", arms="C", color=1, gyro=2, support=3, ultrasonic=4))
ARM_GRIP, ARM_LIFT, ARM_BASE = "A", "B", "C"
ARM_BASE_SWITCH, ARM_ELBOW_REFERENCE = 1, 3
ARM_WIRING = {ARM_GRIP: "medium", ARM_LIFT: "large", ARM_BASE: "large",
              str(ARM_BASE_SWITCH): "touch", str(ARM_ELBOW_REFERENCE): "color"}


class _EducationMotors:
    def _angle_label(self, port):
        return getattr(self, "connections", {}).get(port, port)

    def _remember_angle(self, port, name, reach):
        self._record(Assign(name, self._motor_angle(port), f"Remember motor {self._angle_label(port)} angle"))
        # Check the highest planned reading before either motor moves.
        # The lesson VM faults if the sum leaves its signed integer range.
        start = Expr("var", name)
        end = Expr("+", args=(start, reach))
        self._record(Assign("axis.endpoint", end, f"Check motor {self._angle_label(port)} range"))
        return start

    def _check_angle(self, port, start, offset):
        travelled = Expr("-", args=(self._motor_angle(port), start))
        error = Expr("abs", args=(Expr("-", args=(travelled, offset)),))
        valid = Expr("-", args=(Expr("int", 1), Expr("min", args=(Expr("int", 1), error))))
        self._record(Assign("goal.result", valid, f"Check motor {self._angle_label(port)} travel"))
        self._require_target()

    def compile_with_ports(self):
        """Tighten the compiler's generic EV3 output checks to the fitted sizes."""
        image, ports = super().compile_with_ports()
        mapping = getattr(self, "connections", {})
        for role, size in self.motor_sizes.items():
            logical = self.roles[role]
            socket = mapping.get(logical) if mapping else logical
            if socket in ports.devices:
                ports.devices[socket] = KINDS[size]
        return image, ports


class DrivingBase(_EducationMotors, TwoWheelVehicle):
    """Robot Educator with a choice of lift or sensor modules."""
    roles = EDUCATOR
    motor_sizes = {"left": "large", "right": "large", "lift": "medium"}

    def home_motor(self, *args, **kwargs):
        raise ValueError("set the forks level by hand with power off")

    def __init__(self, *, wheel_diameter=0.056, track_width=0.120):
        super().__init__(self.roles["left"] + self.roles["right"],
                         wheel_diameter=wheel_diameter, track_width=track_width)

    def _accessory(self, position):
        # The legacy port map lists alternatives. A single program must
        # still be buildable, including commands in separate branches.
        if getattr(self, "_front", position) != position:
            raise ValueError("remove front sensors before fitting the lift")
        self._front = position

    def _sensor_port(self, method, port, default):
        if method not in ("angle", "gyro_rate"):
            self._accessory("sensors")
        return super()._sensor_port(method, port, default)

    def _encoder_port(self, port):
        if port == self.roles["lift"]:
            self._accessory("lift")
        return super()._encoder_port(port)

    def _wait_for(self, *args, **kwargs):
        self._accessory("sensors")
        return super()._wait_for(*args, **kwargs)

    def _record(self, action):
        if isinstance(action, Drive):
            lift = self.roles["lift"]
            socket = getattr(self, "connections", {lift: lift}).get(lift)
            if socket and self._output(socket) in action.ports:
                self._accessory("lift")
        super()._record(action)

    @command
    def lift(self, degrees=45):
        """From level, lift through 1 to 45 degrees, pause and return to level."""
        if type(degrees) is not int or not 1 <= degrees <= 45:
            raise ValueError("lift from level by 1 to 45 whole degrees")
        port = self.roles["lift"]
        start = self._remember_angle(port, "lift.start", Expr("int", degrees))
        self.motor(port, degrees=degrees, speed=15)
        self._check_angle(port, start, Expr("int", degrees))
        self.wait(0.3)
        self._check_angle(port, start, Expr("int", degrees))
        self.motor(port, degrees=degrees, speed=-15)
        self._check_angle(port, start, Expr("int", 0))


class ColorSorter(_EducationMotors, Mechanism):
    roles = SORTER
    motor_sizes = {"feeder": "medium", "conveyor": "large"}

    def home_motor(self, *args, **kwargs):
        raise ValueError("index the conveyor by hand at the first switch click")

    # Approximate shaft angles from first switch contact. Check the empty
    # carriage and feeder manually before using a sample.
    bin_angles = (18, 162, 306, 450)

    def _check_angle(self, port, start, offset):
        # Two counts on D span 0.67 mm, against 48 mm bin pitch. At
        # first click require >= 1 mm before the ruler limit. On A the
        # cam loses <0.005 mm of lift within 2 degrees of top centre.
        # Compare to the original zero throughout, never to the last stop.
        travelled = Expr("-", args=(self._motor_angle(port), start))
        error = Expr("abs", args=(Expr("-", args=(travelled, offset)),))
        zero, one, tolerance = (Expr("int", n) for n in (0, 1, 2))
        excess = Expr("max", args=(zero, Expr("-", args=(error, tolerance))))
        valid = Expr("-", args=(one, Expr("min", args=(one, excess))))
        self._record(Assign("goal.result", valid, f"Check motor {self._angle_label(port)} travel"))
        self._require_target()

    def _check_index(self, expected):
        # Emit a fresh test on the brick. A mismatch terminates this run,
        # including any later commands, without trying to find the switch.
        socket = self._sensor_port("pressed", self.roles["index"], self.roles["index"])
        closed = Expr("pressed", socket - 1)
        valid = closed if expected else Expr("-", args=(Expr("int", 1), closed))
        label = "Check first click" if expected else "Check switch released"
        self._record(Assign("goal.result", valid, label))
        self._require_target()

    @command
    def sort_bin(self, number):
        """From a manually indexed belt and feeder, deposit one piece and return."""
        if type(number) is not int or number not in (1, 2, 3, 4):
            raise ValueError("choose bin 1 to 4")
        position = self.bin_angles[number - 1]
        self._sort(Expr("int", position), position // 18 + 2)

    @contextmanager
    def _unless(self, value, op, warning):
        """Show a warning on failure, nesting the following actions in the else arm."""
        step = len(self._actions) + 1
        condition = Compare(value, op, Expr("int", 0))
        self._record(Block("if", f"if {value} {op} 0", condition, has_else=True))
        self.show(warning)
        self._record(Marker("else", step))
        yield
        self._record(Marker("end", step))

    @command
    def sort_if_home(self):
        """Scan once, wait for loading and confirmation, then recheck before travel."""
        index, color = self.roles["index"], self.roles["color"]
        home, shade, slot = (Expr("var", "sort." + key) for key in ("home", "shade", "slot"))
        switch = Expr("pressed", self._sensor_port("pressed", index, index) - 1)
        sample = Expr("color", self._sensor_port("color", color, color) - 1)
        selection = Expr("lookup", (0, 0, 1, 2, 3, 4, 0, 0), (shade,))
        self._record(Assign(home.value, switch, "Check belt home"))
        self._record(Assign(shade.value, sample, "Scan one sample"))
        self._record(Assign(slot.value, selection, "Choose a bin"))
        self._record(Log((home.value, shade.value, slot.value)))
        enter = Expr("button", 2)
        with (self._unless(home, "==", "Check belt home"),
              self._unless(slot, "==", "Unknown piece"),
              self._unless(enter, "!=", "Release Enter")):
            self.show("Load. Clear. Hold", slot)
            self.wait(8)
            with self._unless(enter, "==", "Sort cancelled"):
                # One shared motion plan keeps all four guarded paths within
                # the brick lesson action limit. Never rescan the empty sensor.
                angles = Expr("lookup", (0, *self.bin_angles), (slot,))
                self._sort(angles, max(self.bin_angles) // 18 + 2)
                self.show("Home. Check cup", slot)

    def _sort(self, position, limit):
        self._check_index(True)
        feeder, belt = self.roles["feeder"], self.roles["conveyor"]
        start = self._remember_angle(belt, "belt.start", position)
        feeder_start = self._remember_angle(feeder, "feeder.start", Expr("int", 180))
        self.motor(belt, degrees=position, speed=20)
        self._check_angle(belt, start, position)
        self._check_index(False)
        self._check_angle(feeder, feeder_start, Expr("int", 0))
        self.motor(feeder, degrees=180, speed=20)
        self._check_angle(feeder, feeder_start, Expr("int", 180))
        self.motor(feeder, degrees=180, speed=-20)
        self._check_angle(feeder, feeder_start, Expr("int", 0))

        # Check against the original angle, so errors cannot accumulate
        # across the 18° steps and final three 6° steps.
        self._check_angle(belt, start, position)
        remaining = Expr("var", "belt.remaining")
        self._record(Assign(remaining.value, position, "Return angle left"))
        loop = len(self._actions) + 1
        self._record(Block("while", "Return in checked steps",
                           Compare(remaining, ">", Expr("int", 0)), limit=limit))
        self._check_index(False)
        gap = Expr("-", args=(remaining, Expr("int", 18)))
        stride = Expr("min", args=(Expr("int", 18), Expr("max", args=(Expr("int", 6), gap))))
        self.motor(belt, degrees=stride, speed=-10)
        decrement = Expr("-", args=(remaining, stride))
        self._record(Assign(remaining.value, decrement, "Subtract checked return angle"))
        self._check_angle(belt, start, remaining)
        self._finish_loop(loop)
        self._check_index(True)


class Puppy(Robot):
    def __init__(self):
        super().__init__("DA")

    @command
    def stretch(self):
        """Start sitting. Raise both legs a little and return."""
        self.drive(degrees=25, speed=-15)
        self.wait(0.3)
        self.drive(degrees=25, speed=15)

    @command
    def nod(self):
        """A five-degree head gesture through the 72 to 1 gear train."""
        self.motor("C", degrees=360, speed=20)
        self.motor("C", degrees=360, speed=-20)


class RobotArmH25(CheckedMotors, Mechanism):
    _motor_families = tuple((port, family) for port, family in ARM_WIRING.items() if port in "ABCD")

    def _sensor_port(self, method, port, default=None):
        if method == "pressed":
            default = ARM_BASE_SWITCH
        elif method in ("reflection", "color", "rgb"):
            default = ARM_ELBOW_REFERENCE
        return super()._sensor_port(method, port, default)

    @command
    def index_arm(self):
        """Read all three encoders at the manually set open, level and home pose."""
        self.reset_motor_angle(ARM_GRIP)
        self.reset_motor_angle(ARM_LIFT)
        self.reset_motor_angle(ARM_BASE)

    @command
    def swivel(self, degrees):
        """Positive moves away from home. Limit each jog to 30 joint degrees.

        Start at the switch. Track the angle between calls, staying within
        0 to 30 degrees from home. The per-call check cannot track travel.
        """
        self.motor(ARM_BASE, degrees=3 * travel(degrees, 30), speed=-10 if degrees > 0 else 10)

    @command
    def home_base(self):
        """After index_arm and swivel(10), return only as far as the original zero."""
        zero = Expr("int", 0)
        switch = Expr("pressed", self._sensor_port("pressed", ARM_BASE_SWITCH) - 1)
        self._record(Assign("goal.result", zero, "Require the home switch and index"))
        self._record(Assign("arm.here", self._motor_angle(ARM_BASE), "Read base"))
        here = Expr("var", "arm.here")
        self._arm_gate([Compare(here, "<", Expr("int", -32)),
                        Compare(here, ">", Expr("int", -28))], "Check swivel away from home")
        self._approach_index(here, switch)
        self._arm_gate([Compare(Expr("abs", args=(here,)), ">", Expr("int", 2))],
                       "Reject early contact or a short return")
        self.wait(0.1)
        error = Expr("abs", args=(self._motor_angle(ARM_BASE),))
        self._arm_gate([Compare(switch, "==", zero),
                        Compare(error, ">", Expr("int", 2))], "Check contact after braking")

    def _approach_index(self, here, switch, extra=()):
        """Never command a step past the original index if the switch goes missing."""
        zero = Expr("int", 0)
        start = len(self._actions) + 1
        seek = Logic("and", (Compare(here, ">=", Expr("int", -32)), Compare(here, "<", zero),
                             Compare(switch, "==", zero), *extra))
        self._record(Block("while", "Approach home", seek, limit=4))
        remaining = Expr("-", args=(zero, here))
        stride = Expr("min", args=(Expr("int", 8), remaining))
        self._record(Drive(10, 150, (self._output(ARM_BASE),), degrees=stride))
        self._record(Assign("arm.here", self._motor_angle(ARM_BASE), "Read base"))
        self._finish_loop(start)

    @command
    def elbow(self, degrees):
        """Positive lifts. Limit each jog to 10 joint degrees.

        Set level first. Track the angle between calls, staying between level
        and 10 degrees below it. The per-call check cannot track travel.
        """
        self.motor(ARM_LIFT, degrees=5 * travel(degrees, 10), speed=-10 if degrees > 0 else 10)

    def _arm_gate(self, errors, label):
        """Abort the entire lesson on any bad reading. Never seek a missing target."""
        step = len(self._actions) + 1
        self._record(Block("if", label, Logic("or", tuple(errors))))
        self._require_target()
        self._record(Marker("end", step))

    @command
    def transfer_foam(self):
        """One adult-only transfer from the open, level, just-pressed pose in START.md."""
        self._check_spare_at_start = True
        base = self._sensor_port("pressed", ARM_BASE_SWITCH) - 1
        reference = self._sensor_port("reflection", ARM_ELBOW_REFERENCE) - 1
        switch, light = Expr("pressed", base), Expr("reflection", reference)
        enter, up = Expr("button", 2), Expr("button", 1)
        zero = Expr("int", 0)
        # No timed guard writes goal.result in this command. Every failed
        # gate can therefore take the same TARGET fault on the brick.
        self._record(Assign("goal.result", zero, "Abort on a failed check"))
        self._arm_gate([Compare(switch, "==", zero), Compare(light, "<", Expr("int", 32)),
                        Compare(enter, "==", zero), Compare(up, "!=", zero)], "Check start and Enter")
        self.index_arm()
        self.show("Enter off. Hold UP")
        self.wait(3)

        # The pose is in signed motor degrees relative to the original zeros.
        # Each gate checks all shafts, including the two currently holding.
        pose = {ARM_GRIP: 0, ARM_LIFT: 0, ARM_BASE: 0}

        def check(next_port=None):
            expected = int(pose[ARM_BASE] == 0)
            threshold = 32 if pose[ARM_LIFT] <= 2 else 0
            errors = [Compare(switch, "!=", Expr("int", expected)),
                      Compare(light, "<", Expr("int", threshold)),
                      Compare(enter, "!=", zero), Compare(up, "==", zero)]
            for port, target in pose.items():
                reading = self._motor_angle(port)
                if port == next_port:
                    # Only use a count that passes this same check for the next move.
                    self._record(Assign("arm.here", reading, "Read shaft position"))
                    reading = Expr("var", "arm.here")
                delta = Expr("-", args=(reading, Expr("int", target)))
                errors.append(Compare(Expr("abs", args=(delta,)), ">", Expr("int", 2)))
                if port == ARM_LIFT and target == 0:
                    errors.append(Compare(reading, "<", zero))
            self._arm_gate(errors, "Check keys, references and grip, lift and swivel angles")

        def move(port, target):
            check(port)
            here = Expr("var", "arm.here")
            delta = Expr("-", args=(Expr("int", target), here))
            if port == ARM_BASE and target == 0:
                self._approach_index(here, switch, (Compare(enter, "==", zero),
                                                    Compare(up, "!=", zero)))
            else:
                speed = 10 if target > pose[port] else -10
                distance = Expr("abs", args=(delta,))
                self._record(Drive(speed, 1500, (self._output(port),), degrees=distance))
            self.wait(0.1)
            pose[port] = target

        move(ARM_BASE, -30)  # First verify switch release and the return, empty.
        move(ARM_BASE, 0)
        move(ARM_LIFT, 30)
        move(ARM_GRIP, 35)
        move(ARM_LIFT, 2)    # Leave two counts below level for the stop tolerance.
        move(ARM_BASE, -30)
        move(ARM_BASE, -78)
        move(ARM_LIFT, 34)   # Seat the foam before opening, even with ±2 counts.
        move(ARM_GRIP, 0)
        move(ARM_LIFT, 0)    # Undo the whole dip before another start.
        move(ARM_BASE, -30)
        move(ARM_BASE, 0)
        check()
        self.show("Check block and home")
        self.stop_all()

    @command
    def empty_stroke(self, degrees=6):
        """Start level. Lower first, then return without lifting above the reference."""
        if type(degrees) is not int or not 1 <= degrees <= 10:
            raise ValueError("lower the arm by 1 to 10 whole degrees")
        self.index_arm()
        self.elbow(-degrees)
        self.grasp()
        self.open_grip()
        self.elbow(degrees)

    @command
    def grasp(self):
        """From the aligned open pose, close the empty fingers by 35 motor degrees."""
        self.motor(ARM_GRIP, degrees=35, speed=10)

    @command
    def open_grip(self):
        """Undo one grasp stroke."""
        self.motor(ARM_GRIP, degrees=35, speed=-10)


class GyroBoy(Mechanism):
    """Sensor and decision exercises only. The balance model runs on the PC."""
    roles = GYRO_BOY

    def _sensor_port(self, method, port, default):
        # The unconfigured lesson also uses the colour sensor on the right arm.
        if port is None and method in ("color", "rgb", "reflection"):
            return self.roles["color"]
        if port is None and method == "pressed":
            return self.roles["support"]
        return super()._sensor_port(method, port, default)

    @command
    def wait_for_touch(self, port=None, *, timeout=5):
        super().wait_for_touch(self.roles["support"] if port is None else port, timeout=timeout)

    @command
    def wait_for_reflection(self, port=None, *, below, timeout=5):
        super().wait_for_reflection(self.roles["color"] if port is None else port,
                                    below=below, timeout=timeout)

    def motor(self, *args, **kwargs):
        raise ValueError("Gyro Boy is a sensing and simulation exercise")

    @command
    def stop_all(self):
        raise ValueError("Gyro Boy leaves all outputs idle")

    @command
    def obstacle(self):
        self.led("orange")
        self.show("Obstacle")


class Track3r(Robot):
    tool_motor = "A"

    @command
    def engage(self):
        self.led("orange")

    @command
    def release(self):
        self.led("off")

    @command
    def held(self):
        self.wait(0.1)


class Gripp3r(Robot):
    @command
    def close_claw(self):
        # Three pairs of gears turn motor A into 3.2 degrees at each jaw.
        self.motor("A", degrees=15, speed=15)

    @command
    def open_claw(self):
        self.motor("A", degrees=15, speed=-15)


class Ev3rstorm(Robot):
    @command
    def cycle_tool(self, direction):
        if type(direction) is not int or direction not in (1, -1):
            raise ValueError("choose direction 1 or -1")
        self.motor("A", rotations=3, speed=direction * 25)


class R3ptar(Mechanism):
    @command
    def slither(self, speed=20):
        self.motor("B", seconds=0.2, speed=speed)

    @command
    def steer(self, degrees):
        self.motor("A", degrees=travel(degrees, 15), speed=15 if degrees > 0 else -15)

    @command
    def strike(self):
        # Begin with the empty holes of the transport lock aligned.
        self.motor("D", degrees=5, speed=15)
        self.motor("D", degrees=5, speed=-15)


SCORPION = MappingProxyType(dict(claws="A", legs="B", tail="D", infrared=4, touch=1))


class Spik3r(CheckedMotors, Mechanism):
    """Use the two manual start marks in robots/spik3r/PYTHON.md. Keep the launcher empty."""
    _motor_families = ((SCORPION["claws"], "medium"), (SCORPION["legs"], "large"),
                       (SCORPION["tail"], "large"))

    def home_motor(self, *args, **kwargs):
        raise ValueError("the hand switch is not a limit switch")

    def _require(self, test, label):
        self._record(Assign("goal.result", test, label))
        self._require_target()

    def _clear(self):
        self._require(Expr("-", args=(Expr("int", 1), Expr("button", 2))), "Cancel on Centre")

    def _near(self, port, target):
        error = Expr("abs", args=(Expr("-", args=(target, self._motor_angle(port))),))
        other = SCORPION["tail"] if port == SCORPION["claws"] else SCORPION["claws"]
        largest = Expr("max", args=(error, Expr("abs", args=(self._motor_angle(other),))))
        good = Expr("max", args=(Expr("int", 0), Expr("-", args=(Expr("int", 5), largest))))
        released = Expr("-", args=(Expr("int", 1), Expr("button", 2)))
        self._require(Expr("*", args=(released, good)), "Check both marks within 4 degrees and Centre")

    @command
    def index_scorpion(self):
        """Record both marks once, after the operator confirms with Right."""
        self._require(Expr("button", 4), "Hold Right at start to confirm both marks")
        self.reset_motor_angle(SCORPION["claws"])
        self.reset_motor_angle(SCORPION["tail"])

    def _home(self):
        from robot import _has_zero
        for port in (SCORPION["claws"], SCORPION["tail"]):
            if not _has_zero(self._actions, self._encoder_port(port)):
                raise ValueError("call index_scorpion before motion")
        self._near(SCORPION["claws"], Expr("int", 0))

    @command
    def crawl(self, speed=30):
        """One short walking interval. Check the other shafts before powering B."""
        self._home()
        self.motor(SCORPION["legs"], seconds=0.13, speed=speed)

    def _remote_key(self):
        return Expr("remote", self._sensor_port("remote", None, SCORPION["infrared"]) - 1)

    @command
    def await_request(self):
        """Require a distinct IR code between actions. A lost signal also reads as zero."""
        loop = len(self._actions) + 1
        wait = Compare(self._remote_key(), "!=", Expr("int", 4))
        self._record(Block("while", "Press blue down", wait, limit=100))
        self._clear()
        self.wait(0.05)
        self._finish_loop(loop)
        touch = Expr("pressed", self._sensor_port("pressed", None, SCORPION["touch"]) - 1)
        active = Expr("+", args=(touch, self._remote_key()))
        for op, label in (("!=", "Release controls"), ("==", "New request")):
            loop = len(self._actions) + 1
            self._record(Block("while", label, Compare(active, op, Expr("int", 0)), limit=100))
            self._clear()
            self.wait(0.05)
            self._finish_loop(loop)

    @command
    def follow_red(self):
        """Walk for at most 1.3 seconds or until the red key changes."""
        key = Expr("var", "leg.key")
        tick = Expr("var", "leg.tick")
        self._record(Assign(key.value, self._remote_key(), "Read red key"))
        self._record(Assign(tick.value, Expr("int", 0), "Start walking"))
        loop = len(self._actions) + 1
        self._record(Block("while", "While the same red key is held", Logic("and", (
            Compare(tick, "<", Expr("int", 10)), Compare(key, ">=", Expr("int", 1)),
            Compare(key, "<=", Expr("int", 2)), Compare(self._remote_key(), "==", key))), limit=10))
        self.crawl(Expr("lookup", (0, 30, -30), (key,)))
        self._record(Assign(tick.value, Expr("+", args=(tick, Expr("int", 1))), "Next interval"))
        self._finish_loop(loop)

    def _cycle(self, port, stride, count):
        self._home()
        # One measured move per pass. Use absolute waypoints for both directions.
        # Check Centre between moves, and twice more in the grip pause.
        index = Expr("var", "tool.index")
        path = tuple(stride * n for n in (*range(1, count + 1), *range(count - 1, -1, -1)))
        self._record(Assign(index.value, Expr("int", 0), "Start at mark"))
        loop = len(self._actions) + 1
        self._record(Block("while", "Out and back in short steps",
                           Compare(index, "<", Expr("int", len(path))), limit=len(path)))
        goal = Expr("var", "tool.goal")
        self._record(Assign(goal.value, Expr("lookup", path, (index,)), "Next shaft angle"))
        speed = Expr("lookup", (15,) * count + (-15,) * count, (index,))
        delta = Expr("var", "tool.delta")
        self._record(Assign(delta.value, Expr("-", args=(goal, self._motor_angle(port))), "Measured travel"))
        expected = Expr("lookup", (stride,) * count + (-stride,) * count, (index,))
        error = Expr("abs", args=(Expr("-", args=(delta, expected)),))
        self._require(Expr("max", args=(Expr("int", 0), Expr("-", args=(Expr("int", 5), error)))),
                      "Reject unexpected travel or direction")
        self.motor(port, degrees=Expr("abs", args=(delta,)), speed=speed)
        self._near(port, goal)
        pause = len(self._actions) + 1
        self._record(Block("if", "At end of stroke", Compare(index, "==", Expr("int", count - 1))))
        for _ in range(2):
            self.wait(0.1)
            self._near(port, goal)
        self._record(Marker("end", pause))
        self._record(Assign(index.value, Expr("+", args=(index, Expr("int", 1))), "Next step"))
        self._finish_loop(loop)
        self.wait(0.1)
        self._home()

    @command
    def snap(self):
        self._cycle(SCORPION["claws"], 17, 6)

    @command
    def tail(self):
        self._cycle(SCORPION["tail"], 16, 5)


TRACKS = {"A": "medium", **BASE, "4": "infrared"}


def _tracked_build(robot, lesson, title):
    wiring = TRACKS.copy()
    roles = dict(tool_motor=robot.tool_motor, left_motor="B", right_motor="C", infrared="4")
    optional = robot.tool_motor if robot is Track3r else ""
    if lesson == "spinner":
        # Mission 5 adds the colour sensor to the four-blade spinner.
        roles["color"] = optional = "3"
        wiring[optional] = "color"
    return Model(31313, title, robot, lesson, wiring, optional, roles)

LEGS = {"A": "large", "C": "medium", "D": "large"}
BODY = {"A": "medium", "B": "large", "D": "large", "4": "infrared"}

STANDARD_MODELS = {
    "driving-base": Model(45544, "Robot Educator", DrivingBase, "driving-base",
                          {"A": "medium", **BASE, "1": "touch", "2": "gyro",
                           "3": "color", "4": "ultrasonic"}, "A1234"),
    "color-sorter": Model(45544, "Color Sorter", ColorSorter, "color-sorter",
                          {"A": "medium", "D": "large", "1": "touch", "3": "color"}),
    "gyro-boy": Model(45544, "Gyro Boy", GyroBoy, "gyro-boy",
                      {**LEGS, "1": "color", "2": "gyro", "3": "touch", "4": "ultrasonic"}),
    "puppy": Model(45544, "Puppy", Puppy, "puppy", {**LEGS, "1": "touch", "4": "color"}),
    "robot-arm": Model(45544, "Robot Arm H25", RobotArmH25, "robot-arm", ARM_WIRING),
    "track3r": _tracked_build(Track3r, "tracker", "TRACK3R"),
    "gripp3r": Model(31313, "GRIPP3R", Gripp3r, "gripper", {**TRACKS, "1": "touch"}),
    "ev3rstorm": Model(31313, "EV3RSTORM", Ev3rstorm, "storm",
                       {**TRACKS, "1": "touch", "3": "color"}),
    "r3ptar": Model(31313, "R3PTAR", R3ptar, "snake", BODY),
    "spik3r": Model(31313, "SPIK3R", Spik3r, "scorpion", {**BODY, "1": "touch"}, "1", dict(SCORPION)),
}


class Hammer(Track3r):
    @command
    def hammer(self):
        """Swing from the level parked position and return before polling again."""
        self.motor(self.tool_motor, degrees=175, speed=15)
        self.motor(self.tool_motor, degrees=175, speed=-15)

    @command
    def engage(self):
        self.hammer()


class BallArm(Track3r):
    @command
    def engage(self):
        self.motor(self.tool_motor, rotations=3, speed=25)


class Claw(CheckedMotors, Track3r):
    """Start open as in the guide. Pair each close with one explicit release."""

    _motor_families = tuple((p, family) for p, family in TRACKS.items() if p in "ABCD")

    @command
    def engage(self):
        """Close from the open mark to vertical. Leave A braked during travel."""
        self.motor(self.tool_motor, degrees=10, speed=8)

    @command
    def release(self):
        """Reopen from vertical with both tracks stopped."""
        self.motor(self.tool_motor, degrees=10, speed=-8)


class Spinner(Track3r):
    @command
    def engage(self):
        self.held()

    @command
    def held(self):
        self.motor(self.tool_motor, seconds=0.2, speed=15)


class Explor3r(Robot):
    """Bumper and infrared exploration on the stock drive pair."""


class _Sampler(Mechanism):
    def motor(self, *args, **kwargs):
        raise ValueError("this experiment records inputs only")

    @command
    def stop_all(self):
        raise ValueError("this experiment leaves all outputs idle")


class Balanc3r(_Sampler):
    """Collect gyro and remote samples for the PC balance simulation."""


class MindCub3r(_Sampler):
    """Manually present stickers for the PC solver."""


# These examples predate the wiring catalog. Preserve their individual lesson names.
EXAMPLE_MODELS = {
    "explor3r": Model("EV3", "EXPLOR3R", Explor3r, "explore", {**BASE, "1": "touch", "4": "infrared"}),
    "balanc3r": Model("EV3", "BALANC3R", Balanc3r, "balance-drive", {"2": "gyro", "4": "infrared"}),
    "mindcub3r": Model("EV3", "MINDCUB3R", MindCub3r, "cube", {"3": "color"}),
}
EXAMPLE_PROFILES = {
    **EXAMPLE_MODELS,
    "explor3r-remote": Model("EV3", "EXPLOR3R remote", Explor3r, "explorer-remote",
                              EXAMPLE_MODELS["explor3r"].wiring),
    "balanc3r-remote": Model("EV3", "BALANC3R remote", Balanc3r, "balance-remote",
                              EXAMPLE_MODELS["balanc3r"].wiring),
    "mindcub3r-white": Model("EV3", "MINDCUB3R white", MindCub3r, "white", {"3": "color"}),
    **{f"track3r-{key}": _tracked_build(cls, key, f"TRACK3R {key}")
       for key, cls in (("ball", BallArm), ("claw", Claw), ("hammer", Hammer), ("spinner", Spinner))},
}


MODELS = {**EXAMPLE_MODELS, **STANDARD_MODELS, **COMMUNITY_MODELS, **BONUS_MODELS, **FLL_MODELS,
          **BUILDERS, **VEHICLE_MODELS}
PROFILES = {**EXAMPLE_PROFILES, **STANDARD_MODELS, **COMMUNITY_PROFILES, **BONUS_MODELS, **FLL_MODELS,
            **BUILDERS, **VEHICLE_MODELS}


def robot_for(name, **settings):
    """Choose a catalog profile, with named rover roles or a physical port map."""
    if name not in PROFILES:
        raise ValueError(f"unknown robot profile {name!r}")
    return PROFILES[name].configure(**settings)
