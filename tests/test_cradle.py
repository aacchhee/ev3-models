"""One ball, an offset slider crank and a closed receiver. Offline only."""
from itertools import product
from math import sin, cos, asin, radians, sqrt
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python


def slider(deg):
    # A at the short dead centre, 40, 120 and 40 LDU.
    theta = radians(deg) + asin(16 / 32)
    return sqrt(48**2 - (16 + 16 * sin(theta))**2) - 16 * cos(theta)


class Bench(Simulator):
    def __init__(self, rate=1., radius=20, tilt=4, loss=0., fault="", lag=0., coast=0.):
        super().__init__({"button0": [(.1, 2), (.2, 0)], "touch1": [(2.8, 1), (3, 0), (4, 1)]})
        self.rate, self.fault = rate, fault
        self.radius = radius
        self.loss = loss
        self.tilt = radians(tilt)
        self.caught = 0
        self.ball = radius
        self.drop = 0
        self.reset = False
        self.lag, self.coast = lag, coast
        self.speed = 0

    def motor(self, ports, speeds, duration, power=False):
        super().motor(ports, speeds, duration, power)
        if "A" in ports:
            self.speed = speeds[0]
            self.ready = self.now + self.lag

    def advance(self, seconds):
        old = self.position["A"]
        moving = "A" in self.running
        start = self.now
        super().advance(seconds)
        angle = old + self.rate * (self.position["A"] - old)
        if moving and (self.lag or self.coast):
            # Many time slices can belong to one command.
            dt = max(0, self.now - max(start, self.ready))
            angle = old + self.rate * 10 * self.speed * dt
            if "A" not in self.running and self.now > self.ready:
                angle += self.coast
        self.position["A"] = angle
        # Only compressive contact. Ignore useful rolling inertia entirely.
        # Allow 1 mm vertical error and put the lip 1 mm too far forward.
        pad = max(0., slider(angle) - slider(0) - self.loss)
        if not self.caught:
            reach = pad + sqrt(self.radius**2 - 1)
            if self.fault != "missing":
                self.ball = max(self.ball, reach)
            if self.ball - self.radius * sin(self.tilt) > 41:
                self.drop += seconds
                if .5 * 9810 * self.drop**2 > 80:
                    self.caught = 1
        if self.caught and pad < .5:
            self.reset = True


class CradleTest(TestCase):
    @classmethod
    def setUpClass(cls):
        src = Path(__file__).resolve().parents[1] / "robots/ev3ram-table-tennis/single.py"
        cls.lesson = Lesson(from_python(src.read_text(), wrapper_module="studio"))

    def play(self, b, normal):
        result = Machine(self.lesson.program, b).run(75)
        self.assertTrue(result["complete"])
        self.assertFalse(b.running)
        self.assertEqual(b.position["B"], 0)
        self.assertEqual(b.position["D"], 0)
        self.assertEqual(result["display"]["0,10"][0].strip(), "Release 1")
        self.assertEqual(result["display"]["0,20"][0], "Wait outside" if normal else "Stop. Wait.")
        self.assertEqual(result["led"], "orange" if normal else "red")

    def test_cradle(self):
        self.assertTrue(self.lesson.compile().startswith(b"LEGO"))
        self.assertAlmostEqual(max(map(slider, range(361))) - slider(0), 34.255, places=2)
        for rate, radius, slope, loss in product((.65, 1.25), (19.7, 20.3), (2, 7), (0, 3)):
            for run in range(2):
                b = Bench(rate, radius, slope, loss)
                self.play(b, True)
                self.assertEqual(b.caught, 1)
                self.assertTrue(b.reset)
        # 48 mm inside, 1 mm width error, 2 mm offset on loading.
        self.assertLess(20.3 + 2, 47 / 2)
        # 3 g ball, 0.5 drag + uphill at 7 degrees. 4x load, 25 mm lever.
        self.assertLess(4 * .003 * 9.81 * (.5 + sin(radians(7))) * .025, .002)

    def test_guarded_game(self):
        for rate, lag, coast in product((.65, 1., 1.25), (0, .025, .05, .06), (0, 2)):
            with self.subTest(rate=rate, lag=lag, coast=coast):
                b = Bench(rate, 19.7, 7, 3, lag=lag, coast=coast)
                self.play(b, True)
                self.assertTrue(b.caught and b.reset)
        b = Bench()
        b.inputs["touch1"] = [(36, 1), (36.2, 0), (48, 1)]
        self.play(b, True)
        for t in (4.25, 4.9, 5.9, 6.4):
            b = Bench()
            b.inputs["touch1"] = [(2.8, 1), (3, 0), (4, 1), (t, 0)]
            self.play(b, False)

    def test_receiver(self):
        # 32 x 28 opening. Reject more than 1 degree fork error
        # or 0.25 degree movement of the separately strapped head.
        self.assertGreater(min((32-22)/2, (28-18)/2)
                           - 94.7*sin(radians(1)) - 160*sin(radians(.25)) - .5, 2)
        self.assertLess(32, 39.4)
        self.assertEqual(110-10-20, 80)
        self.assertEqual(150-10-40, 100)
        self.assertEqual(110-20-1, 89)
        self.assertGreater(31 + sqrt(19.7**2 - 1) - 41 - 19.7*sin(radians(7)), 7)

    def test_centre_must_be_fresh(self):
        b = Bench()
        b.inputs["button0"] = [(0, 2), (.15, 0)]
        b.inputs["touch1"] = [(2.8, 1), (3, 0), (4, 1)]
        self.play(b, False)
        self.assertEqual(b.position["A"], 0)
        b = Bench()
        b.inputs["button0"] = [(0, 2), (.04, 0), (.1, 2), (.2, 0)]
        self.play(b, True)

    def test_fixed_block(self):
        box, width, channel = 88, 50, 48
        self.assertEqual((box - width)/2, 19)
        for offset in (-1, 0, 1):
            self.assertGreater(channel/2 - 40.6/2 - abs(offset), 2.6)
        self.assertLess(channel/2 - 40.6/2 - 5, 0)

    def test_guarded_start_timeout(self):
        for centre in (0, 2, [(.1, 2)], [(10.1, 2), (10.3, 0)]):
            b = Bench()
            b.inputs.update(button0=centre, touch1=0)
            self.play(b, False)
            self.assertLess(b.now, 14)
            self.assertEqual(b.position["A"], 0)

    def test_no_shot(self):
        for inp in ({"touch1": [(2.8, 1)]}, {"touch1": 1}, {"touch1": 0}, {"touch1": [(2.8, 1), (3.7, 0)]},
                    {"touch1": [(47.25, 1)]}, {"touch1": [(2.8, 1), (2.84, 0)]}, {"remote4": [(4.9, 9)]},
                    {"button0": [(.1, 2), (.2, 0), (5, 2)]},
                    {"touch1": [(2.8, 1), (2.99, 0), (3.1, 1)]}):
            b = Bench()
            b.inputs.update(inp)
            self.play(b, False)
        for signal in ([(2.8, 1)], [(2.8, 1), (3, 0)], [(2.8, 1), (3, 0), (19, 1)]):
            b = Bench()
            b.inputs["touch1"] = signal
            self.play(b, False)
            self.assertEqual(b.position["A"], 0)
        for rate in (0, -.7, .08):
            self.play(Bench(rate), False)
        missing = Bench(fault="missing")
        self.play(missing, True)
        self.assertFalse(missing.caught)  # The screen only asks for inspection.

    def test_short_game_keeps_the_complete_drive(self):
        import csv
        import json
        from collections import Counter

        root = Path(__file__).resolve().parents[1]
        folder = root / "cad/licensed/geometry/models/ev3ram-table-tennis"
        robot = root / "robots/ev3ram-table-tennis"

        def poses(name):
            parts = {}
            for line in (folder / name).read_text().splitlines():
                if line.startswith("0 !BRICKSTUDIO ID "):
                    key = int(line.split()[-1])
                elif line.startswith("1 "):
                    self.assertNotIn(key, parts)
                    parts[key] = line
            return parts

        steps = json.loads((folder / "plan.json").read_text())["steps"]
        omitted = {key for step in steps[184:188] + steps[252:329] for key in step["refs"]}
        self.assertEqual(len(omitted), 83)
        full = poses("model.ldr")
        short = poses("short.ldr")
        self.assertEqual(short, {k: v for k, v in full.items() if k not in omitted})
        self.assertTrue({244, 308, 42, 49, 251, 301, 253, 299, 56, 53} <= short.keys())

        def quantities(name):
            with (robot / name).open() as stream:
                return Counter({x["design"]: int(x["quantity"]) for x in csv.DictReader(stream)})

        removed = Counter(full[k].split()[-1][:-4] for k in omitted)
        pieces = quantities("short-parts.csv")
        self.assertEqual(quantities("parts.csv"), pieces + removed)
        self.assertEqual(sum(pieces.values()), 292 + 5)
        self.assertGreater(.298 - .074 * 9.81 * .266 - .028 - .011, .06)
