"""Exercise the actual lessons with separate motor, tyre, gyro and tape states."""
import cmath
import math
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from models import PROFILES
from tests.test_profiles import snippet

KEY = "one-motor-rover"
ROOT = Path(__file__).parents[1] / "robots" / KEY
MM = math.pi * 56 / 1080
TRACK = 130.88


class Floor(Simulator):
    """Loaded first-order shaft, shifting loss, independent two-wheel odometry.

    Inputs are physical assumptions, never instructions to the lesson.
    Right is positive y. The optical spot is 43 mm ahead of the wheel line.
    """

    def __init__(self, **inputs):
        super().__init__({"button0": [[.1, 3], [.3, 0]], **inputs})
        self.pose = self.theta = self.velocity = self.side = self.lost = 0
        self.left = self.right = self.peak = self.turns = self.shaft = 0
        self.path = []
        self.still = 10

    def log(self, *event):
        self.trace.append([self.now, *event])

    @property
    def spot(self):
        return self.pose + 43 * cmath.exp(1j * self.theta)

    def read(self, kind, port=0):
        if kind == "angle":
            if self.running:
                raise AssertionError("Brake before waiting for gyro feedback.")
            yaw = math.degrees(self.theta) if not self.inputs.get("frozen") else 0
            return round(yaw + self.now * self.inputs.get("drift", 0))
        if kind == "reflection":
            reading = 12 if -20 < self.spot.imag < 0 else 72
            return self.inputs.get("light", reading)
        return super().read(kind, port)

    def advance(self, seconds):
        duty = self.running.get("B", (0,))[0]
        # 6 duty points lost to drag and a 30 ms time constant under load.
        speed = math.copysign(max(0, abs(duty) - self.inputs.get("drag", 6)) * self.inputs.get("gain", 10), duty)
        if self.inputs.get("disabled"):
            speed = 0
        tau = .03 if duty else .012
        velocity = speed + (self.velocity - speed) * math.exp(-seconds / tau)
        delta = speed * seconds + (self.velocity - velocity) * tau
        self.velocity = velocity
        before = self.position["B"]
        super().advance(seconds)
        self.position["B"] = before + delta
        self.shaft += abs(delta)
        if abs(delta) > 1e-6:
            sign = 1 if delta > 0 else -1
            if sign != self.side:
                self.side = sign
                pickup = self.inputs.get("pickup", (60, 60))
                self.lost = pickup[self.turns % len(pickup)]
                self.turns += 1
            travel = max(0, abs(delta) - self.lost) * MM * (1 - self.inputs.get("slip", 0))
            self.lost = max(0, self.lost - abs(delta))
            if self.inputs.get("miss") == self.turns or self.turns in self.inputs.get("lost_shifts", ()):
                travel = 0
            coast = self.inputs.get("coasting", (0,))
            passive = travel * coast[(self.turns - 1) % len(coast)]
            if self.turns in self.inputs.get("double", ()):
                passive = travel
            left, right = (travel, passive) if sign > 0 else (passive, travel)
            self.left += left
            self.right += right
            angle = (left - right) / TRACK
            length = (left + right) / 2
            if angle:
                length *= math.sin(angle / 2) / (angle / 2)
            self.pose += length * cmath.exp(1j * (self.theta + angle / 2))
            self.theta += angle
            self.peak = max(self.peak, abs(self.spot.imag))
        self.still = 0 if duty else self.still + seconds
        if self.still >= .059 and self.still - seconds < .059:
            self.path.append((self.pose, math.degrees(self.theta), self.left, self.right))


def execute(name, settings=None, root=ROOT, **inputs):
    source = (root / (name + ".py")).read_text()
    for current, value in (settings or {}).items():
        if current not in source:
            raise ValueError(current)
        source = source.replace(current, value)
    program = from_python(source, wrapper_module="studio")
    if not Lesson(program).compile().startswith(b"LEGO"):
        raise ValueError("Invalid image")
    sim = Floor(**inputs)
    result = Machine(program, sim).run(140)
    if not result["complete"] or sim.running:
        raise ValueError("The program must finish and brake.")
    sim.count = next(int(t[0]) for t in sim.screen.values() if t[0].isdigit())
    return sim


class RoverTests(TestCase):
    def test_roles(self):
        cls = PROFILES[KEY].configure(selector="A", floor=1, heading=4)
        self.assertEqual(cls.profile.wiring, {"A": "large", "1": "color", "4": "gyro"})
        self.assertEqual(snippet(cls, ["r.try_selector()"]).motor_mask, 1)
        with self.assertRaises(ValueError):
            PROFILES[KEY].configure(floor=2, heading=2)

    def test_square(self):
        for params in ({}, {"pickup": (49, 76, 61, 79), "coasting": (.06, .10, .08)}):
            settings = {"coast = 0": "coast = 8"} if params else {}
            sim = execute("square", settings, **params)
            self.assertEqual(sim.count, 52)
            self.assertLess(abs(sim.pose), 25)
            start = yaw = 0
            for last in range(12, 52, 13):
                line, angle, *_ = sim.path[last-1]
                self.assertAlmostEqual(abs(line - start), 117, delta=15)
                self.assertAlmostEqual(angle, yaw, delta=3)
                start, heading, *_ = sim.path[last]
                self.assertAlmostEqual(heading - angle, 90, delta=5)
                yaw += 90
        self.assertLess(execute("square", coasting=(.18,)).count, 13)

    def test_switching(self):
        for pairs in (3, 6, 12):
            sim = execute("switch", {"pairs = 12": f"pairs = {pairs}"}, pickup=(45, 79, 63, 86))
            self.assertEqual(sim.count, pairs * 2)
            self.assertAlmostEqual(sim.pose.real, 147, delta=15)
            left = right = 0
            for i, (_, _, l, r) in enumerate(sim.path):
                self.assertEqual(l - left > r - right, i % 2 == 0)
                self.assertGreater(max(l-left, r-right), 5)
                left, right = l, r
        self.assertEqual(execute("switch", {"pairs = 12": "pairs = 0"}).shaft, 0)

    def test_stripe(self):
        sim = execute("line", coasting=(.02, .08), pickup=(55, 76))
        self.assertEqual(sim.count, 32)
        self.assertLess(sim.peak, 10)
        self.assertGreater(sim.pose.real, 190)
        for level in (12, 72):
            sim = execute("line", light=level)
            self.assertEqual(sim.count, 5)
            self.assertEqual(sim.theta > 0, level < 35)

    def test_reseat(self):
        for name, n in (("line", 32), ("switch", 24), ("square", 52)):
            for shift in (1, 2, 7):
                sim = execute(name, miss=shift, pickup=(48, 80, 62), drag=9)
                self.assertEqual(sim.count, n, (name, shift, sim.count))
                if name == "switch":
                    self.assertAlmostEqual(sim.pose.real, 147, delta=15)
                elif name == "square":
                    self.assertLess(abs(sim.pose), 25)
                    self.assertAlmostEqual(math.degrees(sim.theta), 360, delta=2)
                else:
                    self.assertLess(sim.peak, 10)
                    self.assertGreater(sim.pose.real, 190)

    def test_no_reverse_without_clearance(self):
        for name in ("line", "switch", "square"):
            for slack in (0, 12, 39):
                for shift in (1, 2):
                    settings = {"left_slack = 60": f"left_slack = {slack}",
                                "right_slack = 60": f"right_slack = {slack}"}
                    sim = execute(name, settings, pickup=(slack,), miss=shift)
                    self.assertEqual(sim.turns, shift, (name, slack, shift))
                    self.assertEqual(sim.count, shift - 1)
                    self.assertEqual(min(sim.right, sim.left), 0)
            sim = execute(name, {"left_min = 50" if name == "line" else "right_min = 50":
                               "left_min = 12" if name == "line" else "right_min = 12"},
                          pickup=(60, 12), miss=1)
            self.assertEqual(sim.turns, 1)
            self.assertEqual(sim.count, 0)

    def test_stand_at_low_power(self):
        for drag in (6, 9, 12):
            sim = execute("switch", {"stand = False": "stand = True"},
                          frozen=True, drag=drag, gain=8)
            self.assertEqual(sim.count, 12)
            self.assertAlmostEqual(sim.shaft, 1980, delta=42)

    def test_loaded_corners(self):
        for coast, drag, gain in [(8, 9, 8), (12, 6, 10)]:
            sim = execute("square", {"coast = 0": f"coast = {coast}"}, coasting=(coast/100,),
                          slip=.02, drag=drag, gain=gain, pickup=(44, 100, 53, 93), miss=2)
            self.assertEqual(sim.count, 52)
            self.assertLess(abs(sim.pose), 25)
            self.assertAlmostEqual(math.degrees(sim.theta), 360, delta=2)

    def test_stop(self):
        for name in ("line", "switch", "square"):
            for inputs in (dict(disabled=True), dict(drift=4), dict(frozen=True),
                           dict(button0=[[.1, 3], [.3, 0], [1.55, 2]])):
                self.assertEqual(execute(name, **inputs).count, 0)
            for inputs in (dict(lost_shifts=(2,4)), dict(double=(2,4))):
                sim = execute(name, **inputs)
                self.assertGreater(sim.shaft, 160)
                self.assertEqual(sim.count, 1)
                events = [e for e in sim.trace if e[1] in ("power", "stop")]
                self.assertEqual(events[-1][1], "stop")
                self.assertTrue(all(e[2] == "B" for e in events))
                self.assertTrue(all(0 < abs(e[3][0]) <= 38 for e in events if e[1] == "power"))

    def test_stand_and_restart(self):
        sim = execute("switch", {"stand = False": "stand = True"}, frozen=True)
        self.assertEqual(sim.count, 12)
        self.assertAlmostEqual(sim.shaft, 1980, delta=42)
        self.assertEqual(execute("switch", {"HEADING = 2": "HEADING = 3"}).shaft, 0)
        self.assertEqual(execute("switch", miss=2).count, 24)
        self.assertEqual(execute("switch").count, 24)
