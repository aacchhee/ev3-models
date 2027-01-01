"""Offline compilation, movement limits and connector mapping."""
from math import cos, exp, pi, radians, sin, sqrt, tan
from pathlib import Path
from unittest import TestCase
from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from models import PROFILES
from tests.test_profiles import snippet

KEY = "chebyshev-walker"
FOLDER = Path(__file__).parents[1] / "robots" / KEY


class FullTrace(Simulator):
    """Retain the final brake even after more than 500 control samples."""
    def log(self, *event):
        self.trace.append([self.now, *event])


class WalkerTests(TestCase):
    def test_roles(self):
        model = PROFILES[KEY]
        cls = model.configure(crank="D", gyro=1, eyes=4)
        self.assertEqual(cls.profile.wiring, {"D": "large", "1": "gyro", "4": "ultrasonic", "3": "touch"})
        self.assertEqual(snippet(cls, ["r.test_crank()"]).motor_mask, 8)
        for settings in (dict(gyro=2), dict(crank=4), dict(eyes=None), dict(eyes="A")):
            with self.assertRaises(ValueError):
                model.configure(**settings)
        self.assertTrue(model.mismatches({}))

    def walk(self, name, **inputs):
        text = (FOLDER / (name + ".py")).read_text()
        program = from_python(text, wrapper_module="studio")
        self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
        sim = FullTrace({"button0": [[.1, 3], [.3, 0]], "distance2": 450, **inputs})
        result = Machine(program, sim).run(95)
        self.assertTrue(result["complete"])
        events = [e for e in result["events"] if e[1] in ("power", "stop")]
        self.assertEqual(events[-1][1:3], ["stop", "B"])
        self.assertTrue(all(0 < e[3][0] <= 48 for e in events if e[1] == "power"))
        return result["angles"]["B"]

    def test_cycles(self):
        for name, count in (("distance", 3), ("cup", 2)):
            angle = self.walk(name)
            self.assertGreaterEqual(angle, count * 360)
            self.assertLess(angle, count * 360 + 2)
        # A falsely distant wall must still respect the 400 mm setup.
        approach = [[second, 980 - 5 * second] for second in range(50)]
        self.assertAlmostEqual(self.walk("obstacle", distance2=approach), 806, delta=3)
        self.assertLess(self.walk("obstacle", distance2=400), 185)

    def test_quarter_turn_on_floor(self):
        keys = [[.1, 1], [.3, 0]]
        self.assertAlmostEqual(self.walk("distance", button0=keys), 90, delta=2)
        self.assertEqual(self.walk("distance", button0=keys, touch3=[[.5, 1]]), 0)
        self.assertLess(self.walk("distance", button0=keys + [[2, 2]]), 30)
        self.assertEqual(self.walk("distance", button0=[[0, 1],[1, 0],[2, 2]]), 0)

    def test_stop_precedes_next_measurement(self):
        class StopOnPower(FullTrace):
            stopped_at = None

            def read(self, kind, port=0):
                if self.stopped_at is not None and self.running and kind in ("distance", "angle"):
                    raise AssertionError("Measurement while waiting for brake")
                if self.running and kind == self.trigger:
                    self.stopped_at = self.now
                    return 2 if kind == "button" else 1
                return super().read(kind, port)

        for name in ("obstacle", "cup", "distance"):
            source = (FOLDER / (name + ".py")).read_text()
            program = from_python(source, wrapper_module="studio")
            for trigger in ("touch", "button"):
                with self.subTest(name=name, trigger=trigger):
                    sim = StopOnPower({"button0": [[.1, 3], [.3, 0]], "distance2": 400})
                    sim.trigger = trigger
                    result = Machine(program, sim).run(95)
                    self.assertTrue(result["complete"])
                    self.assertIsNotNone(sim.stopped_at)
                    self.assertFalse(sim.running)
                    self.assertIn([sim.stopped_at, "stop", "B", "brake"], sim.trace)

    def test_stops(self):
        self.assertLess(self.walk("distance", button0=[[.1, 3], [.3, 0], [1, 2]]), 40)
        self.assertLess(self.walk("cup", angle1=[[0, 0], [2, 7]]), 45)
        self.assertLess(self.walk("obstacle", distance2=[[0, 400], [2, 130]]), 80)
        self.assertEqual(self.walk("cup", touch3=1), 0)
        self.assertLess(self.walk("distance", touch3=[[0, 0], [1.8, 1]]), 80)
        for reading in (0, 2550):
            self.assertEqual(self.walk("obstacle", distance2=reading), 0)

    def test_remapped_run(self):
        for name in ("distance", "obstacle", "cup"):
            source = (FOLDER / (name + ".py")).read_text()
            remapped = (source.replace('DRIVE = "B"', 'DRIVE = "D"')
                        .replace("HALT = 3", "HALT = 4")
                        .replace("GYRO = 1", "GYRO = 3").replace("RANGE = 2", "RANGE = 1"))
            program = from_python(remapped, wrapper_module="studio")
            self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
            sim = FullTrace({"button0": [[.1, 3], [.3, 0]], "distance1": 400,
                             "angle1": [[0, 0], [1, 8]], "touch4": [[0, 0], [5, 1]]})
            result = Machine(program, sim).run(95)
            self.assertTrue(result["complete"])
            self.assertEqual({e[2] for e in sim.trace if e[1] == "power"}, {"D"})
            brakes = [e[0] for e in sim.trace if e[1:3] == ["stop", "D"]]
            self.assertAlmostEqual(brakes[-1], 5, delta=.04)

    def test_start_interlock_and_remapping(self):
        for name in ("distance", "obstacle", "cup"):
            source = (FOLDER / (name + ".py")).read_text()
            for halt, inputs in ((4, {"touch4": [[0.6, 1], [0.8, 0]]}), (2, {}), (1, {})):
                with self.subTest(name=name, halt=halt):
                    program = from_python(source.replace("HALT = 3", f"HALT = {halt}"), wrapper_module="studio")
                    self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
                    sim = FullTrace({"button0": [[.1, 3], [.3, 0]], "distance2": 400, **inputs})
                    result = Machine(program, sim).run(95)
                    self.assertTrue(result["complete"])
                    self.assertFalse(any(e[1] == "power" for e in sim.trace))
                    if halt != 4:
                        self.assertFalse(any("RIGHT" in str(e) for e in sim.trace))


def foot(degrees):
    """Forward and downward components in mm. Intersect the two 40 mm circles."""
    t = radians(degrees)
    delta = 32 + 16 * complex(cos(t), -sin(t))
    return 32 - 1j * delta * sqrt((80 / abs(delta)) ** 2 - 1)


class LoadedFloor(FullTrace):
    """Hypothetical level-floor run. No measured material or motor coefficients.

    The two equally sprung soles share weight over the last 0.5 mm. The
    lighter sole slides. Blend horizontal velocities by contact load. A
    separate slip fraction represents loss of traction, including total loss
    while the encoder still turns. Roll is a response to the changing load.
    """
    def __init__(self, *, slip=.04, bias=0, drift=0, roll=1.8, drag=13,
                 stuck=False, tilt=.6, fault=None):
        super().__init__({"button0": [[.1, 3], [.3, 0]]})
        self.slip, self.bias, self.drift = slip, bias, drift
        self.roll, self.drag, self.stuck, self.fault = roll, drag, stuck, fault
        self.twist = 96 * tan(radians(tilt))
        self.speed = self.mm = self.scuff = self.planted = self.peak = 0
        self.weight = 1
        self.changes = 0
        self.gap = 100

    def read(self, kind, port=0):
        if self.fault and self.now >= self.fault[0] and kind == self.fault[1]:
            return self.fault[2]
        if kind == "distance" and port == 2:
            return round(400 - self.mm)
        if kind == "angle" and port == 1:
            return round(self.roll * (2*self.weight - 1) + self.drift * self.now)
        return super().read(kind, port)

    def advance(self, seconds):
        old = self.position["B"]
        duty = self.running.get("B", (0,))[0]
        super().advance(seconds)
        # First order motor, 9 deg/s per effective duty point, 40 ms lag,
        # 12 ms braking. A locked shaft does not turn under any duty.
        tau = .040 if duty else .012
        free = 0 if self.stuck else 9 * max(0, duty - self.drag)
        decay = exp(-seconds / tau)
        new = old + free*seconds + (self.speed-free)*tau*(1-decay)
        self.position["B"] = new
        self.speed = free + (self.speed-free)*decay
        if new == old:
            return
        right, left = foot(new), foot(new + 180)
        dr, dl = (right - foot(old)).real, (left - foot(old + 180)).real
        height = (right - left).imag + self.bias
        if abs(right.real - left.real) <= 16 + 2 * 96 * tan(radians(.25)):
            self.gap = min(self.gap, abs(height) - 8 - self.twist)
        weight = min(1, max(0, .5 + height / (2 * .5)))
        self.changes += (weight >= .5) != (self.weight >= .5)
        self.weight = weight
        self.peak = max(self.peak, abs(self.roll * (2*weight-1)))
        ideal = -weight*dr - (1-weight)*dl
        self.mm += ideal * (1-self.slip)
        if 0 < weight < 1:
            self.scuff += abs(dr - dl)
        else:
            self.planted += abs(ideal) * self.slip


def run_walk(name, **parameters):
    program = from_python((FOLDER / (name + ".py")).read_text(), wrapper_module="studio")
    floor = LoadedFloor(**parameters)
    result = Machine(program, floor).run(95)
    return floor, result


class WalkingOutputTests(TestCase):
    def test_two_walks_and_clearance(self):
        for bias in (-.35, .35):
            floor, result = run_walk("distance", bias=bias)
            self.assertTrue(result["complete"] and result["variables"]["safe"])
            self.assertEqual(floor.changes, 6)
            self.assertGreaterEqual(floor.mm, 300)
            self.assertGreater(floor.gap, 1)
            self.assertGreater(floor.scuff, 0)
            self.assertGreater(floor.planted, 0)
            self.assertFalse(floor.running)
        # The new toes can pass with an adverse 2.3 degree relative lean.
        floor, _ = run_walk("distance", tilt=2.3)
        self.assertGreater(floor.gap, 1)
        floor, _ = run_walk("distance", tilt=3.4)
        self.assertLess(floor.gap, 0)

    def test_clearance_envelope(self):
        # A quarter degree of yaw at each ankle widens the envelope.
        for width, span, lower, upper in [(24,104,3.70,3.75), (16,96,5.14,5.18)]:
            separation = [foot(i/100) - foot(i/100+180) for i in range(36001)]
            gap = min(abs(pair.imag)-8 for pair in separation
                      if abs(pair.real) <= width + 2*span*tan(radians(.25)))
            self.assertTrue(lower <= gap <= upper)
            if width == 16:
                self.assertGreater(gap - span*tan(radians(2.3)) - .35, .9)
            else:
                self.assertLess(gap - span*tan(radians(2.3)), 0)

    def test_wall_and_cup(self):
        floor, result = run_walk("obstacle")
        self.assertTrue(result["variables"]["wall"])
        self.assertAlmostEqual(400 - floor.mm, 180, delta=3)
        self.assertFalse(floor.running)
        floor, result = run_walk("cup")
        self.assertTrue(result["variables"]["safe"])
        self.assertEqual(floor.changes, 4)
        self.assertGreaterEqual(floor.mm, 200)
        self.assertLessEqual(floor.peak, 6)
        self.assertFalse(floor.running)

    def test_slow_echo_has_a_separate_travel_budget(self):
        class SlowEcho(LoadedFloor):
            def read(self, kind, port=0):
                if kind == "distance":
                    return round(initial - .12*self.position["B"])
                return super().read(kind,port)
        for initial in (400, 800):
            floor = SlowEcho()
            code = (FOLDER/"obstacle.py").read_text()
            result = Machine(from_python(code,wrapper_module="studio"),floor).run(95)
            self.assertTrue(result["complete"])
            self.assertFalse(result["variables"]["wall"] or result["variables"]["safe"])
            self.assertFalse(floor.running)
            self.assertLess(floor.mm,300)
            self.assertGreater(floor.mm,200)
            self.assertLess(floor.position["B"],815)

    def test_false_motion_and_stall(self):
        for name in ("distance", "cup", "obstacle"):
            floor, result = run_walk(name, slip=1)
            self.assertGreaterEqual(floor.position["B"], 179)
            self.assertEqual(floor.mm, 0)
            if name == "obstacle":
                self.assertFalse(result["variables"]["wall"])
                self.assertLess(floor.position["B"], 185)
            floor, result = run_walk(name, stuck=True)
            self.assertFalse(result["variables"]["safe"])
            self.assertEqual(floor.mm, 0)
            self.assertFalse(floor.running)

    def test_drift_echo_loss_and_aborts(self):
        for name, controls in [
            ("cup", dict(drift=.6)), ("cup", dict(roll=4)),
            ("cup", dict(fault=(7, "angle", -32768))),
            ("obstacle", dict(fault=(5, "distance", 2550))),
            ("distance", dict(fault=(5, "touch", 1))),
            ("distance", dict(fault=(5, "button", 2))),
        ]:
            with self.subTest(name=name, controls=controls):
                floor, result = run_walk(name, **controls)
                self.assertFalse(result["variables"]["safe"])
                self.assertLess(floor.mm, 100)
                self.assertFalse(floor.running)
                if "fault" in controls:
                    brakes = [e[0] for e in floor.trace if e[1] == "stop"]
                    self.assertAlmostEqual(brakes[-1], controls["fault"][0], delta=.045)
