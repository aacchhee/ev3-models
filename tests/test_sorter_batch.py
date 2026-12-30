"""Feed the Studio program real queue order and moving, independent shaft feedback."""

from math import cos, hypot, radians, sqrt
from pathlib import Path
from unittest import TestCase

from ev3libs.compiler import build
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator


TEXT = (Path(__file__).resolve().parents[1] / "robots/color-sorter/batch.py").read_text()
PROGRAM = from_python(TEXT, wrapper_module="studio")
BATCHES = ((5, 3, 2, 4, 2, 5), (4, 3, 4, 2, 5))


def landing(friction):
    """Centre over the end of the exit ramp to the lined floor, in mm and s."""
    # Chute axes from 192. The first sample starts against 318 at z=-121.
    # Its centre travels from -101 to -179 before losing support.
    a = 9810 * (0.6 - 0.8 * friction)
    speed = sqrt(2 * a * 78 * .4)
    y = -169.943 - .8 * 69 + .6 * 179
    z = -24 + .6 * 69 + .8 * 179
    fall = (110 - y) * .4 - 6
    flight = (sqrt((.6 * speed)**2 + 2 * 9810 * fall) - .6 * speed) / 9810
    return .4 * z + .8 * speed * flight, speed / a + flight


class Hopper(Simulator):
    """Separate physical samples from the readings. Witness only a new correct catch."""

    def __init__(self, batches=BATCHES, error=0, fault="", friction=.4):
        super().__init__()
        self.fault, self.error, self.friction = fault, error, friction
        self.queue, self.landings, self.strokes = [], [], []
        self.samples = iter(shade for batch in batches for shade in batch)
        self.buttons = iter(key for batch in batches for value in
                            [2, 2] * len(batch) + [3] + [2] * len(batch) for key in (0, 0, value))
        self.ready, self.observed, self.sample = True, 0, None

    def read(self, kind, port=0):
        if kind == "touch":
            if port != 1:
                raise ValueError(port)
            if self.fault == "no home" or (self.fault == "miss" and self.landings):
                return 0
            return int(abs(self.position["D"]) <= 2.01 or self.fault == "stuck")
        if kind == "button":
            key = next(self.buttons, 0)
            if key == 2 and self.sample is not None:
                self.queue.append(self.sample)
                self.sample = None
            if key == 2 and self.screen.get("0,20", [""])[0] == "One? Centre":
                if len(self.landings) != self.observed + 1 or self.landings[-1][0] != self.landings[-1][1]:
                    return 1
                self.observed += 1
            return key
        if kind == "color":
            if port != 3:
                raise ValueError(port)
            if self.sample is None:
                self.sample = next(self.samples)
            elif self.fault == "changing":
                return 0
            return self.sample
        return super().read(kind, port)

    def motor(self, ports, speeds, duration, power=False):
        self.strokes.append((ports, speeds[0]))
        if self.fault == "disabled" or (ports == "A" and self.fault == "jam"):
            return
        if ports == "D" and speeds[0] < 0 and self.fault == "interrupted":
            duration *= .25
        super().motor(ports, speeds, duration, power)

    def stop(self, ports):
        for p in ports:
            if p in self.running:
                self.position[p] += self.error
        super().stop(ports)

    def advance(self, seconds):
        super().advance(seconds)
        # One occupied pocket. Refill only when the following piece can slide down.
        rise = max(0, -20 * cos(radians(self.position["A"])) - 2)
        if rise < 1:
            self.ready = True
        if self.queue and self.ready and rise > 11:
            self.ready = False
            if self.fault == "bridge":
                return
            shade = self.queue.pop(0)
            z, seconds_to_land = landing(self.friction)
            x = self.position["D"] / 3
            # Find the opening from the measured shaft, never from the chosen bin.
            half_diagonal = hypot(23.2, 16) / 2
            for i, centre in enumerate((6, 54, 102, 150)):
                if (abs(x - centre) + half_diagonal < 22 and abs(z - 100) + half_diagonal < 60
                        and seconds_to_land < .5):
                    self.landings.append((shade, i + 2))


class SorterBatch(TestCase):
    def play(self, **options):
        hopper = Hopper(**options)
        result = Machine(PROGRAM, hopper).run(240)
        self.assertTrue(result["complete"])
        self.assertFalse(hopper.running)
        return hopper

    def test_connections_and_rbf(self):
        image, ports = build(PROGRAM).compile_with_ports()
        self.assertEqual(image[:4], b"LEGO")
        self.assertEqual(set(ports.devices), set("AD13"))
        self.assertFalse(ports.mismatch(dict(A=8, D=7, **{"1": 16, "3": 29})))
        self.assertTrue(ports.mismatch(dict(A=8, D=7, **{"1": 29, "3": 16})))

    def test_aliased_ports_stop_before_reading_or_moving(self):
        for name, alias in [('BELT = "D"', 'BELT = "A"'), ("SCANNER = 3", "SCANNER = 1")]:
            with self.subTest(alias=alias):
                h = Hopper()
                program = from_python(TEXT.replace(name, alias), wrapper_module="studio")
                self.assertTrue(Machine(program, h).run(10)["complete"])
                self.assertEqual(h.screen["0,0"][0], "Check ports")
                self.assertFalse(h.strokes)

    def test_two_batches(self):
        for error in (-2, -1, 0, 1, 2):
            for friction in (.20, .55):
                with self.subTest(error=error, friction=friction):
                    h = self.play(error=error, friction=friction)
                    self.assertEqual(h.landings, [(v, v) for batch in BATCHES for v in batch])
                    self.assertFalse(h.queue)
                    self.assertEqual(h.observed, 11)
                    self.assertEqual(h.screen["0,0"][0], "Home")
                    for p in "AD":
                        self.assertLessEqual(abs(h.position[p]), 2.01)

    def test_rejection_clears_the_run_prompt(self):
        h = self.play(batches=((3, 4, 7),))
        self.assertFalse(h.strokes)
        self.assertEqual([line[0] for line in h.screen.values()], ["Reject. Empty."])

    def test_no_blind_retry(self):
        for fault in ("disabled", "jam", "miss", "stuck", "interrupted", "no home", "bridge", "changing"):
            with self.subTest(fault=fault):
                h = self.play(fault=fault)
                self.assertLessEqual(len(h.landings), 1)
                self.assertLessEqual(sum(p == "A" and v > 0 for p, v in h.strokes), 1)
                self.assertEqual(h.observed, 0)
                self.assertNotEqual(h.screen.get("0,0", [""])[0], "Home")
                if fault in ("disabled", "jam", "stuck", "no home", "bridge", "changing"):
                    self.assertFalse(h.landings)
        for shade in (0, 1, 6, 7):
            self.assertFalse(self.play(batches=((2, shade),)).strokes)
        self.assertFalse(self.play(error=3).landings)
        self.assertFalse(self.play(batches=((2,) * 7,)).strokes)
