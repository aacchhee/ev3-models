"""Standalone programs and mechanical phase, without a hardware connection."""
import math
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from models import PROFILES
from tests.test_profiles import snippet

KEY = "chebyshev-wheelchair"
ROOT = Path(__file__).parents[1] / "robots" / KEY


def hand(wheel):
    """Motor advance in radians for one wheel revolution from the forward crank."""
    z, y = 7 - 2*math.cos(wheel), -4 - 2*math.sin(wheel)
    factor = math.sqrt(144 / (z*z + y*y) - 1)
    x, h = 4 + y*factor, 7 - z*factor
    angle = math.atan2(h, x) + math.acos(math.hypot(x, h) / 4)
    return (math.radians(-107.41080314973588) - angle) % math.tau


def travel(degrees):
    turns, phase = divmod(degrees, 360)
    low, high = 0, math.tau
    for _ in range(20):
        mid = (low + high) / 2
        if hand(mid) < math.radians(phase):
            low = mid
        else:
            high = mid
    return (math.tau * turns + mid) * 28


class Trace(Simulator):
    def log(self, *event):
        self.trace.append([self.now, *event])

    def read(self, kind, port=0):
        if kind == "button" and not hasattr(self, "opening"):
            self.opening = {k: v[0] for k, v in self.screen.items()}
        if kind == "angle":
            yaw = round(math.degrees((travel(-self.position["C"])-travel(-self.position["B"]))/88))
            return -yaw if self.inputs.get("crossed") else yaw
        if kind == "distance" and self.inputs.get("wall"):
            return round(self.inputs.get("start",700) - travel(-self.position["C"]))
        if kind == "degrees" and port == "B" and self.inputs.get("jam"):
            return 0
        return super().read(kind, port)


class ChairTests(TestCase):
    def test_roles(self):
        cls = PROFILES[KEY].configure(left_motor="A", right_motor="D", eyes=4)
        self.assertEqual(cls.profile.wiring, {"A": "large", "D": "large", "4": "ultrasonic", "3": "gyro"})
        self.assertEqual(snippet(cls, ["r.test_hands()"]).motor_mask, 9)
        self.assertEqual(cls.ratio, -1)
        with self.assertRaises(ValueError):
            PROFILES[KEY].configure(right_motor="C")

    def ride(self, name, **inputs):
        program = from_python((ROOT / (name + ".py")).read_text(), wrapper_module="studio")
        self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
        sim = Trace({"button0": [[.1, 3], [.3, 0]], "distance2": 700, **inputs})
        result = Machine(program, sim).run(42)
        self.assertTrue(result["complete"])
        for port in "CB":
            events = [e for e in result["events"] if e[1] in ("power", "stop") and e[2] == port]
            self.assertEqual(events[-1][1], "stop")
            self.assertTrue(all(-40 <= e[3][0] < 0 for e in events if e[1] == "power"))
        return sim

    def test_short_floor_trial(self):
        trace = [[.12, 1], [.28, 0]]
        sim = self.ride("drive", button0=trace)
        self.assertEqual(sim.opening["0,0"], "Test LEFT")
        self.assertEqual(sim.opening["0,10"], "Run RIGHT")
        self.assertEqual(sim.screen["0,0"][0], "Forward?")
        self.assertEqual(sim.screen["0,10"][0], "Reset 123-130")
        for port in "CB":
            self.assertAlmostEqual(-sim.position[port], 55, delta=2)
            self.assertGreater(travel(-sim.position[port]), 41)
        for inputs in (dict(jam=True, button0=trace), dict(button0=trace + [[1.6, 2]])):
            fault = self.ride("drive", **inputs)
            self.assertLess(max(map(abs, fault.position.values())), 40)

    def test_crossed_sides(self):
        sim = self.ride("drive", crossed=True)
        self.assertEqual(sim.screen["0,0"][0], "Drive fault")
        self.assertEqual(sim.screen["0,10"][0], "Check B/C sides")
        self.assertLess(-sim.position["B"], 430)

    def test_angles(self):
        for name, left, right in [("drive", 360, 720), ("smooth", 720, 720)]:
            sim = self.ride(name, wall=True, start=700)
            self.assertAlmostEqual(-sim.position["C"], left, delta=2)
            self.assertAlmostEqual(-sim.position["B"], right, delta=2)

    def test_stops(self):
        for name in ("wall", "smooth", "drive"):
            for inputs in (dict(jam=True), dict(button0=[[.1, 3], [.3, 0], [2, 2]])):
                sim = self.ride(name, **inputs)
                self.assertLess(max(map(abs, sim.position.values())), 50)
        for name in ("wall", "smooth"):
            for reading in (0, 179, 2550):
                self.assertEqual(self.ride(name, distance2=reading).position["C"], 0)
            sim = self.ride(name, distance2=[[0, 700], [2, 155]])
            self.assertLess(abs(sim.position["B"]), 50)

    def test_speed_experiment(self):
        sim = self.ride("smooth", wall=True)
        values = [int(v[0]) for v in sim.screen.values() if v[0].isdigit()]
        self.assertEqual(len(values), 4, sim.screen)
        self.assertGreater(values[0] - values[1], 12)
        self.assertLessEqual(abs(values[3] - values[2]), 2)
        self.assertAlmostEqual(sum(values[2:]), 88, delta=2)

    def test_duplicate_standalone_motor(self):
        for path in ROOT.glob("*.py"):
            with self.subTest(path=path.name):
                source = path.read_text()
                self.assertIn('RIGHT = "B"', source)
                program = from_python(source.replace('RIGHT = "B"', 'RIGHT = "C"'), wrapper_module="studio")
                self.assertTrue(Lesson(program).compile().startswith(b"LEGO"))
                sim = Simulator({"button0": [[.1, 3], [.3, 0]], "distance1": 240, "distance2": 700})
                result = Machine(program, sim).run(120)
                self.assertTrue(result["complete"])
                self.assertFalse(any(e[1] == "power" for e in result["events"]))
                self.assertTrue(all(a == 0 for a in sim.position.values()))


class Floor(Trace):
    """Unequal motor losses and an independent wheel/floor interface."""
    def __init__(self, wall, slip=0, phase=0, losses=(3, 5), drag=0.25):
        super().__init__({"button0": [[.1, 3], [.3, 0]]})
        self.wall, self.slip, self.phase = wall, slip, phase
        self.losses = dict(zip("BC", losses))
        self.drag = drag
        self.tracks = []
        self.contact = {}
        self.at_index = self.restart = None

    def motor(self, ports, speeds, duration, power=False):
        effective = [math.copysign(max(0, abs(v)-self.losses[p]), v)
                     for p, v in zip(ports, speeds)]
        super().motor(ports, effective, duration, power)

    def read(self, kind, port=0):
        if kind == "angle":
            if self.drag > .68 or self.inputs.get("frozen"):
                return 0
            return round(math.degrees((self.contact.get("C",0)-self.contact.get("B",0))/88))
        if kind == "distance":
            return round(self.wall - sum(self.contact.values())/2)
        return super().read(kind, port)

    def advance(self, dt):
        super().advance(dt)
        if not self.contact or self.running:
            for p in "BC":
                wheel = travel(-self.position[p]+self.phase)-travel(self.phase)
                self.contact[p] = wheel*(1-self.slip)
            if self.at_index is None and all(-round(self.position[p]) >= 359 for p in "BC"):
                self.at_index = self.now
            if self.at_index and self.restart is None and -self.position["B"] > 363:
                self.restart = self.now
            self.tracks.append((self.now,self.contact["C"],self.contact["B"]))

    def drive_ok(self):
        # Track 88, ball 128 mm aft, 0.4 tyre friction, 0.9 kg, centre 58 mm aft.
        traction = 0.4*0.9*9.81*(128-58)/256
        if self.drag*135.35 > traction*88 or self.restart is None:
            return False
        _, inside, outside = self.tracks[-1]
        straight = next((l+r)/2 for t,l,r in self.tracks if t >= self.at_index)
        yaw = math.degrees((outside-inside)/88)
        return (158 <= straight <= 194 and abs(inside-straight)<3 and
                100 <= yaw <= 130 and self.restart-self.at_index >= .18)


class LoadedChair(TestCase):
    def run_chair(self, name, sim):
        code = (ROOT/(name+".py")).read_text()
        result = Machine(from_python(code, wrapper_module="studio"),sim).run(44)
        self.assertTrue(result["complete"])
        self.assertFalse(sim.running)
        return [v[0] for v in sim.screen.values()]

    def test_index_then_pivot(self):
        for load in [(3,5),(5,4),(2,4)]:
            floor = Floor(700, losses=load)
            self.assertIn("L / R degrees", self.run_chair("drive",floor))
            self.assertTrue(floor.drive_ok())
        for floor in (Floor(700,slip=1),Floor(700,drag=1.1),Floor(700,slip=.16)):
            self.assertIn("Drive fault", self.run_chair("drive",floor))
            self.assertFalse(floor.drive_ok())

    def test_stationary_drift_before_turn(self):
        class Drifting(Floor):
            def read(self, kind, port=0):
                value = super().read(kind, port)
                return round(value - .7 * self.now) if kind == "angle" else value

        floor = Drifting(700, slip=.16)
        self.assertIn("Check gyro", self.run_chair("drive", floor))
        self.assertFalse(any(e[1] == "power" for e in floor.trace))

    def test_stationary_echo(self):
        class Initial(Floor):
            def read(self, kind, port=0):
                value = super().read(kind, port)
                if kind == "distance":
                    self.calls += 1
                    if self.calls == 1:
                        return self.start_read
                return value

        for value in (686, 714, 180, 900):
            floor = Initial(700)
            floor.calls = 0
            floor.start_read = value
            readings = self.run_chair("smooth", floor)
            if value in (180, 900):
                self.assertIn("Check echo/range", readings)
                self.assertFalse(any(e[1] == "power" for e in floor.trace))
            else:
                a, b, c, d = [int(k) for k in readings if k.isdigit()]
                self.assertGreater(a - b, 10)
                self.assertLessEqual(abs(c - d), 3)

    def test_shared_boundary_echo(self):
        class Outlier(Floor):
            def read(self, kind, port=0):
                value = super().read(kind, port)
                if kind == "distance" and self.first_echo is None:
                    self.first_echo = self.now
                if kind == "distance" and abs(self.now - self.first_echo - 10.18) < .009:
                    self.hits += 1
                    return value + 10
                return value

        floor = Outlier(700)
        floor.first_echo = None
        floor.hits = 0
        readings = self.run_chair("smooth", floor)
        self.assertEqual(floor.hits, 1)
        a, b, c, d = [int(k) for k in readings if k.isdigit()]
        self.assertGreater(a - b, 10)
        self.assertLessEqual(abs(c - d), 3)

    def test_loaded_yaw(self):
        for loss in (0,.03,.06):
            floor = Floor(700, slip=loss, phase=1.3, losses=(5,6), drag=.55)
            self.assertIn("L / R degrees", self.run_chair("drive",floor))
            self.assertTrue(floor.drive_ok())
            self.assertAlmostEqual(-floor.position["C"],360,delta=3)
            self.assertAlmostEqual(-floor.position["B"],720,delta=3)
        floor = Floor(700)
        floor.inputs["frozen"] = True
        self.assertIn("Drive fault", self.run_chair("drive",floor))
        self.assertLess(-floor.position["B"],455)

    def test_wall_and_ripple(self):
        from statistics import median
        samples = []
        for phase in [-1,0,1]:
            floor = Floor(500,phase=phase)
            self.assertIn("Wall mm", self.run_chair("wall",floor))
            self.assertLessEqual(abs(floor.read("distance")-180),3)
            chair = Floor(700,phase=phase)
            a,b,c,d = (int(x) for x in self.run_chair("smooth",chair) if x.isdigit())
            samples.append((abs(a-b),abs(c-d)))
            self.assertGreater(c+d,30)
        even, compensated = zip(*samples)
        self.assertLess(median(compensated),median(even))
        for name in ("wall","smooth"):
            floor = Floor(500 if name=="wall" else 700,slip=1)
            self.run_chair(name,floor)
            self.assertGreater(floor.position["B"],-60)
            self.assertIn("Check echo/range", [x[0] for x in floor.screen.values()])
            self.assertEqual(floor.contact["B"],0)

    def test_measured_start_and_braked_echo(self):
        class Echo(Floor):
            def read(self, kind, port=0):
                if kind == "distance" and self.running:
                    raise AssertionError("Power on during an echo")
                return super().read(kind, port)

        for wrong in (469, 531, 700):
            floor = Echo(wrong)
            self.assertIn("Check echo/range", self.run_chair("wall", floor))
            self.assertEqual(floor.position["B"], 0)
        for start in (470, 500, 530):
            floor = Echo(start)
            self.assertIn("Wall mm", self.run_chair("wall", floor))
            self.assertAlmostEqual(floor.read("distance"), 180, delta=3)
        self.run_chair("smooth", Echo(700))

    def test_inside_hand_settles(self):
        class Settling(Floor):
            def advance(self, dt):
                super().advance(dt)
                if self.position["B"] < -375:
                    self.position["C"] = -self.rest

        for rest in (357, 358, 360, 366, 367):
            floor = Settling(700)
            floor.rest = rest
            text = self.run_chair("drive", floor)
            if 358 <= rest <= 366:
                self.assertIn("L / R degrees", text)
                self.assertAlmostEqual(-floor.position["B"], 720, delta=3)
            else:
                self.assertIn("Drive fault", text)
                self.assertLess(-floor.position["B"], 390)

    def test_unchanging_or_receding_echo(self):
        for name,start in [("wall",500),("smooth",700)]:
            for mm in (start, [[0,start],[2,start+30]], [[0,start],[3,start-45]]):
                sim = Trace({"button0":[[.1,3],[.3,0]],"distance2":mm})
                self.assertIn("Check echo/range",self.run_chair(name,sim))
                self.assertLess(travel(-sim.position["C"]),105)

    def test_slow_false_return_is_bounded_by_the_start(self):
        class FalseEcho(Trace):
            def read(self, kind, port=0):
                if kind == "distance":
                    return round(500 + .24*self.position["C"])
                return super().read(kind,port)
        sim = FalseEcho({"button0":[[.1,3],[.3,0]]})
        self.assertIn("Check echo/range",self.run_chair("wall",sim))
        self.assertLess(travel(-sim.position["C"]),425)

    def test_prompt_delay_and_errors(self):
        for name in ("wall","smooth","drive"):
            self.assertIn("Operator stop",self.run_chair(name,Trace(
                {"button0":[[.1,3],[.3,0],[.65,2],[.7,0]]})))
            jam = Trace({"jam":True, "button0":[[.1,3],[.3,0]],"distance2":500 if name == "wall" else 700})
            self.assertIn("Drive fault",self.run_chair(name,jam))
            if name != "drive":
                lost = Trace({"button0":[[.1,3],[.3,0]],"distance2":2550})
                self.assertIn("Check echo/range",self.run_chair(name,lost))
