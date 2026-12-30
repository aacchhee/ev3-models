"""Twelve LEGO 31313 bonus builds in Robotsquare's collection."""

from types import MappingProxyType

from model_base import BASE, Mechanism, Model, rock, travel
from robot import Robot, command


class Rac3r(Robot):
    """Steering is on A. The rear wheel pair only receives straight commands."""

    @command
    def steer(self, degrees):
        self.motor("A", degrees=travel(degrees, 15), speed=15 if degrees > 0 else -15)

    @command
    def drive(self, seconds=None, *, speed=25, degrees=None, rotations=None):
        super().drive(seconds, speed=speed, degrees=degrees, rotations=rotations)


class FrontFirst(Robot):
    """The sensor and the tool face against the motors' positive direction.

    Forward power is therefore negative. Plain drive() and motors() keep the motors' own direction.
    """

    ratio = -1

    @command
    def go(self, seconds=0.2, *, speed=15):
        """Drive straight. Positive speed goes toward the infrared sensor."""
        self._drive_wheels(seconds, speed=speed)


class Robodoz3r(FrontFirst):
    """The blade is the front. C drives the left track by calculation."""

    def __init__(self):
        super().__init__("CB")

    @command
    def try_tool(self):
        # Both red cranks point straight up. By calculation the blade is on the floor at 25 degrees.
        rock(self, "A", 15)


class Bobb3e(FrontFirst):
    """The forks are the front. A real build drove brick end first at positive motor speed.

    Seen from the screen, B is on the left.
    """

    def __init__(self):
        super().__init__("BC")

    @command
    def try_tool(self):
        rock(self, "A", 40)


class Dinor3x(FrontFirst):
    """The head is the front. B drives the left legs. Set the cranks half a turn apart first.

    By calculation the feet on the floor then move toward the head at positive power.
    Start with the jaw closed. Positive power on A lifts it by calculation.
    """

    @command
    def open_jaw(self):
        self.motor("A", degrees=45, speed=-15)

    @command
    def close_jaw(self):
        self.motor("A", degrees=45, speed=15)


class Ev3d4(FrontFirst):
    """The display and the sensors are the front. C drives the left wheel by calculation."""

    def __init__(self):
        super().__init__("CB")

    @command
    def engage(self):
        self.led("orange")

    @command
    def held(self):
        self.wait(0.1)

    @command
    def release(self):
        self.led("off")

    @command
    def scan(self):
        rock(self, "A", 20)


class Ev3meg(FrontFirst):
    """The display and both sensors are the front. C drives the left wheel by calculation."""

    def __init__(self):
        super().__init__("CB")


class Kraz3(FrontFirst):
    """The display and the infrared sensor are the front. C drives the left track by calculation."""

    def __init__(self):
        super().__init__("CB")

    @command
    def wag(self):
        rock(self, "A", 30)


class MrB3am(Mechanism):
    @command
    def feed(self):
        # The gears turn the tyres five times slower. This moves a beam by one hole.
        self.motor("A", degrees=106, speed=15)


class Plott3r(Mechanism):
    @command
    def test_axes(self):
        # Remove the pen. A moves the carriage, B turns the pen lift, C feeds the paper.
        # 25 degrees on B are too few to lift the pen. That takes half a turn.
        # Check each axis separately and return before the next.
        rock(self, "A", 15)
        rock(self, "B", 25)
        rock(self, "C", 30)


class Wack3m(Mechanism):
    @command
    def paddle(self, number):
        if type(number) is not int or not 1 <= number <= 3:
            raise ValueError("choose paddle 1, 2 or 3")
        # The 12:36 gears of the centre need 38 degrees before the target moves.
        # Both strokes lift about 11 mm by calculation. The target tops out at 187.
        rock(self, "CAB"[number - 1], 90 if number == 2 else 25)


class Sh3llGame(Mechanism):
    """Empty setup checks. See robots/sh3ll-game/shuffle.py for the supervised game."""

    roles = MappingProxyType(dict(lift="A", left_bar="B", right_bar="C", touch=1, infrared=4))

    def _index(self, port):
        # The cup trails the bar by about 57 degrees. Back away to park parallel.
        self.motor(port, degrees=237, speed=8)
        self.wait(0.2)
        self.motor(port, degrees=57, speed=-8)
        self.wait(0.25)

    @command
    def swap_left(self):
        self._index(self.roles["left_bar"])

    @command
    def swap_right(self):
        self._index(self.roles["right_bar"])

    @command
    def try_lift(self):
        rock(self, self.roles["lift"], 15)


class El3ctricGuitar(Mechanism):
    def motor(self, *args, **kwargs):
        raise ValueError("the fret indicator is input only")


_PAIR = {"A": "medium", **BASE}
_REMOTE = {**_PAIR, "4": "infrared"}
_ALL = {**_PAIR, "1": "touch", "3": "color", "4": "infrared"}
BONUS_MODELS = {
    "rac3r": Model(31313, "RAC3R", Rac3r, "rac3r", _REMOTE),
    "robodoz3r": Model(31313, "ROBODOZ3R", Robodoz3r, "robodoz3r", {**_REMOTE, "1": "touch"}),
    "bobb3e": Model(31313, "BOBB3E", Bobb3e, "bobb3e", _REMOTE),
    "dinor3x": Model(31313, "DINOR3X", Dinor3x, "dinosaur", {**_REMOTE, "1": "touch"}),
    "ev3d4": Model(31313, "EV3D4", Ev3d4, "droid", _ALL, "A13"),
    "ev3meg": Model(31313, "EV3MEG", Ev3meg, "ev3meg", {**_PAIR, "3": "color", "4": "infrared"}, "A"),
    "kraz3": Model(31313, "KRAZ3", Kraz3, "kraz3", _ALL),
    "mr-b3am": Model(31313, "MR. B3AM", MrB3am, "mr-b3am", {"A": "medium", "3": "color"}),
    "plott3r": Model(31313, "PLOTT3R", Plott3r, "plott3r", _PAIR),
    "wack3m": Model(31313, "WACK3M", Wack3m, "wack3m", {**_REMOTE, "1": "touch"}),
    "sh3ll-game": Model(31313, "SH3LL Game", Sh3llGame, "sh3ll-game", {**_REMOTE, "1": "touch"}, "14"),
    "el3ctric-guitar": Model(31313, "EL3CTRIC GUITAR", El3ctricGuitar, "guitar",
                             {"D": "medium", "1": "touch", "4": "infrared"}, "D"),
}
