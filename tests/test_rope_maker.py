"""Exercise the same sources the builder opens, with simulated inputs only."""
from math import atan2, cos, exp, pi, radians, sin, sqrt
from pathlib import Path
from unittest import TestCase
from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from models import PROFILES
from tests.test_profiles import snippet

KEY = "rope-maker"
FOLDER = Path(__file__).parents[1] / "robots" / KEY


class RopeMakerTests(TestCase):
    def test_roles(self):
        model = PROFILES[KEY]
        cls = model.configure(head="D", sled="A", range_sensor=2)
        self.assertEqual(cls.profile.wiring, {"D":"medium","A":"large","2":"ultrasonic"})
        self.assertEqual(snippet(cls, ["r.test_head()"]).motor_mask, 8)
        for settings in (dict(head="C"), dict(sled=4), dict(range_sensor=None), dict(range_sensor="A")):
            with self.assertRaises(ValueError):
                model.configure(**settings)
        self.assertTrue(model.mismatches({}))

    def cycle(self, name, button=3, stop=None, distance=298):
        program = from_python((FOLDER / (name + ".py")).read_text(), wrapper_module="studio")
        self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
        keys = [[.1, button], [.3, 0]]
        if stop:
            keys.append([stop, 2])
        sim = Simulator({"button0":keys, "distance1":distance})
        result = Machine(program, sim).run(120)
        self.assertTrue(result["complete"])
        self.assertEqual([e[2] for e in result["events"] if e[1]=="stop"][-2:], ["B","C"])
        for event in result["events"]:
            if event[1]=="power":
                self.assertEqual(event[3], [16])
        return result

    def test_turns(self):
        for name, key, turns in [("turns",3,(16,12)),("compare",1,(14,10)),("compare",3,(20,16))]:
            angles = self.cycle(name,key)["angles"]
            for port,target in zip("BC",turns):
                self.assertAlmostEqual(angles[port], target*360, delta=4)

    def test_stop_button_and_range(self):
        for stamp in (1,40):
            result = self.cycle("turns",stop=stamp)
            self.assertLessEqual(max(e[0] for e in result["events"] if e[1]=="stop"),stamp+.04)
        self.assertEqual(self.cycle("travel", distance=2550)["angles"]["C"],0)
        result = self.cycle("travel",distance=[[0,298],[49,278]])
        self.assertIn("Check echo", [e[2] for e in result["events"] if e[1]=="write"])
        self.assertTrue(300 < result["angles"]["C"] < 370)

    def test_combined_travel(self):
        for name in ("turns", "compare", "travel"):
            self.assertEqual(self.cycle(name, distance=2550)["angles"]["B"], 0)
            early = self.cycle(name, distance=[[0,298]] + [[i/10 + 1, 298-i] for i in range(55)])
            self.assertEqual(early["angles"]["C"], 0)
            self.assertLess(early["angles"]["B"], 1000)
        for start in (47, 49):
            data = [[0,298]] + [[i/10 + 1, 298-i] for i in range(48)]
            data.extend([[start,250],[start+1,249]])
            result = self.cycle("travel", distance=data)
            self.assertIn("Check sled", [e[2] for e in result["events"] if e[1]=="write"])

    def test_lip_clearance(self):
        for offset in (-.5, .5):
            for sign in (-1, 1):
                inside = 61/2 - 3
                self.assertGreaterEqual(60/2 + sign*offset - inside, 2)
                self.assertGreater(inside - 48/2 - sign*offset - sin(radians(3.1)), 2.94)

    def test_duplicate_standalone_motor(self):
        for path in FOLDER.glob("*.py"):
            with self.subTest(path=path.name):
                source = path.read_text()
                self.assertIn('SLED = "C"', source)
                program = from_python(source.replace('SLED = "C"', 'SLED = "B"'), wrapper_module="studio")
                self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
                sim = Simulator({"button0": [[.1, 3], [.3, 0]], "distance1": 298, "distance2": 700})
                result = Machine(program, sim).run(120)
                self.assertTrue(result["complete"])
                self.assertFalse(any(e[1] == "power" for e in result["events"]))
                self.assertEqual([e[2] for e in result["events"] if e[1]=="write"], ["Use two ports"])
                self.assertTrue(all(a == 0 for a in sim.position.values()))


class Ropewalk(Simulator):
    """Conditional textile model, separate from the firmware's tacho feedback.

    World coordinates look along the yarn. B drives three opposite 1:1
    meshes, C faces back, so positive motor commands give the SAME world
    rotation. Pitch, friction and knot retention are assumptions for a
    sensitivity test. An unloaded shaft does not advance a strand.
    """

    def __init__(self, key=3, loss=6, diameter=2, pitch=31, grip=True,
                 friction=.14, tilt=0, blocked="", stop=200, confirm=True):
        super().__init__()
        self.key, self.loss, self.diameter = key, loss, diameter
        self.tilt, self.blocked, self.abort = tilt, blocked, stop
        self.pitch, self.grip, self.confirm = pitch, grip, confirm
        self.prompt = None
        self.head = self.winder = self.front = 0.
        # Sled + card sliding on the table, rail reaction and C cable drag.
        tension = (.12 * 9.81 * .23 + .03) / (1 - 2 * .15 * 40 / 100)
        # Does a tightening cone push the shoe despite bend and table drag?
        # 10 mm convergence, 8 mm radius, 4 g shoe, 0.15 shoe drag coefficient.
        beta = atan2(8, 10)
        self.thrust = tension * (1 - cos(beta) * exp(friction * beta)) - .004 * 9.81 * .15

    def advance(self, seconds):
        before = self.position.copy()
        super().advance(seconds)
        for port in self.running:
            requested = self.position[port] - before[port]
            duty = self.running[port][0]
            self.position[port] = before[port]
            if port != self.blocked:
                self.position[port] += requested * max(0, 1 - self.loss / abs(duty))
        if self.grip:
            self.head -= (self.position["B"] - before["B"]) / 360
            self.winder -= (self.position["C"] - before["C"]) / 360
        if self.thrust > 0 and self.head < self.winder <= 0:
            # The guide can slide up to a 30 mm fan. Reserve 10 mm at C.
            # Spread per turn is a material parameter, not a measured result.
            self.front = min(300, abs(self.winder) * self.pitch)

    @property
    def length(self):
        along = 2 * pi * self.winder * self.diameter / sqrt(3)
        return sqrt(max(0, self.front**2 - along**2))

    @property
    def eye(self):
        return self.front - self.length

    @property
    def card(self):
        return self.eye + 74.8 * sin(radians(self.tilt * min(1, abs(self.position["C"]) / 4320)))

    def display(self, op, args):
        if op == "write" and args[0] == "R yes, L no":
            self.prompt = self.now
        super().display(op, args)

    def read(self, kind, port=0):
        if kind == "distance":
            return round(298 - self.card)
        if kind == "button":
            if self.now >= self.abort:
                return 2
            if .1 <= self.now < .3:
                return self.key
            if self.prompt and self.confirm and self.now > self.prompt + .2:
                # Simulate an observer of the two independent scale marks.
                return 3 if 13 <= self.eye <= 17 and 13 <= self.card <= 17 else 1
            return 0
        return super().read(kind, port)


def execute(name, fixture):
    program = from_python((FOLDER / (name + ".py")).read_text(), wrapper_module="studio")
    return Machine(program, fixture).run(140)


class LoadedRopeTests(TestCase):
    def run_lesson(self, name, **kw):
        rig = Ropewalk(**kw)
        result = execute(name, rig)
        self.assertTrue(result["complete"])
        self.assertFalse(rig.running)
        self.assertEqual(rig.stopped, {"B": "brake", "C": "brake"})
        self.assertTrue(all(16 <= e[3][0] <= 24 for e in rig.trace if e[1] == "power"))
        return rig, [e[2] for e in rig.trace if e[1] == "write"]

    def test_useful_lay_and_fresh_samples(self):
        for name, key, b, c in [("turns", 3, 16, 12), ("compare", 1, 14, 10),
                                 ("compare", 3, 20, 16), ("travel", 3, 20, None)]:
            for loss in (6, 8):
                rig, screen = self.run_lesson(name, key=key, loss=loss)
                self.assertIn("OFF. Check lay", screen)
                self.assertAlmostEqual(-rig.head, b, delta=.02)
                self.assertGreater(rig.winder - rig.head, 3.9)
                # The 20/16 comparison is deliberately shorter than 16/12.
                self.assertGreater((rig.length - 18)*.95, 225)
                if c:
                    self.assertAlmostEqual(-rig.winder, c, delta=.02)
                else:
                    self.assertAlmostEqual(rig.eye, 15, delta=1)
                    self.assertLess(-rig.winder, 16)

    def test_reserve(self):
        # 35 mm fan, 12 mm pre-twist loss and a 10 mm tail.
        # Allow opposed 9 mm bindings and 5 percent relaxation.
        for c in (10, 12, 16):
            for diameter in (1.9, 2.0, 2.2):
                a = 340 - 35 - 12 - 10
                length = sqrt(a*a - (2*pi*diameter*c/sqrt(3))**2)
                self.assertLess(12 + a - length, 48)
                self.assertGreater((length - 18)*.95, 220)
        for key in (1,3):
            rig, screen = self.run_lesson("compare", key=key, pitch=28, tilt=.56, diameter=2.2, loss=8)
            self.assertIn("OFF. Check lay", screen)
            self.assertGreater((rig.length - 18)*.95, 220)

    def test_counts_cannot_certify_output(self):
        for name, key, c in [("turns", 3, 12), ("compare", 1, 10),
                              ("compare", 3, 16), ("travel", 3, 16)]:
            for fault in (dict(grip=False), dict(friction=.45)):
                rig, screen = self.run_lesson(name, key=key, **fault)
                self.assertGreaterEqual(rig.position["C"], c * 360 - 1)
                self.assertEqual(rig.length, 0)
                if name == "travel":
                    self.assertIn("Turn cap", screen)
                else:
                    self.assertIn("Check yarn", screen)
            for blocked in "BC":
                rig, screen = self.run_lesson(name, key=key, blocked=blocked)
                self.assertIn("Drive stalled", screen)
                self.assertEqual(rig.length, 0)
        short, _ = self.run_lesson("turns", pitch=16)
        self.assertLess(short.length, 200)

    def test_distance_needs_independent_agreement(self):
        for opts, reason in [(dict(grip=False, tilt=12), "Check sled"),
                             (dict(diameter=1.3), "Turn cap"),
                             (dict(confirm=False), "Check sled"),
                             (dict(stop=50), "Stopped"), (dict(loss=13), "Time limit")]:
            rig, screen = self.run_lesson("travel", **opts)
            self.assertIn(reason, screen)
            self.assertNotIn("OFF. Check lay", screen)
            if "tilt" in opts:
                self.assertGreater(rig.card, 14)
                self.assertEqual(rig.eye, 0)
