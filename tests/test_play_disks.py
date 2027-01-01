"""Offline load and optical tests of the single-row paper lane."""
from itertools import product
from math import hypot, sqrt
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python


class Disks(Simulator):
    def __init__(self, pulse, diameter=15, width=17, loss=0, rate=1, case="", lag=0, coast=0):
        super().__init__()
        self.case, self.rate = case, rate
        self.lag, self.coast = lag, coast
        self.tray_time = None
        self.pulse_speed = 0
        self.arrival, self.duration = pulse
        self.pitch = sqrt(diameter**2 - (width - diameter)**2)
        # The marked rim starts 1 mm behind the drop. Four others follow.
        self.row = [1 + diameter / 2 + i * self.pitch for i in range(5)]
        self.diameter, self.loss = diameter, loss
        self.received = []
        self.kicked = False

    def display(self, op, args):
        super().display(op, args)
        if op == "led" and self.light == "orange_pulse":
            self.tray_time = self.now

    def motor(self, ports, speeds, duration, power=False):
        super().motor(ports, speeds, duration, power)
        if "D" in ports:
            self.pulse_speed = speeds[0]
            self.starts = self.now + self.lag

    def advance(self, seconds):
        old = self.position["D"]
        moving = "D" in self.running
        start = self.now
        super().advance(seconds)
        angle = old + self.rate * (self.position["D"] - old)
        if moving and (self.lag or self.coast):
            # Subtract the startup time once per pulse, even if the
            # simulator advances it in several slices.
            active = max(0, self.now - max(start, self.starts))
            angle = old + 10*self.pulse_speed*active*self.rate
            if "D" not in self.running and self.now > self.starts:
                angle += self.coast
        if self.case == "reverse" and angle > 125 and not self.kicked:
            angle -= 35
            self.kicked = True
        self.position["D"] = angle
        # Reciprocating crank. Only contact can drive the row towards the lip.
        from math import cos, radians
        travel = (21.67 - self.loss) * (1 - cos(radians(angle * .6))) / 2
        rear = 85.66 - travel - self.diameter / 2
        for index in reversed(range(len(self.row))):
            self.row[index] = min(self.row[index], rear)
            rear = self.row[index] - self.pitch
        if self.row and self.row[0] < 0:
            self.row.pop(0)
            if self.case != "snag":
                self.received.append("marked" if not self.received else "plain")

    def read(self, kind, port=0):
        since = -1 if self.tray_time is None else self.now - self.tray_time
        if kind == "reflection" and not self.kicked:
            if (self.case == "late_stop" and self.now >= 2.21 or
                    self.case == "late_return" and since >= .78):
                self.kicked = True
                self.advance(.14)
        if self.case == "delay" and kind == "reflection" and self.now >= 4.4:
            if self.running:
                raise AssertionError("read with drive active")
            angle = self.position["D"]
            self.advance(.99)
            if self.position["D"] != angle:
                raise AssertionError("second stroke")
            raise OSError("sensor timeout")
        if self.case == kind and self.now > 2.5:
            raise OSError("read failed")
        if kind == "button":
            if .1 <= self.now < .22 or (self.case == "cancel" and 2.4 < self.now < 2.6):
                return 2
            if 2 <= self.now < 2.2 and self.case != "unaligned":
                return 3
            if .8 <= since < 1.2 and self.case != "uncounted":
                return 1
        if kind == "touch":
            if self.case == "tap" and 2.23 <= self.now <= 2.33:
                return 1
            if self.kicked and self.case in ("late_return", "late_stop"):
                return 1
            if self.case == "init" and .34 < self.now < .5 or self.case == "settle" and 4.8 < self.now < 5:
                return 1
            return int(self.case == "stop" and self.now > 2.5)
        if kind == "reflection":
            if self.case == "block" and self.now > 2.05 or self.case == "reblock" and self.now > 2.7:
                return 60
            if self.case == "read" and self.now > 2.5:
                raise OSError("disconnected")
            entering = self.arrival <= self.now < self.arrival + self.duration
            returning = self.received == ["marked"] and .5 <= since < 1.3
            if self.case == "rescue" and 1.02 <= self.now < 1.52:
                return 60
            if self.case == "noise" and .6 <= self.now < .612:
                return 60
            if self.case == "stuck" and since >= .5:
                return 60
            return 60 if entering or returning else 10
        return super().read(kind, port)


class PlayDisksTest(TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(__file__).resolve().parents[1] / "robots/ev3ram-coin-pusher/push.py"
        cls.lesson = Lesson(from_python(p.read_text(), wrapper_module="studio"))

    def play(self, simulator, expected):
        result = Machine(self.lesson.program, simulator).run(110)
        self.assertTrue(result["complete"])
        self.assertFalse(simulator.running)
        self.assertEqual(expected, any(e[1:3] == ["write", "1"] for e in result["events"]))
        if expected:
            self.assertEqual(simulator.received, ["marked"])
            self.assertEqual(len(simulator.row), 4)
            self.assertLessEqual(abs(simulator.position["D"] - 600), 10)

    def test_shared_sensor_port_stays_off(self):
        path = Path(__file__).resolve().parents[1] / "robots/ev3ram-coin-pusher/push.py"
        edited = path.read_text().replace("STOP = 2", "STOP = 1")
        lesson = Lesson(from_python(edited, wrapper_module="studio"))
        bench = Disks((.8, .3))
        result = Machine(lesson.program, bench).run(110)
        self.assertEqual(result["led"], "red")
        self.assertFalse(any(e[1] == "move" for e in result["events"]))

    def test_clearance_under_crossbar_and_over_forks(self):
        # Worst flat disk, strip thickness and modest endpoint errors.
        for below, lead, reach, height in product((4.75,5.25), (.75,1.25), (144,146), (62.9,63.5)):
            slope = (height-below)/(reach-lead)
            normal = hypot(1,slope)
            self.assertGreater((below+slope*(24.8-lead)-7.6)/normal, 3.2+.1)
            self.assertGreater((32-below-slope*(64-lead))/normal, .1)

    def test_cues_on_accepted_presentations(self):
        def trial(retry):
            buttons = [(.1,2),(.3,0),(4,3),(4.2,0),(12.5,1),(12.8,0)]
            light = [(0,10),(1,50),(1.5,10),(12,50),(12.49,10),(12.54,50),(13,10)]
            if retry:
                buttons += [(15.5,1),(15.8,0)]
                light += [(15,50),(16,10)]
            bench = Simulator({"button0":buttons, "reflection1":light, "touch2":0})
            Machine(self.lesson.program,bench).run(100)
            self.assertAlmostEqual(bench.position["D"],600)
            self.assertEqual(bench.light, "green" if retry else "red")
            cues = [(e[0],e[2]) for e in bench.trace if e[1] == "write"]
            self.assertEqual(sum(word=="Lower" for t,word in cues),1)
            self.assertTrue(any(word=="Lower" and 1.07<=t<1.5 for t,word in cues))
            self.assertEqual(sum(word=="Lift out" for t,word in cues),int(retry))
            self.assertFalse(any(word=="Lift out" and t<15.5 for t,word in cues))
        trial(False)
        trial(True)

    def test_encoder_jump(self):
        class Jump(Simulator):
            def read(self,kind,port=0):
                if kind=="degrees" and self.now>2.15:
                    return 600
                return super().read(kind,port)
        bench=Jump({"button0":[(.1,2),(.2,0),(2,3),(2.1,0),(7,1),(7.2,0)],
                    "reflection1":[(0,14),(1,42),(1.5,14),(6.5,42),(7.6,14)],"touch2":0})
        result = Machine(self.lesson.program,bench).run(100)
        self.assertTrue(result["complete"])
        self.assertFalse(bench.running)
        self.assertAlmostEqual(bench.position["D"],19)
        self.assertEqual(bench.light,"red")
        self.assertFalse(any(e[1:3]==["write","1"] for e in bench.trace))

    def test_delivery(self):
        self.assertTrue(self.lesson.compile().startswith(b"LEGO"))
        for delay in range(50):
            # Sweep a full 20 ms polling period. Latch the brief sighting,
            # but require a sustained presentation before permitting motion.
            bench = Disks((.8 + delay / 2500, .033), case="rescue")
            self.play(bench, True)
            self.assertTrue(any(e[0] < .9 and e[1:3] == ["write", "Hold in slot"]
                                for e in bench.trace))
        for diameter, speed, width in product((14.9, 15.1), (.72, 1.2), (16.8, 17.2)):
            self.play(Disks((.8, .5), diameter, width, 1.8, speed), True)
        self.assertLess(hypot(15.1, 3.2), 24.8)
        # All five disks at 1 g, friction 0.55, 3x drag and 12 mm crank.
        self.assertLess(.005 * 9.81 * .55 * 3 * .012, .002)

    def test_latency_and_disk_recovery(self):
        for lag, speed, roll in product((.025, .05, .08, .1), (.72, 1, 1.2), (0, 2)):
            if lag == .1:
                speed = max(.8, speed)
            with self.subTest(lag=lag, speed=speed, roll=roll):
                self.play(Disks((.8, .5), rate=speed, lag=lag, coast=roll), True)
        self.play(Disks((.8, .5), case="noise"), True)
        self.play(Disks((.8, .5), case="stuck"), False)
        for spike in (.005, .01, .014, .033):
            bench = Disks((.8, spike))
            self.play(bench, False)
            self.assertEqual(bench.position["D"], 0)

    def test_faults(self):
        for port in ("read", "degrees", "touch", "delay"):
            broken = Disks((.8, .5), case=port)
            with self.assertRaises(OSError):
                Machine(self.lesson.program, broken).run(110)
            self.assertGreater(broken.position["D"], 0)
            self.assertFalse(broken.running)
            self.assertLessEqual(broken.position["D"], 608)
        for fault in ("tap", "late_return", "late_stop", "init", "settle", "block", "reblock", "reverse", "snag", "cancel", "stop", "uncounted", "unaligned"):
            self.play(Disks((.8, .5), case=fault), False)
        for rate in (0, -.5, .3):
            self.play(Disks((.8, .5), rate=rate), False)
        for duration in (0, 20):
            disk = Disks((.8, duration))
            self.play(disk, False)
            self.assertEqual(disk.position["D"], 0)
