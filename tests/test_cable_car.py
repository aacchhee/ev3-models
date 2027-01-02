"""Run the trip with an estimated car on a line between two stops."""
from functools import cache
from math import pi
from pathlib import Path
from unittest import TestCase
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator

SOURCE = Path(__file__).parents[1] / "robots/cable-car/shuttle.py"


@cache
def program():
    return from_python(SOURCE.read_text(), wrapper_module="studio")


class Car(Simulator):
    """Port 3 is at the positive end. The motor starts late, the tyre slips a little."""
    def __init__(self, start=0, late=.1, rate=15.6, slip=.05, blocked=False, centre=()):
        super().__init__({"button0": [[.1, 2], [.3, 0], *centre]})
        self.where, self.late, self.rate, self.slip = start, late, rate, slip
        self.blocked, self.begun, self.furthest = blocked, 0, 0

    def motor(self, ports, speeds, duration, power=False):
        assert not power, "Fixed power does not hold the speed on the climb"
        self.begun = self.now + self.late
        super().motor(ports, speeds, duration, power)

    def advance(self, seconds):
        before = self.position["A"]
        speed = self.running.get("A", (0,))[0]
        super().advance(seconds)
        time = 0 if self.blocked else min(seconds, max(0, self.now - self.begun))
        self.position["A"] = before + speed * self.rate * time
        self.where -= speed * self.rate * time * 56 * pi / 360 * (1 - self.slip)
        self.furthest = max(self.furthest, abs(self.where))

    def read(self, kind, port=0):
        if kind == "touch":
            return int(self.where * {1: -1, 3: 1}[port] >= 504)
        return super().read(kind, port)


class CableCarTests(TestCase):
    def trip(self, **settings):
        car = Car(**settings)
        result = Machine(program(), car).run(90)
        self.assertTrue(result["complete"])
        self.assertFalse(car.running)
        return car, [e for e in result["events"] if e[1] == "move"]

    def test_both_ends(self):
        for start in (-60, 0, 60):
            for late in (0, .1):
                for rate, slip in ((10, 0), (15.6, .15)):
                    with self.subTest(start=start, late=late, rate=rate, slip=slip):
                        car, moves = self.trip(start=start, late=late, rate=rate, slip=slip)
                        self.assertEqual(len(moves), 2)
                        self.assertLessEqual(car.where, -504)
                        self.assertLess(car.furthest, 504 + 10)

    def test_stops(self):
        car, moves = self.trip(blocked=True)
        self.assertEqual(len(moves), 1)
        self.assertLess(car.now, 1)
        car, moves = self.trip(centre=[[2, 2]])
        self.assertEqual(len(moves), 1)
        self.assertLess(car.now, 2.1)
        # A missed stop ends the trip on the count of wheel turns.
        car, moves = self.trip(start=-400, slip=.3)
        self.assertEqual(len(moves), 1)
