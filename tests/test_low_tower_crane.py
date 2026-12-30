"""Compile and run the classroom examples on a simulated stand."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator, from_python
from models import robot_for
from tests.test_profiles import snippet


class Crane(Simulator):
    def advance(self, seconds):
        super().advance(seconds)
        self.position["A"] = max(-8, self.position["A"])
        self.position["D"] = min(45, self.position["D"])


class Lift(Simulator):
    """A transverse paper head, two shelves and a one-way arm support."""
    def __init__(self, rate=1, delay=0, mass=4, fault=""):
        super().__init__()
        self.rate, self.delay, self.mass, self.fault = rate, delay, mass, fault
        self.started = {}
        self.gate = self.on_tray = self.held = False
        self.high = self.key_time = 0
        self.lost = False

    def display(self, op, args):
        super().display(op,args)
        if op=="led" and args[0]=="orange":
            self.key_time=self.now

    def read(self, kind, port=0):
        if kind == "button":
            page = str(self.screen)
            if self.fault == "held":
                return 2 if "center" in page else 4
            if self.fault == "cancel" and "Lifting" in page:
                return 1
            if self.light == "orange" and .20 < self.now-self.key_time < .36:
                if "Bar in?" in page:
                    return 2 if "center" in page else 4
                if "Seated?" in page and self.gate and self.fault != "empty":
                    return 3
                if "On tray?" in page and self.held and self.fault != "tray":
                    self.on_tray = True
                    return 5
        return super().read(kind, port)

    def advance(self, seconds):
        from math import radians, sin, cos
        active = dict(self.running)
        pos = self.position.copy()
        super().advance(seconds)
        for p,(v,end) in active.items():
            label = (p,v>0)
            self.started.setdefault(label,self.now-seconds)
            delta=self.position[p]-pos[p]
            if self.now-self.started[label] <= self.delay or p == self.fault:
                delta=0
            self.position[p] = pos[p]+delta*self.rate
        if self.fault=="reverse":
            self.position["D"]=abs(self.position["D"])
        if self.fault!="missing":
            limit=-34 if self.fault=="jam" else -60
            self.position["A"]=max(limit,self.position["A"])
        self.gate = self.position["A"] <= -56
        angle=radians(-self.position["D"])
        # The flexible neck takes up 3 mm before lifting the light cup.
        height=99*sin(angle)+36*(1-cos(angle))-3
        if self.gate and self.mass and not self.on_tray:
            self.high=max(height,self.high)
        if "Check catch" in str(self.screen):
            if not self.held:
                self.position["D"] += 1 if self.fault!="drop" else 5
                if self.fault=="slip":
                    self.position["A"]+=6
            self.held=True
        if self.high and not self.gate and not self.on_tray:
            self.lost=True


class LowTowerCraneTests(TestCase):
    def run_file(self, name, key=0, device=Crane, initial=None):
        folder = Path(__file__).resolve().parents[1] / "robots" / "low-tower-crane"
        lesson = Lesson(from_python((folder / (name + ".py")).read_text(), wrapper_module="studio"))
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        sim = device({"button0": key})
        sim.position.update(initial or {})
        result = Machine(lesson.program, sim).run(82)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        self.assertEqual(set(sim.stopped), {"A", "D"})
        moves = [(e[2], e[3]) for e in result["events"] if e[1] == "move"]
        self.assertTrue(all(abs(v[0]) <= 7 for p, v in moves))
        return "".join(p for p, v in moves), sim.position

    @classmethod
    def setUpClass(cls):
        folder = Path(__file__).resolve().parents[1] / "robots" / "low-tower-crane"
        cls.jobs = {}
        for name in ("cup", "load"):
            lesson = Lesson(from_python((folder/(name+".py")).read_text(), wrapper_module="studio"))
            cls.jobs[name] = lesson

    def trial(self, name, sim):
        result = Machine(self.jobs[name].program, sim).run(110)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        for event in result["events"]:
            if event[1] == "move":
                self.assertLessEqual(event[4], .11)
                self.assertLessEqual(abs(event[3][0]), 5)
        return str(sim.screen)

    def test_transfer(self):
        for name in self.jobs:
            self.assertTrue(self.jobs[name].compile().startswith(b"LEGO"))
            for rate in (.7,1.25):
                for delay in (0,.12,.25):
                    for mass in (2,4):
                        sim=Lift(rate,delay,mass)
                        page=self.trial(name,sim)
                        self.assertIn("Check tray",page,(sim.position,sim.high,sim.now))
                        self.assertGreater(sim.high,12)
                        self.assertTrue(sim.held and sim.on_tray)
                        self.assertFalse(sim.gate or sim.lost)

    def test_failed_capture_or_landing(self):
        for name in self.jobs:
            for fault in ("missing","jam","A","D","held","cancel","tray","empty","drop","slip","reverse"):
                with self.subTest(name=name, fault=fault):
                    sim=Lift(fault=fault)
                    self.assertIn("Support arm",self.trial(name,sim))
                    self.assertFalse(sim.on_tray)
                    if fault not in ("slip","drop","tray"):
                        self.assertLess(sim.high,1)
                    if fault=="tray":
                        self.assertTrue(sim.gate)

    def test_load_and_support_bounds(self):
        from math import radians, sin, cos
        for mass in (534,573):
            self.assertGreater((37-20)*mass*9.81/1e6, .08)
        self.assertLess(.05*136,20.7)
        self.assertGreater(2*122,(20.7+4*9.81*.12+10)*3)
        self.assertGreater((18-8)/2-1-1,2)
        for deg in range(8,24):
            a=radians(deg)
            self.assertGreater(99*sin(a)+36*(1-cos(a))-3,10)

    def test_hand_only(self):
        for buttons in (0, [(0, 3), (6, 1)], [(0, 1), (10, 3)]):
            self.assertEqual(self.run_file("balance", buttons)[0], "")

    def test_remap(self):
        cls = robot_for("low-tower-crane", gripper="B", arm="C")
        self.assertEqual(cls.profile.roles, {"gripper": "B", "arm": "C"})
        self.assertTrue(snippet(cls, ["r.mission()"]).compile_with_ports()[0])
