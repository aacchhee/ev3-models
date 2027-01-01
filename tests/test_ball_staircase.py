"""Linkage, rolling and optical fixtures for the actual standalone programs."""
import cmath
import math
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from models import PROFILES
from tests.test_profiles import snippet

KEY = 'ball-staircase'
ROOT = Path(__file__).parents[1] / 'robots' / KEY
BUTTONS = [[.1, 3], [.25, 0], [.4, 3], [.55, 0], [.7, 3], [.85, 0]]


def lift(angle):
    v = -2 + 8j + cmath.exp(1j * math.radians(angle - 90))
    a = cmath.phase(v) + math.acos((abs(v)**2 - 55) / (6 * abs(v)))
    return -24 * math.sin(a)


def descent(floor, wall, entry=0):
    # Solid sphere with losses proportional to weight and centripetal load.
    t, v2 = 0, entry**2
    for radius, length, drop in [(40, 40 * math.pi, 9), (0, 98, 11), (42, 42 * math.pi, 9)]:
        for _ in range(300):
            ds = length / 300
            force = 9810 * (drop / length - floor) - (wall * v2 / radius if radius else 0)
            q = v2 + 10 / 7 * force * ds
            if q <= 0:
                return math.inf
            t += 2 * ds / (math.sqrt(v2) + math.sqrt(q))
            v2 = q
    return t


class Stair(Simulator):
    """Each gate reading comes from the marble's location, independent of the goal."""
    def __init__(self, fault='', floor=.015, wall=.1, direction=1, start=180,
                 sag=0, lag=0, brake=.018, dead=0, refresh=.02, delay=0,
                 rebound=0, load=0, shift=0, **inputs):
        super().__init__({'button0': BUTTONS, **inputs})
        self.fault = fault
        self.angle, self.direction = start, direction
        self.sag, self.load = sag, load
        self.fast = inputs.get("entry", 0)
        self.transit = descent(floor, wall, self.fast)
        accel = 9810 * 5 / 7 * (1.5 / math.hypot(22, 1.5) - floor)
        self.roll = math.sqrt(48 / accel) if accel > 0 else math.inf
        self.lag, self.brake, self.dead = lag, brake, dead
        self.refresh, self.next_read, self.light_now = refresh, shift, 7
        self.wait, self.bounce = delay, rebound
        self.velocity = 0
        self.place = -1 if fault == 'missing' else 1
        self.due = None
        self.cross = [0] * 5
        self.arrivals, self.scores = [], []
        self.reverse, self.coast = 0, 0
        self.negative, self.retries = False, 0
        self.fault_at = None
        self.peak, self.low, self.max_angle = 0, 0, 0
        self.moving_at_end = None

    def log(self, *event):
        self.trace.append([self.now, *event])
        if event[0] == 'power':
            power = event[2][0]
            self.peak = max(self.peak, power)
            self.low = min(self.low, power)
            if power < 0:
                self.negative = True
            if power > 0 and self.negative:
                self.retries += 1
                self.negative = False

    def display(self, kind, args):
        super().display(kind, args)
        if self.now > 1 and kind == 'write' and self.screen.get('0,0',[''])[0] == 'Centre stops':
            n = self.screen.get('0,20',[0])[0]
            if n and int(n) > len(self.scores):
                self.scores.append(self.now)

    def read(self, kind, port=0):
        if kind == 'button' and self.fault == 'stop' and self.now >= 2:
            return 2
        if kind != 'reflection':
            return super().read(kind, port)
        if self.now < .4:
            return 7
        if self.now < .7:
            return 11 if self.fault == 'contrast' else 70
        if self.now >= self.next_read:
            self.next_read += self.refresh * (1 + math.floor((self.now - self.next_read) / self.refresh))
            self.light_now = 70 if self.place == 1 else 7
            if self.arrivals and self.now < self.arrivals[-1] + self.bounce:
                self.light_now = 7 if self.now % .08 < .04 else 70
            if self.fault == 'glints' and self.now % .45 < .04:
                self.light_now = 70
            if self.fault == 'held':
                self.light_now = 7 if self.now % 1.5 < .1 else 70
        phase = self.position['A'] % 720
        if self.fault == 'false_laps' and self.position['A'] >= self.inputs['onset']:
            return 70 if phase >= self.inputs['onset'] or phase < 150 else 7
        if self.fault == 'flash' and 656 <= phase < 665:
            return 70
        if self.fault == 'premature' and self.position['A'] > 4704:
            return 70
        if self.fault_at and self.now >= self.fault_at + self.inputs.get('block_gate', 1e6):
            return self.inputs.get('level', 70)
        return self.light_now

    def advance(self, dt):
        old = self.position['A']
        power = self.running.get('A', (0,))[0]
        super().advance(dt)
        sign = 1 if power > 0 else -1
        speed = sign * max(0, abs(power) - self.dead) * (8.5 if self.lag else 10)
        tau = (self.lag if power else self.brake) if self.lag else 0
        if 234 < old < 244 and self.fault == 'recover' and not hasattr(self, 'free'):
            self.free = self.now + .55
        if self.now < getattr(self, 'free', 0) or self.fault in ('locked', 'off') or self.now < self.inputs.get('jam', 0):
            speed = tau = 0
        if self.fault == 'wrong':
            speed = -speed
        if tau:
            fraction = math.exp(-dt / tau)
            step = speed * dt + (self.velocity - speed) * tau * (1 - fraction)
            self.velocity = speed + (self.velocity - speed) * fraction
        else:
            step = speed * dt
            self.velocity = speed
        self.position['A'] = old + step
        self.max_angle = max(self.max_angle, old + step)
        if step < 0:
            self.reverse -= step
            if not power:
                self.coast -= step
        if not self.fault_at and self.position['A'] > 1077 and not power:
            self.fault_at = self.now + 2.75
        if self.fault == 'false_laps' and self.position['A'] > 150:
            self.place = -1
            self.due = None
        if self.place < 0 or self.fault in ('disconnected', 'held'):
            return
        if self.place == 5:
            if self.now >= self.due:
                self.place = 0
                self.due = None
                # Upper speed bound. The optical spot sees the ball at
                # the outlet as soon as the receiving tread is low enough.
                if self.fast and lift(self.angle + self.direction * self.position['A']) <= -4:
                    self.cross[0] += 1
                    self.arrivals.append(self.now)
                    self.place = 1
            return
        h = lift(self.angle + self.direction * self.position['A'])
        drop = [-4 - h - self.sag, 2*h - 11, -2*h - 11, 2*h - 11, -4 - h][self.place]
        if self.due is None:
            if self.fast and self.place == 4:
                if drop >= 0:
                    self.due = self.now + .15
            elif drop >= 1.5 + self.load:
                self.due = self.now + self.roll
        elif self.now >= self.due:
            self.due = None
            if drop < 0:
                return
            self.cross[self.place] += 1
            self.place += 1
            if self.place == 5:
                self.due = self.now + self.transit + self.wait + self.inputs.get("hesitate", {}).get(len(self.arrivals)+1, 0)
            if self.place == 1:
                self.arrivals.append(self.now)

    def finish(self):
        self.moving_at_end = bool(self.running)
        super().finish()


def execute(name, target=4, goal=5, **inputs):
    src = (ROOT / (name + '.py')).read_text()
    src = src.replace('target = 4', 'target = ' + str(target)).replace('goal = 5', 'goal = ' + str(goal))
    program = from_python(src, wrapper_module='studio')
    full = Lesson(program).compile()
    body = src[src.index('@classroom'):src.index('if __name__')]
    assert full == Lesson(from_python(body, wrapper_module='studio')).compile()
    sim = Stair(**inputs)
    result = Machine(program, sim).run(165)
    assert result['complete']
    sim.status = sim.screen['0,0'][0]
    sim.count = int(sim.screen['0,20'][0])
    sim.measured = float(sim.screen['0,40'][0])
    return sim

class StaircaseTests(TestCase):
    def test_roles(self):
        cls = PROFILES[KEY].configure(crank='B', gate=3)
        self.assertEqual(cls.profile.wiring, {'B': 'large', '3': 'color'})
        self.assertEqual(snippet(cls, ['r.try_crank()']).motor_mask, 2)

    def check(self, name, success=True, **kw):
        s = execute(name, **kw)
        self.assertFalse(s.moving_at_end)
        self.assertLessEqual(s.peak, 27)
        self.assertGreaterEqual(s.low, -16)
        self.assertLessEqual(s.retries, 1)
        self.assertEqual(s.count, len(s.scores))
        self.assertEqual(s.status, 'Done' if success else 'Stopped')
        if success:
            goal = kw.get('goal', 5)
            self.assertGreater(s.peak, 0)
            self.assertEqual(s.count, goal)
            self.assertEqual(s.cross, [goal] * 5)
            self.assertAlmostEqual(math.remainder(s.position['A'], 360), 0, delta=6)
            for arrival, vote in zip(s.arrivals, s.scores):
                self.assertGreaterEqual(vote - arrival, .10)
            if name == 'pace' and goal >= 3:
                self.assertAlmostEqual(s.measured, 120 / (s.scores[-1] - s.scores[-3]), delta=.051)
        else:
            self.assertEqual(s.count, 0)
        return s

    def test_returns(self):
        for name in ['count', 'pace', 'release']:
            s = self.check(name)
            self.assertAlmostEqual(s.position['A'], 3600, delta=6)
            self.assertAlmostEqual(s.measured, 4, delta=.15)

    def test_fast_loaded_return(self):
        for name in ['count', 'pace', 'release']:
            with self.subTest(name=name):
                self.check(name, entry=205, floor=0, wall=0)

    def test_high_shim(self):
        # A high strip and a short span steepen the last rolling surface.
        drop = 22 * 2.75 / math.hypot(17.5, 2.75)
        self.assertLess(math.sqrt(10 * 9810 * drop / 7), 220)
        for name in ['count', 'pace', 'release']:
            with self.subTest(name=name):
                self.check(name, entry=220, floor=0, wall=0)

    def test_feedback(self):
        for target in [3, 3.5, 4]:
            s = self.check('pace', target=target, direction=-1, lag=.038, dead=6, floor=.025, wall=.2)
            self.assertAlmostEqual(s.measured, target, delta=.15)

    def test_three_turns(self):
        s = self.check('pace', delay=5, target=3, goal=6)
        self.assertAlmostEqual(s.max_angle, 6480, delta=6)
        self.assertLess(s.scores[0], 30)
        self.assertAlmostEqual(s.measured, 3, delta=.15)

    def test_delayed_loaded_pace(self):
        for target in [3.5, 4]:
            s = self.check('pace', target=target, goal=6, delay=5, direction=-1,
                           lag=.04, dead=6, refresh=.04, rebound=.22, floor=.025,
                           wall=.2, sag=.5, load=.5)
            self.assertAlmostEqual(s.measured, target, delta=.15)
            self.assertAlmostEqual(120 / (s.arrivals[-1] - s.arrivals[-3]), target, delta=.15)

    def test_impossible_return_on_last_lap(self):
        for name in ['count', 'pace', 'release']:
            with self.subTest(name=name):
                s = execute(name, delay=5, fault='premature')
                self.assertEqual((s.status, s.count, len(s.arrivals)), ('Stopped', 4, 4))
                self.assertFalse(s.moving_at_end)
                self.assertEqual(s.retries, 0)
                self.assertLess(s.max_angle, 4800)

    def test_light_cannot_straddle_the_exit_window(self):
        for name in ['count', 'pace', 'release']:
            for onset in [473, 495, 644, 656, 667, 680, 708]:
                with self.subTest(name=name, onset=onset):
                    s = self.check(name, False, fault='false_laps', onset=onset)
                    self.assertFalse(s.arrivals)
                    self.assertEqual(s.reverse, 0)
                    self.assertLess(s.max_angle, 725)
            self.check(name, fault='flash')

    def test_arrival_between_the_second_and_third_stops(self):
        for name in ['count', 'pace', 'release']:
            for direction in [-1, 1]:
                with self.subTest(name=name, direction=direction):
                    s = execute(name, direction=direction, refresh=.04, hesitate={1:3, 5:3})
                    self.assertEqual((s.status, s.count, len(s.arrivals)), ('Done', 5, 5))
                    self.assertEqual(s.cross, [5] * 5)
                    self.assertFalse(s.moving_at_end)
                    self.assertEqual(s.retries, 0)
                    for arrival, vote in zip(s.arrivals, s.scores):
                        self.assertGreaterEqual(vote - arrival, .1)

    def test_normal_delayed_fifth_return(self):
        for name in ['count', 'pace', 'release']:
            with self.subTest(name=name):
                s = self.check(name, delay=5, direction=-1, lag=.04, dead=6,
                               refresh=.04, rebound=.22, floor=.025, wall=.2,
                               sag=.5, load=.5)
                self.assertEqual(len(s.arrivals), 5)

    def test_no_shaft_credit(self):
        for name in ['count', 'pace', 'release']:
            s = self.check(name, False, fault='disconnected')
            self.assertGreater(s.max_angle, 350)
            self.assertEqual(s.cross, [0] * 5)
            self.check(name, False, fault='off')

    def test_guard(self):
        for fault in ('contrast', 'wrong', 'stop', 'held'):
            self.check('count', False, fault=fault)
        for name in ['count', 'pace', 'release']:
            self.assertEqual(self.check(name, False, goal=20).peak, 0)
        for t in [0, 10]:
            self.assertEqual(self.check('pace', False, target=t).peak, 0)

    def test_rebound_while_parked(self):
        # At this phase the first five samples can all see the same bright half.
        for name in ('count', 'pace', 'release'):
            s = self.check(name, direction=1, start=170, refresh=.04, rebound=.22,
                           lag=.04, dead=6, floor=.025, wall=.2, sag=.5, load=.5)
            for contact, vote in zip(s.arrivals, s.scores):
                self.assertGreaterEqual(vote - contact, .28)

    def test_stable_gate(self):
        for direction in [1, -1]:
            for shift in [.001, .012, .024]:
                self.check('count', refresh=.04, shift=shift, direction=direction, rebound=.22, start=180+10*direction)
        self.check('count', False, fault='glints', sag=4)

    def test_no_reload(self):
        s = self.check('count', False, sag=4)
        self.assertGreater(s.cross[-1], 0)
        self.assertEqual(s.cross[0], 0)

    def test_release(self):
        s = self.check('release', False, fault='missing', lag=.038, dead=5)
        self.assertGreaterEqual(s.reverse, 28)
        self.assertLessEqual(s.reverse, 40)
        self.assertEqual(s.retries, 1)
        self.assertLess(s.now, 60)
        self.assertEqual(s.screen['0,50'][0], 'Backed off')

    def test_reversal_must_move(self):
        self.assertEqual(self.check('release', False, fault='locked').low, 0)
        s = self.check('release', False, fault='missing', jam=200)
        self.assertEqual(s.reverse, 0)
        self.assertEqual(s.retries, 0)
        self.assertEqual(s.screen['0,50'][0], 'Check reverse')

    def test_recover_when_clear(self):
        s = self.check('release', fault='recover')
        self.assertEqual(s.retries, 1)
        self.assertGreater(s.reverse, 28)
        self.assertAlmostEqual(s.measured, 4, delta=.1)

    def test_hold_off_during_relief(self):
        for dt, light in [(.06, 35), (.39, 35), (.76, 70), (.85, 70), (.45, -1)]:
            s = self.check('release', False, fault='missing', block_gate=dt, level=light)
            self.assertEqual(s.retries, 0)
            if dt < .1:
                self.assertEqual(s.reverse, 0)
