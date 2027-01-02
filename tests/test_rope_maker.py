"""Exercise the same sources the builder opens, with simulated inputs only."""
from functools import cache
import re
from math import acos, cos, exp, pi, radians, sin, sqrt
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
        cls = model.configure(head="D", sled="A", feed="B", range_sensor=2, gate=3)
        self.assertEqual(cls.profile.wiring, {"D":"medium","A":"large","B":"large","2":"ultrasonic","3":"color"})
        self.assertEqual(snippet(cls, ["r.test_head()"]).motor_mask, 8)
        for settings in (dict(head="C"), dict(feed="C"), dict(gate=1), dict(sled=4), dict(range_sensor=None), dict(range_sensor="A")):
            with self.assertRaises(ValueError):
                model.configure(**settings)
        self.assertTrue(model.mismatches({}))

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
                self.assertEqual([e[2] for e in result["events"] if e[1]=="write"], ["Check ports"])
                self.assertTrue(all(a == 0 for a in sim.position.values()))


def feed(h, gap, tension=.30, friction=.14, grams=2.5, slide=.074, height=25, radius=8):
    """Net mN toward the three eyes, including reaction at feet or lids."""
    forward = lift = 0
    for sign in (-1, 0, 1):
        x = sign * radius * sqrt(3) / 2
        y = height + (radius if sign == 0 else -radius / 2)
        dy = (35.6 if sign == 0 else 19.6) - y
        dx = sign * 16 - x
        head = sqrt(h*h + dx*dx + dy*dy)
        # Centre of the cord falls gently from the guide to the single eye.
        join = height + (20.6-height)*gap/(360-h-48)
        tail = sqrt(gap*gap + x*x + (join-y)**2)
        cosine = (h*gap + dx*x - dy*(join-y)) / (head*tail)
        pull = exp(friction * acos(max(-1, min(1, cosine))))
        forward += h/head - pull*gap/tail
        lift += dy/head + pull*(join-y)/tail
    return forward*tension*1000/3 - slide*abs(9.81*grams-lift*tension*1000/3)


CASES = (("turns", 3, 17, 15), ("compare", 1, 16, 14),
         ("compare", 3, 18, 16), ("travel", 3, 20, None))


@cache
def program(name):
    code = from_python((FOLDER / (name + ".py")).read_text(), wrapper_module="studio")
    if not Lesson(code).compile().startswith(b"LEGO"):
        raise AssertionError(name)
    return code


class Ropewalk(Simulator):
    """A conditional helix and a one-way line, with independent shaft starts.

    Positive B through three parallel reversing meshes and positive C facing
    back give the same rotation in world coordinates. D takes up underneath.
    No slip in the hitches or between layers is assumed for a healthy run.
    """
    def __init__(self, key=3, diameter=2, friction=.4, lost=0, initial=5,
                 delays=(.1, .025, .075), hardware=True, blocked="", break_at=999,
                 stop=999, confirm=True, grip=True, scale=1, tilt=0):
        super().__init__()
        self.key, self.diameter, self.friction = key, diameter, friction
        self.lost, self.initial, self.tilt = lost, initial, tilt
        self.delay = dict(zip("BCD", delays))
        self.speeds = dict(B=15.6, C=10.5, D=10.5) if hardware else dict.fromkeys("BCD", 10)
        self.blocked, self.break_at, self.abort = blocked, break_at, stop
        self.grip, self.confirm, self.scale = grip, confirm, scale
        self.prompt = None
        self.shoe, self.gap, self.length = 88., 88., 0.
        self.eye = self.pull = self.slack = 0.
        self.minimum = 1000
        self.starts = {}

    def motor(self, ports, speeds, duration, power=False):
        for port in ports:
            if port in self.starts:
                raise AssertionError("Repeated start on " + port)
            self.starts[port] = self.now + self.delay[port]
        super().motor(ports, speeds, duration, power)

    def advance(self, seconds):
        before = self.position.copy()
        super().advance(seconds)
        for port, (speed, _) in self.running.items():
            dt = min(seconds, max(0, self.now - self.starts[port]))
            if port == self.blocked:
                dt = 0
            self.position[port] = before[port] + dt * speed * self.speeds[port] * self.scale
        if not self.grip:
            return
        n = self.position["C"] / 360
        if not n:
            self.eye = self.initial * min(1, self.position["B"] / (self.twist * 360))
            return
        # Explicit force budget at a 90 degree fairlead. 0.75 mN m at
        # the drum and a guide coefficient of 0.25 are trial inputs.
        available = .75 / (237 / (16 * pi) / 1000) / exp(.25 * pi/2)
        wound = self.position["D"] * 237 / 2880
        net = feed(360-self.shoe, self.gap, .35, self.friction, 5, .25)
        if wound <= self.break_at:
            self.pull = max(self.pull, -net)
            self.minimum = min(self.minimum, available + net)
            if available + net > 0:
                self.shoe = min(325, max(self.shoe, 88 + wound))
        if net > 0:
            # A free front may lead the drum. The line cannot push back.
            self.shoe = min(325, max(self.shoe, 22 + 23*n + self.gap))
        self.slack = max(self.slack, self.shoe - 88 - wound)
        # Join tangent to the helix, 10 mm for the common hitch. Keep
        # the eye motion separate from the encoder and optical checks.
        r = self.diameter / sqrt(3)
        arc = 2*pi*r*n
        k = sqrt(64-r*r) / arc
        remaining = self.shoe - 10 - self.initial + self.lost*min(1, n/12)
        axial = sqrt(max(0, remaining**2 - ((1+k)*arc)**2))
        self.eye = self.shoe - 10 - axial
        self.length = axial / (1+k)
        self.gap = axial - self.length

    @property
    def card(self):
        return self.eye + 74.8*sin(radians(self.tilt*min(1, self.position["C"]/4320)))

    def display(self, op, args):
        if op == "write" and args[0] == "R yes, L no":
            self.prompt = self.now
        super().display(op, args)

    def read(self, kind, port=0):
        if kind == "distance":
            return round(318 - self.card)
        if kind == "reflection":
            return 65 if self.shoe >= 322 else 9
        if kind == "button":
            if self.now >= self.abort:
                return 2
            if .1 <= self.now < .3:
                return self.key
            if self.prompt and self.confirm and self.now > self.prompt + .2:
                marks = all(19 <= x-self.initial <= 23 for x in (self.eye, self.card))
                reached = self.shoe == 325 and self.gap <= 25
                return 3 if marks and abs(self.eye-self.card) <= 2 and reached else 1
            return 0
        return super().read(kind, port)


class LoadedRopeTests(TestCase):
    def cycle(self, case, rig):
        name, rig.key, rig.twist, _ = case
        result = Machine(program(name), rig).run(150)
        self.assertTrue(result["complete"])
        self.assertFalse(rig.running)
        self.assertEqual(rig.stopped, {"B": "brake", "C": "brake", "D": "float"})
        return [e[2] for e in rig.trace if e[1] == "write"]

    def test_driven_front(self):
        for case in CASES:
            for i, d in enumerate((1.9, 2., 2.2)):
                for j, mu in enumerate((0, .1, .2, .3, .4)):
                    with self.subTest(case=case, diameter=d, friction=mu):
                        rig = Ropewalk(diameter=d, friction=mu, lost=3.3*j/4,
                                       initial=(5,12)[j%2], hardware=j!=2,
                                       delays=(i*.05, j*.025, .1-j*.025))
                        self.assertIn("OFF. Check lay", self.cycle(case, rig))
                        self.assertEqual(rig.shoe, 325)
                        self.assertGreater(rig.minimum, 0)
                        self.assertLessEqual(rig.gap, 25)
                        self.assertGreater((rig.length-18)*.90, 200)
                        self.assertLess(rig.eye, 48)
                        self.assertAlmostEqual(rig.position["B"], case[2]*360, delta=7)
                        self.assertAlmostEqual(rig.position["D"], 2881, delta=3)
                        turns = rig.position["C"]/360
                        if case[3]:
                            self.assertAlmostEqual(turns, case[3], delta=.014)
                        else:
                            self.assertLess(turns, 18)
                            self.assertAlmostEqual(rig.eye-rig.initial, 21, delta=1)
                        if mu == .4:
                            self.assertGreater(rig.pull, 0)

    def test_feed_winds_from_below(self):
        # A large motor turns about its local -X at positive speed. The
        # thread comes from the stop at lower x and meets the sleeve from
        # below, so its lowest point has to move toward +x.
        rows = [r.split() for r in (FOLDER / "cad/model.ldr").read_text().splitlines()]
        _, d = [r for r in rows if r[-1:] == ["95658.dat"]]
        x, _, _, a, _, _, b, _, _, c, _, _ = map(float, d[2:14])
        self.assertEqual((x, a, b, c), (410, 0, 0, 1))
        bottom = c  # x component of (-a, -b, -c) x (0, 1, 0)
        for name in ("turns", "travel", "compare"):
            source = (FOLDER / f"{name}.py").read_text()
            speed, = re.findall(r"motor_start_at\(FEED, (-?\d+)\)", source)
            self.assertGreater(bottom * int(speed), 0)

    def test_force_envelope(self):
        self.assertLess(feed(35, 22, friction=.2), 0)
        for f in (0, .1, .14, .15, .2, .3, .4):
            for gap in (15, 18, 22, 25, 50, 88):
                self.assertGreater(min(feed(h, gap, .35, f, 5, .25)
                                       for h in range(35, 273)), -50)

    def test_faults(self):
        for case in CASES:
            for kw, reason in [(dict(blocked="B"), "Drive stalled"),
                               (dict(blocked="C"), "Drive stalled"),
                               (dict(blocked="D"), "Feed stalled"),
                               (dict(break_at=110), "Check sled" if case[0]=="travel" else "Check thread"),
                               (dict(break_at=212), "Check thread"),
                               (dict(stop=1), "Stopped"), (dict(stop=40), "Stopped")]:
                with self.subTest(case=case, fault=kw):
                    rig = Ropewalk(**kw)
                    screen = self.cycle(case, rig)
                    self.assertIn(reason, screen)
                    self.assertNotIn("OFF. Check lay", screen)
                    stops = [e[0] for e in rig.trace if e[1] == "stop"]
                    if "stop" in kw:
                        self.assertLessEqual(max(stops), rig.abort+.03)
                    if "blocked" in kw:
                        self.assertLess(max(stops)-rig.starts[rig.blocked], .51)

    def test_distance_and_confirmation(self):
        for opts, reason in [(dict(diameter=1.3), "Turn cap"),
                             (dict(tilt=3), "Check sled"), (dict(confirm=False), "Check sled"),
                             (dict(scale=.25), "Time limit")]:
            self.assertIn(reason, self.cycle(CASES[-1], Ropewalk(**opts)))

    def test_echoes(self):
        for case in CASES:
            for data in (2550, [[0, 318], [2, 295]],
                         [[0, 318]]+[[1+i/10, 318-i] for i in range(49)]):
                rig = Simulator({"button0":[[.1,case[1]],[.3,0]], "distance1":data})
                words = self.cycle(case, rig)
                self.assertTrue("Check echo" in words or "Check sled" in words)
                self.assertEqual(rig.position["C"], 0)

    def test_no_lay_and_wrong_start_flag(self):
        class NoLay(Ropewalk):
            def read(self, kind, port=0):
                if kind == "reflection":
                    return 65 if self.position["D"] > 2800 else 9
                return super().read(kind, port)

        for case in CASES:
            self.assertIn("Turn cap" if case[0]=="travel" else "Check yarn",
                          self.cycle(case, NoLay(grip=False)))
            rig = Ropewalk()
            rig.shoe = 325
            self.assertIn("Check flag", self.cycle(case, rig))
            self.assertFalse(rig.starts)
