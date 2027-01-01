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
TRACK = 128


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
            if self.inputs.get("read_lag"):
                self.advance(self.inputs["read_lag"])
            yaw = math.degrees(self.theta) if not self.inputs.get("frozen") else 0
            if self.turns == self.inputs.get("freeze_shift"):
                yaw = max(-1, min(yaw, 1))
            return round(yaw + self.now * self.inputs.get("drift", 0))
        if kind == "reflection":
            reading = 12 if -20 < self.spot.imag < 0 else 72
            return self.inputs.get("light", reading)
        return super().read(kind, port)

    def motor(self, ports, speeds, duration, power=False):
        if "B" not in self.running:
            self.start_at = self.now + self.inputs.get("startup", 0)
        super().motor(ports, speeds, duration, power)

    def advance(self, seconds):
        duty = self.running.get("B", (0,))[0]
        # 6 duty points lost to drag and a 30 ms time constant under load.
        speed = math.copysign(max(0, abs(duty) - self.inputs.get("drag", 6)) * self.inputs.get("gain", 10), duty)
        # A brake starts the delay afresh. Neither tyre receives phantom travel.
        if duty and self.now < self.start_at - 1e-8:
            delay = self.start_at - self.now
            if delay < seconds - 1e-8:
                self.advance(delay)
                self.advance(seconds - delay)
                return
            speed = 0
        if self.inputs.get("disabled"):
            speed = 0
        tau = .03 if duty else .012
        velocity = speed + (self.velocity - speed) * math.exp(-seconds / tau)
        delta = speed * seconds + (self.velocity - velocity) * tau
        if self.inputs.get("hard_brake"):
            velocity, delta = speed, speed * seconds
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
            # On a secured support the tyres turn clear of the floor.
            if self.inputs.get("supported", self.inputs.get("stand", False)):
                left, right = 0, 0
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
    edits = {}
    if name == "switch" and not inputs.get("stand"):
        edits["stand = True"] = "stand = False"
    if inputs.get("measured"):
        edits.update({"left_min = 0": "left_min = 41", "right_min = 0": "right_min = 41"})
    for current, value in {**edits, **(settings or {})}.items():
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
        # A 128 mm track needs 1505 degrees at 18% coast, just inside
        # the bound without slip. With 2% slip even 18% exceeds it.
        self.assertEqual(execute("square", coasting=(.18,)).count, 52)
        self.assertLess(execute("square", coasting=(.18,), slip=.02).count, 13)
        self.assertLess(execute("square", coasting=(.20,)).count, 13)

    def test_square_drift_before_motion(self):
        for drift in (-1, -.5, .5, 1):
            sim = execute("square", drift=drift)
            self.assertEqual((sim.shaft, sim.turns, sim.count), (0, 0, 0))
            self.assertIn("Gyro moved", [t[0] for t in sim.screen.values()])
        # Sampling lag must not add a second fixed wait to the stillness test.
        sim = execute("square", read_lag=.02, drift=.5)
        self.assertEqual(sim.shaft, 0)
        self.assertLess(sim.now, 10)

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
                sim = execute(name, miss=shift, measured=True, pickup=(48, 80, 62), drag=9)
                self.assertEqual(sim.count, n, (name, shift, sim.count))
                if name == "switch":
                    self.assertAlmostEqual(sim.pose.real, 147, delta=15)
                elif name == "square":
                    self.assertLess(abs(sim.pose), 25)
                    self.assertAlmostEqual(math.degrees(sim.theta), 360, delta=2)
                else:
                    self.assertLess(sim.peak, 10)
                    self.assertGreater(sim.pose.real, 190)

    def test_retry_after_recurring_delays(self):
        for name, expected in (("line", 32), ("switch", 24), ("square", 52)):
            for delay in (.016, .02, .03):
                params = dict(drag=0, gain=8, hard_brake=True, measured=True,
                              startup=delay, miss=1)
                resumed = execute(name, **params)
                self.assertEqual(resumed.count, expected, (name, delay))
                refused = execute(name, lost_shifts=(3,), **params)
                self.assertEqual((refused.turns, refused.count), (3, 0))

    def test_late_square_shift(self):
        for delay, shift, coast in ((.02, 18, 0), (.015, 18, 0), (.03, 17, 12),
                                    (.02, 28, 6), (.016, 40, 12)):
            sequence = (60,) * (shift - 1) + (100,) + (60,) * 52
            sim = execute("square", {"coast = 0": f"coast = {coast}"},
                          pickup=sequence, slip=.02, coasting=(coast / 100,),
                          measured=True, drag=0, gain=8, hard_brake=True, startup=delay)
            self.assertEqual(sim.count, 52, (delay, shift, coast))
            self.assertAlmostEqual(math.degrees(sim.theta), 360, delta=2)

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
            sim = execute(name, {"left_min = 0" if name == "line" else "right_min = 0":
                               "left_min = 12" if name == "line" else "right_min = 12"},
                          pickup=(60, 12), miss=1)
            self.assertEqual(sim.turns, 1)
            self.assertEqual(sim.count, 0)

    def test_no_unmeasured_reverse(self):
        for name in ("line", "switch", "square"):
            sim = execute(name, miss=1)
            self.assertEqual((sim.count, sim.turns), (0, 1))
            bad = execute(name, {"left_min = 0": "left_min = 61"})
            self.assertEqual(bad.shaft, 0)

    def test_frozen_mid_turn(self):
        sim = execute("square", freeze_shift=13, measured=True)
        self.assertEqual((sim.count, sim.turns), (12, 13))
        self.assertLess(sim.position["B"], 205)

    def test_restart_after_brake(self):
        for delay in (.03, .06, .1):
            for name, count in (("switch", 24), ("line", 32), ("square", 52)):
                sim = execute(name, startup=delay)
                self.assertEqual(sim.count, count)
                if name == "square":
                    self.assertLess(abs(sim.pose), 25)
                    self.assertAlmostEqual(math.degrees(sim.theta), 360, delta=2)
                elif name == "line":
                    self.assertLess(sim.peak, 10)
                    self.assertGreater(sim.pose.real, 190)
                else:
                    self.assertAlmostEqual(sim.pose.real, 147, delta=15)
            self.assertEqual(execute("switch", stand=True, startup=delay).count, 12)
            self.assertEqual(execute("switch", measured=True, startup=delay, miss=2).count, 24)

    def test_partial_start(self):
        # The first 20 ms may yield a few degrees but too little progress
        # to keep up with the repeated braking and sensor delays.
        for delay in (.01, .012):
            for name, count in (("switch", 24), ("line", 32), ("square", 52)):
                cal = {side + "_slack = 60": side + "_slack = 62" for side in ("left", "right")}
                sim = execute(name, cal, startup=delay, read_lag=.005, hard_brake=True,
                              drag=4, gain=8, measured=True)
                self.assertEqual(sim.count, count)

    def test_pickup_before_first_gyro_degree(self):
        for clearance in (39, 40):
            for name, count in (("switch", 24), ("line", 32), ("square", 52)):
                settings = {"left_slack = 60": "left_slack = 50",
                            "left_min = 0": "left_min = 37",
                            "right_min = 0": f"right_min = {clearance}"}
                if name != "line":
                    settings["coast = 0"] = "coast = 12"
                sim = execute(name, settings, hard_brake=True, pickup=(90,) + (60,)*53,
                              gain=8, drag=4, coasting=(.12,), slip=.02)
                self.assertEqual(sim.count, count)
                self.assertGreater(sim.path[0][2] + sim.path[0][3], 5)

    def test_stand_motion_and_loss_after_pickup(self):
        for delay in (0, .02):
            # The same stand program on a secured frame and on the floor.
            for secured in (True, False):
                sim = execute("switch", stand=True, supported=secured, read_lag=delay)
                if secured:
                    self.assertEqual(sim.count, 12)
                    self.assertEqual(sim.pose, 0)
                else:
                    self.assertEqual(sim.count, 0)
                    self.assertLess(abs(sim.pose), 12)
            short = execute("switch", {"pairs = 12": "pairs = 3"},
                            freeze_shift=1, read_lag=delay)
            self.assertEqual(short.count, 0)
            self.assertLess(short.shaft, 230)
            self.assertLess(abs(short.pose), 15)

    def test_frozen_tape_correction(self):
        for delay in (0, .02):
            for light in (12, 72):
                sim = execute("line", freeze_shift=1, light=light, read_lag=delay)
                self.assertEqual(sim.count, 0)
                self.assertLess(sim.shaft, 190 if delay else 170)
                self.assertLess(abs(math.degrees(sim.theta)), 9.4 if delay else 8)

    def test_coast_ruler(self):
        for k, length in ((0, 147), (3, 156), (6, 166), (9, 176), (12, 187)):
            sim = execute("switch", {"pairs = 12": "pairs = 3"}, coasting=(k/100,))
            self.assertEqual(sim.count, 6)
            self.assertAlmostEqual((sim.left + sim.right)/2, length, delta=4)

    def test_coast_calibration_after_late_pickup(self):
        settings = {"pairs = 12": "pairs = 3", "coast = 0": "coast = 12",
                    "left_slack = 60": "left_slack = 73", "right_slack = 60": "right_slack = 73"}
        for coast, length in ((0, 115), (3, 122), (6, 130), (9, 138), (12, 147)):
            sim = execute("switch", settings, coasting=(coast / 100,), slip=.02,
                          pickup=(85.4, 75, 60, 55))
            self.assertEqual(sim.count, 6)
            self.assertAlmostEqual((sim.left + sim.right) / 2, length, delta=4)

    def test_one_degree_stand_start(self):
        # Each pulse spends most of its time taking up load before moving.
        # Display pauses and gyro calls still count toward the total timeout.
        for delay, gain, drag in [(.014, 8, 3), (.015, 9, 0)]:
            sim = execute("switch", stand=True, hard_brake=True, read_lag=.02,
                          startup=delay, gain=gain, drag=drag)
            self.assertEqual(sim.count, 12)
            self.assertLess(sim.now, 125)
            self.assertAlmostEqual(sim.shaft, 1872, delta=42)
            self.assertEqual(sim.pose, 0)

    def test_stand_at_low_power(self):
        for drag in (6, 9, 12):
            sim = execute("switch", stand=True,
                          frozen=True, drag=drag, gain=8)
            self.assertEqual(sim.count, 12)
            self.assertAlmostEqual(sim.shaft, 1872, delta=42)

    def test_loaded_corners(self):
        for coast, drag, gain in [(8, 9, 8), (12, 6, 10)]:
            sim = execute("square", {"coast = 0": f"coast = {coast}"}, coasting=(coast/100,),
                          slip=.02, drag=drag, gain=gain, pickup=(44, 100, 53, 93), miss=2, measured=True)
            self.assertEqual(sim.count, 52)
            self.assertLess(abs(sim.pose), 25)
            self.assertAlmostEqual(math.degrees(sim.theta), 360, delta=2)

    def test_stop(self):
        for name in ("line", "switch", "square"):
            for inputs in (dict(disabled=True), dict(drift=4), dict(frozen=True),
                           dict(button0=[[.1, 3], [.3, 0], [1.55, 2]])):
                self.assertEqual(execute(name, **inputs).count, 0)
            for inputs in (dict(lost_shifts=(2,4)), dict(double=(2,4))):
                sim = execute(name, measured=True, **inputs)
                self.assertGreater(sim.shaft, 160)
                self.assertEqual(sim.count, 1)
                events = [e for e in sim.trace if e[1] in ("power", "stop")]
                self.assertEqual(events[-1][1], "stop")
                self.assertTrue(all(e[2] == "B" for e in events))
                self.assertTrue(all(0 < abs(e[3][0]) <= 38 for e in events if e[1] == "power"))

    def test_stand_and_restart(self):
        sim = execute("switch", stand=True, frozen=True)
        self.assertEqual(sim.count, 12)
        self.assertAlmostEqual(sim.shaft, 1872, delta=42)
        self.assertEqual(execute("switch", {"HEADING = 2": "HEADING = 3"}).shaft, 0)
        self.assertEqual(execute("switch", miss=2, measured=True).count, 24)
        self.assertEqual(execute("switch").count, 24)
