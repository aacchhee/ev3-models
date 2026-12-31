"""Exercise the classroom sources with a compliant switch and synthetic EV3 inputs."""
from math import asin, degrees, hypot, radians, sin, cos, sqrt
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator

ROOT = Path(__file__).resolve().parents[1] / "robots" / "open-rocker"


def load(name):
    return from_python((ROOT / (name + ".py")).read_text(), wrapper_module="studio")


class Tab(Simulator):
    """Soft foam in series with a spring-loaded 4 mm plunger. Units mm and N."""

    def __init__(self, voltage=7.5, start=30, play=0, gauge=14, stiffness=.23,
                 force=.54, stop=100, fault="", held=False):
        super().__init__()
        self.fault, self.abort, self.held = fault, stop, held
        self.start, self.play = start, play
        self.gauge, self.stiffness, self.trip = gauge, stiffness, force
        self.voltage = voltage
        self.curve = []
        self.closed = False
        self.transitions = []

    def geometry(self):
        angle = self.start - max(0, -self.position["A"]-self.play)
        t = radians(angle)
        miss = max(0, 56*(1-cos(t))-4)
        radius = sqrt(max(0, 4**2 - miss**2))
        squeeze = max(0, self.gauge+8+radius-56*sin(t)) if miss < 4 else 0
        # First compress the spring and the tab together, then only the foam.
        depth = min(4, squeeze/(1 + self.trip/(4*self.stiffness)))
        foam = squeeze - depth
        load = self.stiffness*min(3,foam) + .1*max(0,foam-3)
        return angle, depth, load

    def advance(self, seconds):
        before = self.position["A"]
        super().advance(seconds)
        if "A" not in self.running:
            return
        duty = self.running["A"][0]
        angle, depth, load = self.geometry_at(before)
        # Sensitivity estimate using 0.43 N m stall at 9 V and 0.008 N m drag.
        fraction = self.voltage / 9 - (.008 + (.056*load if duty < 0 else 0))/(.43*abs(duty)/100)
        travel = seconds * 10 * duty * max(0, fraction)
        if self.fault == "blocked":
            travel = 0
        if self.fault == "reverse":
            travel *= -1
        self.position["A"] = before + travel
        angle, depth, load = self.geometry()
        self.curve.append((angle, depth, load))
        if depth >= 4 and not self.closed:
            self.closed = True
            self.transitions.append("down")
        if depth <= 2.5 and self.closed:
            self.closed = False
            self.transitions.append("up")

    def geometry_at(self, angle):
        after = self.position["A"]
        self.position["A"] = angle
        reading = self.geometry()
        self.position["A"] = after
        return reading

    def read(self, kind, port=0):
        if kind == "button":
            if self.now >= self.abort:
                return 2
            return 3 if self.held or .1 <= self.now < .3 else 0
        if kind == "touch":
            if self.fault == "short":
                return 1
            if self.fault == "missing":
                return 0
            if self.fault == "sticky":
                return int(bool(self.transitions))
            return int(self.closed)
        return super().read(kind, port)


class RockerTests(TestCase):
    def exercise(self, **settings):
        rig = Tab(**settings)
        result = Machine(load("press"), rig).run(45)
        self.assertTrue(result["complete"])
        self.assertFalse(rig.running)
        screen = [e[2] for e in result["events"] if e[1] == "write"]
        return rig, screen

    def test_input(self):
        for name in ("check", "press"):
            self.assertTrue(Lesson(load(name)).compile().startswith(b"LEGO"))
        sim = Simulator({"touch1":[[.2,1],[.6,0],[1,1],[1.5,0],[2,1],[3,0]]})
        result = Machine(load("check"),sim).run(10)
        self.assertTrue(result["complete"])
        self.assertEqual(result["variables"]["count"], 3)
        self.assertFalse(any(e[1]=="power" for e in result["events"]))

    def test_no_chatter_count(self):
        for signal in [[[0, 1]], [[.2, 1], [.22, 0], [.4, 1], [.42, 0], [.6, 1], [.62, 0]]]:
            sim = Simulator({"touch1": signal, "button0": [[1, 2]]})
            result = Machine(load("check"), sim).run(10)
            self.assertTrue(result["complete"])
            self.assertEqual(result["variables"]["count"], 0)
            if signal[0][0] == 0:
                self.assertEqual(sim.screen["0,20"][0], "Down")

    def test_loaded(self):
        for v in (6.6, 7.5, 9):
            for start in (29.5, 30, 30.5):
                for play in (0, .5):
                    rig, screen = self.exercise(voltage=v, start=start, play=play)
                    self.assertIn("Press + reset", screen, (v,start,play,rig.curve))
                    self.assertEqual(rig.screen["0,0"][0], "Press + reset")
                    self.assertGreaterEqual(int(rig.screen["0,10"][0]), 5)
                    self.assertEqual(rig.screen["0,20"][0], "Check 28 mm")
                    self.assertEqual(rig.transitions, ["down","up"])
                    self.assertLessEqual(abs(rig.position["A"]), .6)
                    self.assertGreater(min(a for a,d,f in rig.curve), 15)
                    self.assertLess(max(f for a,d,f in rig.curve), 1.962)

    def test_not_a_press(self):
        for setting in [dict(fault=f) for f in ("short","missing","blocked","reverse","sticky")]+[
                dict(held=True), dict(stop=.55), dict(gauge=9), dict(stiffness=.06),
                dict(force=1.5), dict(start=35)]:
            rig, screen = self.exercise(**setting)
            self.assertNotIn("Press + reset", screen, setting)
            if setting.get("held") or setting.get("fault")=="short":
                self.assertFalse(rig.curve)
            if rig.curve:
                self.assertGreater(min(a for a,d,f in rig.curve), 14)

    def test_rebound_under_brake(self):
        class Bounce(Tab):
            taps = 0
            def advance(self, seconds):
                power = self.running.get("A", (0,))[0]
                super().advance(seconds)
                if power < 0:
                    self.taps += 1
                    self.position["A"] = -self.taps - int(self.taps >= 8)
                elif not power and self.taps:
                    self.position["A"] = -self.taps
                self.closed = self.position["A"] <= -9

        rig = Bounce()
        result = Machine(load("press"), rig).run(45)
        self.assertTrue(result["complete"])
        self.assertEqual(rig.taps, 8)
        self.assertFalse(rig.running)
        self.assertEqual(rig.screen["0,0"][0], "Check switch")

    def test_last_brake_sample(self):
        class Flash(Tab):
            taps = 0
            brake = -1
            def advance(self, seconds):
                pushing = self.running.get("A", (0,))[0] < 0
                super().advance(seconds)
                if pushing:
                    self.taps += 1
                    self.brake = self.now

            def read(self, kind, port=0):
                if kind == "touch" and self.taps == 7:
                    return int(self.start_ms <= round(1000*(self.now-self.brake)) < self.end_ms)
                return super().read(kind, port)

        for left, right in [(74, 79), (74, 82), (79, 82), (80, 159)]:
            rig = Flash()
            rig.start_ms, rig.end_ms = left, right
            result = Machine(load("press"), rig).run(45)
            self.assertTrue(result["complete"])
            self.assertEqual(rig.taps, 7)
            self.assertFalse(rig.running)
            self.assertEqual(rig.transitions, [])
            self.assertEqual(rig.screen["0,0"][0], "Check switch")

    def test_clearance(self):
        stop = degrees(asin((9+10)/80))
        self.assertLess(stop, 14)
        self.assertGreater(degrees(asin(19/56)) - stop, 5)
        self.assertGreater(56*sin(radians(stop))-4-4, 5)
        self.assertGreater(56*sin(radians(29.5))-4-8-14, 1.5)
