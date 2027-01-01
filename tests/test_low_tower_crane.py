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


from runpy import run_path

Lift = run_path(str(Path(__file__).resolve().parents[1] / "cad/machines/geometry/models/fll-576/trial.py"))["Lift"]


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
                        self.assertTrue(sim.extract())

    def test_failed_capture_or_landing(self):
        for name in self.jobs:
            for fault in ("missing","jam","A","D","held","cancel","tray","empty","drop","slip","reverse"):
                with self.subTest(name=name, fault=fault):
                    sim=Lift(fault=fault)
                    self.assertIn("Support arm",self.trial(name,sim))
                    self.assertFalse(sim.on_tray)
                    if fault not in ("slip","drop","tray"):
                        self.assertLess(sim.high,1)
                    self.assertFalse(sim.lost)
                    if fault == "slip":
                        self.assertTrue(sim.pin_load and sim.locked and sim.gate)
                    if fault=="tray":
                        self.assertTrue(sim.gate)

    def test_each_pulse(self):
        for name in self.jobs:
            for rate in (.7,1.25):
                for delay in (0,.04,.08):
                    for mass in (2,4):
                        with self.subTest(name=name, rate=rate, delay=delay, mass=mass):
                            sim=Lift(rate=rate,mass=mass,pulse_delay=delay,settlement=.85)
                            self.assertIn("Check tray",self.trial(name,sim))
                            self.assertTrue(sim.on_tray and not sim.lost)
                            self.assertAlmostEqual(sim.slide_loss,.85)
                            self.assertLess(sim.cup_loss,1)
                            self.assertTrue(sim.extract() and sim.pinned_open)

    def test_locks_and_clearance(self):
        for name in self.jobs:
            for fault in ("no_lock","no_pin","creep","rebound","jamopen","backopen","backslide"):
                with self.subTest(name=name,fault=fault):
                    sim=Lift(fault=fault)
                    screen=self.trial(name,sim)
                    self.assertFalse(sim.extract() or sim.lost)
                    self.assertEqual(sim.on_tray,fault not in ("no_lock","creep"))
                    if fault not in ("no_pin","rebound"):
                        self.assertIn("Support arm",screen)
                    if fault in ("jamopen","backopen"):
                        self.assertTrue(sim.gate)
                        self.assertIn(sim.open_pulses,range(1,5))
                        if fault == "backopen":
                            self.assertGreater(sim.open_peak, sim.position["A"])
                        else:
                            self.assertEqual(sim.open_peak, sim.position["A"])
            for movement in (-2,2):
                sim=Lift()
                self.assertIn("Check tray",self.trial(name,sim))
                sim.position["D"] += movement
                self.assertFalse(sim.extract())
            sim=Lift(settlement=1.01)
            self.assertIn("Support arm",self.trial(name,sim))
            self.assertFalse(sim.on_tray or sim.extract())
            self.assertTrue(sim.locked and sim.gate)

    def test_extraction(self):
        self.assertLess(Lift.withdrawal(23,6),0)
        for angle in range(80,231):
            self.assertGreater(Lift.withdrawal(angle/10,18),4)
        for name in self.jobs:
            sim=Lift(fault="key")
            self.assertIn("Support arm",self.trial(name,sim))
            self.assertTrue(sim.gate and sim.on_tray)
            self.assertFalse(sim.extract())

    def test_load_and_support_bounds(self):
        from math import radians, sin, cos
        for mass in (534,573):
            self.assertGreater((37-20)*mass*9.81/1e6, .08)
        self.assertLess(.05*136,20.7)
        self.assertGreater(2*122,(20.7+4*9.81*.12+10)*3)
        self.assertGreater((18-8)/2-1-1,2)
        for deg in range(8,24):
            a=radians(deg)
            self.assertGreater(94.1*sin(a)+36.4*(1-cos(a))-3,10)

    def test_stationary_tray(self):
        for neck in (80, 82, 84):
            self.assertGreater(Lift.entry(6.5, neck=neck), 2)
            self.assertLess(Lift.entry(0, neck=neck), 0)
        for i in range(231):
            angle = i / 10
            self.assertGreater(Lift.edge(angle), 8.5)
            self.assertLess(5 + Lift.rise(angle) + 20, 62)
        self.assertLess(Lift.edge(15, 15), 0)
        self.assertGreater(67.5 - 63, 4)
        self.assertGreater(63 - 59.6, 3)

    def test_hand_only(self):
        for buttons in (0, [(0, 3), (6, 1)], [(0, 1), (10, 3)]):
            self.assertEqual(self.run_file("balance", buttons)[0], "")

    def test_remap(self):
        cls = robot_for("low-tower-crane", gripper="B", arm="C")
        self.assertEqual(cls.profile.roles, {"gripper": "B", "arm": "C"})
        self.assertTrue(snippet(cls, ["r.mission()"]).compile_with_ports()[0])

    def test_no_duplicate_ports_or_reused_choice(self):
        from ev3libs.native import Unsupported
        for name in ("cup", "load", "balance"):
            file = Path(__file__).resolve().parents[1] / "robots/low-tower-crane" / (name + ".py")
            source = file.read_text()
            with self.assertRaises(Unsupported):
                Lesson(from_python(source.replace('ARM = "D"', 'ARM = "A"'), wrapper_module="studio")).compile()
        lesson = Lesson(from_python(source, wrapper_module="studio"))
        for keys, reply in [([(0, 3)], "Release keys"), ([(0, 3), (.3, 0), (5, 1)], "Heavier now")]:
            device = Simulator({"button0": keys})
            Machine(lesson.program, device).run(80)
            self.assertIn(reply, str(device.screen))
            self.assertFalse(device.running)
