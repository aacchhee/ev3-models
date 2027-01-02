"""EV3 builds with original lesson fragments and explicit classroom port choices."""

from methods import wheel_method
from model_base import BASE, Mechanism, Model, rock, travel
from robot import Robot, _PORTS, brick_method, command
from robotsquare import SteeredPair

CLOCK_PORTS = {"minutes": "A", "hours": "B", "switch": "1"}


class ClockTwo(Mechanism):
    """Start with both hands at twelve."""

    @command
    def fifty_seconds(self):
        """At 50 seconds the two exact targets both fall on whole motor degrees."""
        self.motor(CLOCK_PORTS["minutes"], degrees=200, speed=10)
        self.motor(CLOCK_PORTS["hours"], degrees=14, speed=-8)


CANDY_PORTS = {"crank": "D", "switch": "1", "chute": "4"}


class CandyMachine(Mechanism):
    """One dry check from the 3 mm marks. Use dispense.py for the loaded stack."""

    def _sensor_port(self, method, port, default=None):
        if port is None and method in ("reflection", "pressed"):
            port = int(CANDY_PORTS["chute" if method == "reflection" else "switch"])
        return super()._sensor_port(method, port, default)

    def home_motor(self, *args, **kwargs):
        raise ValueError("set the two crank gaps by hand with the EV3 off")

    @command
    def dispense(self):
        """Check each target, measured from the same indexed start."""
        crank = CANDY_PORTS["crank"]
        self.reset_motor_angle(crank)
        self.motor_to(crank, 50, speed=8, tolerance=1)
        self.wait(0.2)
        self.motor_to(crank, 0, speed=6, tolerance=1)
        self.wait(0.2)


MODEL_C_PORTS = {"left_motor": "B", "right_motor": "C", "left_tool": "D", "right_tool": "A",
                 "left_floor": "1", "right_floor": "3", "gyro": "2", "bumper": "4"}


class DroidBotModelC(Robot):
    """Drive toward the front bumper with negative shaft speed."""

    ratio = -1

    def __init__(self):
        super().__init__(MODEL_C_PORTS["left_motor"] + MODEL_C_PORTS["right_motor"])

    def _sensor_port(self, method, port, default=None):
        if method == "pressed":
            default = int(MODEL_C_PORTS["bumper"])
        return super()._sensor_port(method, port, default)

    @wheel_method
    def dock(self):
        """Start 50 mm from the free-standing test carton, both red sockets empty."""
        if self.pressed():
            self.show("Check bumper")
        else:
            hit = 0
            for _ in range(8):
                if self.pressed():
                    hit = 1
                    break
                self.drive(degrees=10, speed=10)
            if not hit:
                for _ in range(18):
                    if self.pressed():
                        hit = 1
                        break
                    self.drive(degrees=2, speed=6)
            if hit or self.pressed():
                self.drive(degrees=24, speed=-10)
                blocked = self.pressed()
                self.wait(0.15)
                if blocked or self.pressed():
                    self.show("Check bumper")
                else:
                    self.turn_left_socket()
                    if self.pressed():
                        self.show("Check bumper")
                    else:
                        self.turn_right_socket()
                        self.show("Docked")
            else:
                self.show("Limit")
        self.stop_all()

    @command
    def try_sockets(self):
        """Leave both upward facing hubs empty for this short test."""
        self.turn_left_socket()
        self.turn_right_socket()

    @command
    def turn_left_socket(self):
        self.motor(MODEL_C_PORTS["left_tool"], degrees=45, speed=10)

    @command
    def turn_right_socket(self):
        self.motor(MODEL_C_PORTS["right_tool"], degrees=45, speed=-10)


DISPENSER_PORTS = {"base": "C", "rollers": "D", "card": "1", "skip": "2"}


class CardDispenser(Mechanism):
    """Centre the chute by hand before the first deal."""

    @command
    def feed_card(self):
        self.motor(DISPENSER_PORTS["rollers"], degrees=245, speed=-10)

    @command
    def turn_chute(self, spread=8, left=0):
        """One leg between the centre mark and a player."""
        self.motor(DISPENSER_PORTS["base"], degrees=travel(spread, 8), speed=-5 if left else 5)

    def _sensor_port(self, method, port, default):
        role = {"pressed": "skip", "reflection": "card"}.get(method)
        if role:
            default = int(DISPENSER_PORTS[role])
        return super()._sensor_port(method, port, default)

    @brick_method
    def deal_pair(self, spread=8):
        """Sample at each player. A held switch skips both feeds."""
        self.turn_chute(spread, left=1)
        self.wait(.3)
        value = self.reflection()
        self.show("Light", value)
        if not self.pressed():
            self.feed_card()
            self.wait(.8)
        self.wait(.4)
        self.turn_chute(spread)
        self.turn_chute(spread)
        self.wait(.3)
        value = self.reflection()
        self.show("Light", value)
        if not self.pressed():
            self.feed_card()
            self.wait(.8)
        self.wait(.4)
        self.turn_chute(spread, left=1)


SHUFFLER_PORTS = {"left_feed": "A", "right_feed": "D", "pause": "4"}


class CardShuffler(Mechanism):

    def _sensor_port(self, method, port, default):
        if method == "pressed":
            default = int(SHUFFLER_PORTS["pause"])
        return super()._sensor_port(method, port, default)

    @command
    def feed_left(self):
        self.motor(SHUFFLER_PORTS["left_feed"], degrees=245, speed=-15)

    @command
    def feed_right(self):
        self.motor(SHUFFLER_PORTS["right_feed"], degrees=245, speed=-15)

    @brick_method
    def alternate(self, pairs=1):
        """Keep the latch across pairs. Release for a turn to arm it again."""
        held = 0
        for _ in range(pairs):
            down = self.pressed()
            if held == 1 or down == 0:
                self.feed_left()
                self.wait(.35)
            held = down
            down = self.pressed()
            if held == 1 or down == 0:
                self.feed_right()
                self.wait(.35)
            held = down


REINDEER_PORTS = {"right_front": "A", "head": "B", "left_front": "D", "nose": "1", "beacon": "4"}


class Rudolph(Mechanism):

    @command
    def tilt(self, degrees=6):
        self.motor(REINDEER_PORTS["head"], degrees=travel(degrees, 12), speed=8 if degrees > 0 else -8)


CORE_PORTS = {"egg": "A", "pen": "B", "arm": "C"}


class EggDecoratorCore(Mechanism):
    """Start with the arm in the middle and the pen tip just touching the egg."""

    @command
    def rotate_egg(self, degrees=45):
        self.motor(CORE_PORTS["egg"], degrees=travel(degrees, 360), speed=7 if degrees > 0 else -7)

    @command
    def pen(self, degrees=12):
        """Up with positive degrees. 12 lift the tip about 5 mm."""
        self.motor(CORE_PORTS["pen"], degrees=travel(degrees, 16), speed=10 if degrees > 0 else -5)

    @command
    def swing_pen(self, degrees=36):
        """36 degrees move the tip about 8 mm along the egg."""
        self.motor(CORE_PORTS["arm"], degrees=travel(degrees, 36), speed=8 if degrees > 0 else -8)


class EggDecorator(Mechanism):
    @command
    def rotate_egg(self, degrees=90):
        self.motor("B", degrees=travel(degrees, 360), speed=15 if degrees > 0 else -15)

    @command
    def swing_pen(self, degrees=15):
        self.motor("C", degrees=travel(degrees, 30), speed=15 if degrees > 0 else -15)

    @command
    def pen(self, degrees=10):
        self.motor("A", degrees=travel(degrees, 15), speed=10 if degrees > 0 else -10)

    @brick_method
    def wave(self, count=2):
        for _ in range(count):
            self.motors("B", "C", first_speed=15, second_speed=10, seconds=0.3)
            self.motors("B", "C", first_speed=15, second_speed=-10, seconds=0.3)


class FormulaEV3(SteeredPair):
    @command
    def corner(self, steering=10, degrees=60):
        self.steer(steering)
        self._drive_wheels(degrees=travel(degrees, 360), speed=20 if degrees > 0 else -20)
        self.steer(-steering)

    @wheel_method
    def race_step(self):
        key = self.remote()
        if key == 1:
            self.corner(10)
        elif key == 3:
            self.corner(-10)
        elif key == 5:
            self.drive(degrees=60, speed=20)
        elif key == 8:
            self.drive(degrees=60, speed=-15)


class Sk3tchBot(Mechanism):
    """Both shafts serve as passive rotary input dials."""

    encoder_inputs = "BC"

    def _encoder_port(self, port):
        if port not in ("B", "C"):
            raise ValueError("choose a B or C dial")
        return _PORTS[port]

    def motor(self, *args, **kwargs):
        raise ValueError("leave both dials unpowered")

    def stop_all(self):
        raise ValueError("leave both dials unpowered")

    @brick_method
    def center(self):
        self.reset_motor_angle("B")
        self.reset_motor_angle("C")
        self.clear_screen()

    @brick_method
    def dial_x(self):
        return max(0, min(177, 89 + self.motor_angle("B") // 4))

    @brick_method
    def dial_y(self):
        return max(0, min(127, 64 - self.motor_angle("C") // 4))


class Snatch3r(Robot):
    @command
    def raise_grabber(self, degrees=45):
        self.motor("A", degrees=travel(degrees, 180), speed=15 if degrees > 0 else -15)

    @wheel_method
    def seek(self, attempts=6):
        """Return true only for a near, centered beacon. Stop on lost signal."""
        found = 0
        for _ in range(attempts):
            direction, distance = self.beacon()
            if distance < 0:
                break
            if abs(direction) > 3:
                steering = -4 * direction
                if abs(steering) > 80:
                    steering = max(-80, min(80, steering))
                self.drive(0.2, speed=15, turn=steering)
            elif distance <= 15:
                found = 1
                break
            else:
                self.drive(0.2, speed=15)
        return found

    @brick_method
    def grip_step(self):
        if not self.pressed():
            self.raise_grabber(45)


class LavaR3x(Mechanism):
    @command
    def look(self, degrees=15):
        self.motor("A", degrees=travel(degrees, 25), speed=15 if degrees > 0 else -15)

    @command
    def step_left(self):
        rock(self, "B", 20)

    @command
    def step_right(self):
        rock(self, "C", 20)

    @brick_method
    def walk_cycle(self):
        if not self.pressed():
            self.step_left()
            if not self.pressed():
                self.step_right()


RADAR_PORTS = {"head": "A", "light": "1", "stop": "2", "distance": "4"}


class Ev3RamRadar(Mechanism):
    """Check the touch input with the drive stopped."""

    @command
    def signal_switch(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


class Ev3RamNeverEndingGame(Mechanism):
    """Check the touch input with the drive stopped."""

    @command
    def signal_switch(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


class Ev3RamNeverEndingGameCore(Mechanism):
    """Check the touch input with the drive stopped."""

    @command
    def signal_switch(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


WALKER_PORTS = {"crank": "B", "gyro": "1", "eyes": "2", "halt": "3"}


class ChebyshevWalker(Mechanism):
    """Make a short movement with the walker on a clear level floor."""

    @command
    def test_crank(self):
        self.motor(WALKER_PORTS["crank"], seconds=0.25, speed=6)


ROPE_PORTS = {"head": "B", "sled": "C", "feed": "D", "range_sensor": "1", "gate": "2"}


class RopeMaker(Mechanism):
    """With no yarn fitted, check one eye at a time."""

    @command
    def test_head(self):
        self.motor(ROPE_PORTS["head"], seconds=0.3, speed=12)

    @command
    def test_sled(self):
        self.motor(ROPE_PORTS["sled"], seconds=0.3, speed=12)


ROVER_PORTS = {"selector": "B", "heading": "2", "floor": "3"}


class OneMotorRover(Mechanism):
    """Reverse to advance the other wheel."""

    @command
    def try_selector(self):
        self.motor(ROVER_PORTS["selector"], degrees=165, speed=15)
        self.wait(0.15)
        self.motor(ROVER_PORTS["selector"], degrees=165, speed=-15)


CHAIR_PORTS = {"left_motor": "C", "right_motor": "B", "eyes": "2", "gyro": "3"}


class ChebyshevWheelchair(Robot):
    """The two motor shafts rotate opposite to the wheels."""

    ratio = -1

    def __init__(self):
        super().__init__(CHAIR_PORTS["left_motor"] + CHAIR_PORTS["right_motor"])

    @command
    def test_hands(self):
        self._drive_wheels(seconds=0.25, speed=6)


SPIRO_PORTS = {"left_crank": "A", "right_crank": "D", "table": "C"}


class Spirograph(Mechanism):
    """Turn the bare table a short way before adding the pen."""

    @command
    def try_table(self):
        self.motor(SPIRO_PORTS["table"], degrees=60, speed=8)


class SampleLab(Mechanism):
    """Check the echo from the loaded reference plate."""

    def motor(self, *args, **kwargs):
        raise ValueError("this measuring bench has no motors")

    def stop_all(self):
        raise ValueError("this measuring bench has no motors")

    @command
    def signal_echo(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


class OpenRocker(Mechanism):
    """Check the switch with the motor lead disconnected."""

    @command
    def signal_contact(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


class HandWheel(Mechanism):
    "The motor is a structural support and stays unplugged."

    def motor(self, *args, **kwargs):
        raise ValueError("use the external handwheel")

    def stop_all(self):
        raise ValueError("there are no connected motors")


STAIR_PORTS = {"crank": "A", "gate": "1"}


class BallStaircase(Mechanism):
    """Try the four steps with an empty track."""

    @command
    def try_crank(self):
        self.motor(STAIR_PORTS["crank"], degrees=45, speed=7)


class Ev3RamCoinPusher(Mechanism):
    """Check the touch input with the drive stopped."""

    @command
    def signal_switch(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


class Ev3RamTableTennis(Mechanism):
    """Check the touch input with the drive stopped."""

    @command
    def signal_switch(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


class CableCar(Mechanism):
    """Show a touch with the drive at rest."""

    @command
    def signal_switch(self):
        self.led("green")
        self.wait(0.15)
        self.led("off")


BUILDERS = {
    "cable-car": Model(45544, "Cable Car", CableCar, "cable-car", {"A": "medium", "1": "touch", "3": "touch"}),
    "paper-scanner": Model(45544, "Paper scanner", Mechanism, "paper-scanner", {"1": "touch", "2": "ultrasonic", "3": "color", "C": "large", "B": "large"}),
    "light-follower": Model(45544, "Light follower", Mechanism, "light-follower", {"1": "touch", "3": "color", "B": "large", "C": "large"}),
    "paper-conveyor": Model(45544, "Paper conveyor", Mechanism, "paper-conveyor", {"1": "touch", "2": "ultrasonic", "3": "color", "C": "large", "4": "color"}),
    "wave-driver": Model(45544, "Hand wave driver", HandWheel, "wave-driver", {}),
    "sorting-carousel": Model(45544, "Sorting carousel", Mechanism, "sorting-carousel", {"3": "color", "C": "large"}),
    "farmers-ferry": Model(45544, "Farmer’s ferry", Mechanism, "farmers-ferry", {"B": "large", "C": "large", "1": "touch", "2": "touch", "3": "color"}),
    "ball-staircase": Model(45544, "Ball Staircase", BallStaircase, "ball-staircase",
                             {"A": "large", "1": "color"}, roles=STAIR_PORTS),
    "sample-lab": Model(45544, "Sample Lab", SampleLab, "sample-lab", {"4":"ultrasonic"}),
    "open-rocker": Model(45544, "Open Rocker", OpenRocker, "open-rocker", {"A":"large", "1":"touch"}),
    "ev3ram-radar": Model(45544, "Radar System", Ev3RamRadar, "ev3ram-radar",
                          {"A": "large", "1": "color", "2": "touch", "4": "ultrasonic"}, roles=RADAR_PORTS),
    "ev3ram-never-ending-game-core": Model(45544, "Never Ending Game · Core", Ev3RamNeverEndingGameCore, "ev3ram-never-ending-game-core", {"A": "medium", "1": "touch"}),
    "ev3ram-never-ending-game": Model(31313, "Never Ending Game", Ev3RamNeverEndingGame, "ev3ram-never-ending-game", {"A": "medium", "1": "touch"}),
    "chebyshev-walker": Model("2 × 45544", "Chebyshev Walker", ChebyshevWalker, "chebyshev-walker",
                              {"B": "large", "1": "gyro", "2": "ultrasonic", "3": "touch"}, roles=WALKER_PORTS),
    "rope-maker": Model(45544, "Rope Maker", RopeMaker, "rope-maker",
                        {"B": "medium", "C": "large", "D": "large", "1": "ultrasonic", "2": "color"}, roles=ROPE_PORTS),
    "one-motor-rover": Model(45544, "One-motor Rover", OneMotorRover, "one-motor-rover",
                             {"B": "large", "2": "gyro", "3": "color"}, roles=ROVER_PORTS),
    "chebyshev-wheelchair": Model(45544, "Chebyshev Wheelchair", ChebyshevWheelchair, "chebyshev-wheelchair",
                              {"B": "large", "C": "large", "2": "ultrasonic", "3": "gyro"}, roles=CHAIR_PORTS),
    "spirograph": Model(45544, "Spirograph", Spirograph, "spirograph",
                        {"A": "large", "D": "large", "C": "medium"}, roles=SPIRO_PORTS),
    "ev3ram-coin-pusher": Model(31313, "Coin Pusher", Ev3RamCoinPusher, "ev3ram-coin-pusher", {"D": "medium", "1": "color", "2": "touch"}),
    "ev3ram-table-tennis": Model(31313, "Table Tennis Robot 1.0", Ev3RamTableTennis, "ev3ram-table-tennis", {"A": "large", "B": "medium", "D": "large", "1": "touch", "4": "infrared"}),
    "ev3ram-candy-machine": Model(31313, "EV3 Candy Machine", CandyMachine,
                                  "ev3ram-candy-machine", {"D": "large", "1": "touch", "4": "color"},
                                  roles=CANDY_PORTS),
    "ev3ram-clock-2": Model(31313, "EV3 Clock 2.0", ClockTwo, "ev3ram-clock-2",
                                  {"A": "medium", "B": "large", "1": "touch"}, roles=CLOCK_PORTS),
    "droidbot-model-c": Model(45544, "DroidBot Model C", DroidBotModelC, "droidbot-model-c",
                              {"A": "medium", **BASE, "D": "medium", "1": "color", "2": "gyro",
                               "3": "color", "4": "touch"}, roles=MODEL_C_PORTS),
    "ev3ram-card-dispenser": Model(31313, "EV3 Card Dispenser", CardDispenser,
                                    "ev3ram-card-dispenser",
                                    {"C": "large", "D": "large", "1": "color", "2": "touch"},
                                    roles=DISPENSER_PORTS),
    "ev3ram-card-shuffler": Model(31313, "EV3 Card Shuffler", CardShuffler, "ev3ram-card-shuffler",
                                  {"A": "large", "D": "large", "4": "touch"}, roles=SHUFFLER_PORTS),
    "ev3ram-rudolph": Model(31313, "Rudolph the Reindeer", Rudolph, "ev3ram-rudolph",
                                  {"A": "large", "B": "medium", "D": "large", "1": "touch", "4": "infrared"}, roles=REINDEER_PORTS),
    "egg-decorator-core": Model(45544, "Egg Decorator Core", EggDecoratorCore,
                                "egg-decorator-core", {"A": "large", "B": "medium", "C": "large"},
                                roles=CORE_PORTS),
    "egg-decorator": Model(45544, "Egg Decorator", EggDecorator, "egg-decorator",
                           {"A": "medium", **BASE}),
    "formula-ev3": Model(31313, "Formula EV3 Race Car", FormulaEV3, "formula-ev3",
                         {"A": "medium", **BASE, "4": "infrared"}),
    "sk3tchbot": Model(31313, "SK3TCHBOT", Sk3tchBot, "sk3tchbot", BASE),
    "snatch3r": Model(31313, "SNATCH3R", Snatch3r, "snatch3r",
                      {"A": "medium", **BASE, "1": "touch", "4": "infrared"}),
    "lava-r3x": Model(31313, "LAVA R3X", LavaR3x, "lava-r3x",
                      {"A": "medium", **BASE, "1": "touch", "4": "infrared"}),
}
