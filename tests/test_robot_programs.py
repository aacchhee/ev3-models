"""Offline checks for the Brick Studio programs of six Home set robots."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python

ROOT = Path(__file__).parents[1]
CENTRE = 2


def lesson(path):
    return Lesson(from_python((ROOT / 'robots' / path).read_text(encoding='utf8'), wrapper_module='studio'))


def moves(data, port):
    return [e[3] for e in data['events'] if e[1] == 'move' and e[2] == port]


def cross(a, b):
    return [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]]


def placed(model, part):
    """Position and axes of a part. LDraw's y points down."""
    text = (ROOT / 'cad' / model / 'model.ldr').read_text(encoding='utf8')
    rows = [line.split() for line in text.splitlines()]
    found = []
    for row in rows:
        if row[:1] == ['1'] and row[14] == part:
            v = [float(n) for n in row[2:14]]
            found.append((v[:3], [v[3::3], v[4::3], v[5::3]]))
    return found


class GripperProgramTests(TestCase):
    program = lesson('gripp3r/remote.py')

    def run_with(self, drive=0, claw=0, touch=0, stop=1, seconds=20):
        return self.program.simulate({'remote4': drive, 'remote_4_4': claw, 'touch1': touch,
                                      'button0': [[0, 0], [stop, CENTRE]]}, seconds=seconds)

    def test_remap_all_motors_without_phantom_wheel_ports(self):
        from itertools import permutations
        text = (ROOT/'robots/gripp3r/remote.py').read_text()
        for left, right, claw in permutations('ABCD', 3):
            code = text.replace('LEFT = "B"', f'LEFT = "{left}"')
            code = code.replace('RIGHT = "C"', f'RIGHT = "{right}"')
            code = code.replace('CLAW = "A"', f'CLAW = "{claw}"')
            code = code.replace('TOUCH = 1', 'TOUCH = 3').replace('EYES = 4', 'EYES = 2')
            p = Lesson(from_python(code, wrapper_module='studio'))
            _, ports = p.robot().compile_with_ports()
            found = dict.fromkeys('ABCD1234', 126)
            found.update({left: 7, right: 7, claw: 8, '3': 16, '2': 33})
            self.assertIsNone(ports.mismatch(found))
            for device in (left, right, claw, '3', '2'):
                self.assertIsNotNone(ports.mismatch({**found, device: 126}))

    def test_no_motion_with_a_shared_socket(self):
        text = (ROOT/'robots/gripp3r/remote.py').read_text()
        for src, dst in [('CLAW = "A"', 'CLAW = "B"'), ('CLAW = "A"', 'CLAW = "C"'),
                         ('TOUCH = 1', 'TOUCH = 4')]:
            program = Lesson(from_python(text.replace(src, dst), wrapper_module='studio'))
            self.assertTrue(program.compile().startswith(b'LEGO'))
            data = program.simulate({'remote4': [[0, 0], [.1, 5]], 'touch1': [[0, 0], [.5, 1]]}, seconds=2)
            self.assertFalse(moves(data, 'BC') or moves(data, 'A'))
            self.assertTrue(data['complete'])

    def test_tracks_follow_channel_1(self):
        self.assertTrue(self.program.compile().startswith(b'LEGO'))
        for key, left, right in ((0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 6, 6),
                                 (6, 0, 0), (7, 0, 0), (8, -6, -6)):
            data = self.run_with([[0, 0], [.15, key]])
            self.assertTrue(data['complete'])
            speeds = {tuple(speed) for speed in moves(data, 'BC')}
            self.assertEqual(speeds, {(left, right)} if left or right else set())
            self.assertEqual((data['angles']['A'], data['led']), (0, 'off'))

    def test_empty_calibration_and_loaded_stroke_share_the_bound(self):
        text = (ROOT/'robots/gripp3r/remote.py').read_text()
        for stroke in (29, 30, 40, 54, 68, 69):
            source = text.replace('CLOSE = 40', 'CLOSE = '+str(stroke))
            program = Lesson(from_python(source, wrapper_module='studio'))
            program.compile()
            for signal in ('touch1', 'remote_4_4'):
                for release in (False, True):
                    events = {signal: [[0, 0], [.2, 1], [1.2, 0]]}
                    if release:
                        events.setdefault('remote_4_4', [[0, 0]]).append([1.5, 2])
                    events['button0'] = [[0, 0], [3, CENTRE]]
                    data = program.simulate(events, seconds=4)
                    allowed = 30 <= stroke <= 68
                    self.assertEqual(data['angles']['A'], (-4 if release else stroke) if allowed else 0)
                    self.assertEqual(len(moves(data, 'A')), (1+release) if allowed else 0)

    def test_two_thumbs_start_and_stop_both_tracks_together(self):
        for first in (1, 3):
            for gap in (.02, .2, .5):
                keys = [[0, 0], [.15, first], [.15+gap, 5], [1, first], [1.6, 0]]
                data = self.run_with(keys, stop=2)
                self.assertEqual(moves(data, 'BC'), [[6, 6]])
                self.assertEqual(data['angles']['B'], data['angles']['C'])
                self.assertAlmostEqual(data['angles']['C'], 60*(.85-gap), delta=2)

    def test_one_stroke_then_open_with_held_keys(self):
        close = self.run_with(claw=[[0, 0], [.2, 1]], stop=6)
        self.assertEqual(close['angles']['A'], 40)
        self.assertEqual(len(moves(close, 'A')), 1)
        empty = self.run_with(drive=[[0, 0], [2, 5]], claw=[[0, 0], [.2, 1], [1, 0]], stop=5)
        self.assertFalse(moves(empty, 'BC'))
        again = self.run_with(claw=[[0, 0], [.2, 1], [1, 0], [2, 2]], stop=5)
        self.assertEqual(again['angles']['A'], -4)
        self.assertEqual(len(moves(again, 'A')), 2)

    def test_contact_disarms_tracks_until_release(self):
        for press in ([[0, 0], [.5, 1]], [[0, 0], [.5, 1], [1.5, 0], [1.7, 1]]):
            held = self.run_with([[0, 0], [.15, 5]], touch=press, stop=4)
            self.assertEqual(held['angles']['A'], 40)
            self.assertEqual(len(moves(held, 'A')), 1)
            self.assertLess(held['angles']['B'], 24)
            self.assertEqual(held['angles']['B'], held['angles']['C'])

    def test_no_return_to_approach_after_signal_loss(self):
        for gap in (.02, .2, 1):
            for key in (1, 3, 5, 6, 7):
                data = self.run_with([[0, 0], [.1, 5], [1, 0], [1+gap, key]],
                                     touch=[[0, 0], [.5, 1]], stop=4)
                self.assertEqual(data['angles']['A'], 40)
                self.assertEqual(moves(data, 'BC'), [[6, 6]])

    def test_inhibit_stuck_bouncing_and_conflicting_inputs(self):
        for drive, claw, switch in ((5, 0, 0), (0, 0, 1), (0, 1, 0),
                                    (0, 0, [[0, 0], [.5, 1], [.52, 0]]),
                                    ([[0, 0], [.5, 5]], [[0, 0], [.5, 1]], 0)):
            data = self.run_with(drive, claw, switch, stop=3)
            self.assertFalse(moves(data, 'BC'))
            self.assertFalse(moves(data, 'A'))

    def test_back_away_carry_through_bend_and_set_down(self):
        # With 16 mm effective radius, two 17 s legs at 150 deg/s and
        # 20% slip give 1.14 m even before counting the turn.
        drive = [[0, 0], [.1, 5], [2, 0], [3, 8], [20, 2], [25, 8], [42, 0], [45, 5], [46, 8]]
        release = [[0, 0], [43, 2], [44, 0]]
        press = [[0, 0], [1, 1], [4, 0]]
        data = self.run_with(drive, release, press, stop=49, seconds=55)
        self.assertTrue(data['complete'])
        self.assertEqual(data['angles']['A'], -4)
        self.assertEqual(len(moves(data, 'A')), 2)
        self.assertIn([-15, 0], moves(data, 'BC'))
        self.assertLess(data['angles']['C'], -5000)
        self.assertLess(data['angles']['B'], data['angles']['C'] - 700)
        for t, kind, port, *args in data['events']:
            if t >= 43 and port == 'BC' and kind == 'move':
                self.assertEqual(args[0], [-6, -6])
                self.assertGreaterEqual(t, 46)


class SnakeProgramTests(TestCase):
    program = lesson('r3ptar/remote.py')

    def run_with(self, keys, stop=1, seconds=20):
        return self.program.simulate({'remote4': keys, 'button0': [[0, 0], [stop, CENTRE]]}, seconds=seconds)

    def test_red_buttons_drive(self):
        self.assertTrue(self.program.compile().startswith(b'LEGO'))
        for key, speed in ((1, 20), (2, -20), (3, 0), (4, 0), (5, 20), (6, 20), (7, -20), (8, -20)):
            data = self.run_with(key)
            self.assertTrue(data['complete'])
            self.assertEqual({v for v, in moves(data, 'B')}, {speed} if speed else set())
            self.assertEqual((data['angles']['A'], data['angles']['D'], data['led']), (0, 0, 'off'))

    def test_steering_takes_two_steps_to_each_side_and_returns(self):
        for key, sign in ((3, 1), (4, -1)):
            presses = [[0, 0]] + [[.3 + .3*n, key if n % 2 == 0 else 0] for n in range(8)]
            for stop, end in ((50, sign*30), (4, 0)):
                data = self.run_with(presses, stop=stop, seconds=5)
                self.assertAlmostEqual(data['angles']['A'], end, delta=.01)
            held = self.run_with([[0, 0], [.3, key]], stop=50, seconds=3)
            self.assertAlmostEqual(held['angles']['A'], sign*15, delta=.01)

    def test_the_beacon_button_strikes_once(self):
        data = self.run_with([[0, 0], [.3, 9]], stop=3)
        self.assertEqual(moves(data, 'D'), [[15], [-15]])
        self.assertAlmostEqual(data['angles']['D'], 0, delta=.01)


class RoosterProgramTests(TestCase):
    program = lesson('roost3r/walk.py')
    press = [[0, 0], [.2, CENTRE], [.4, 0]]

    def test_waits_for_the_centre_button(self):
        self.assertTrue(self.program.compile().startswith(b'LEGO'))
        data = self.program.simulate({'proximity4': 80}, seconds=3)
        self.assertFalse(data['complete'])
        self.assertEqual(moves(data, 'B'), [])

    def test_walks_until_something_is_near(self):
        free = self.program.simulate({'proximity4': 80, 'button0': self.press + [[3, CENTRE]]}, seconds=10)
        self.assertTrue(free['complete'])
        self.assertEqual({v for v, in moves(free, 'B')}, {30})
        self.assertGreater(free['angles']['B'], 600)
        near = self.program.simulate({'proximity4': 20, 'button0': self.press + [[3, CENTRE]]}, seconds=10)
        self.assertTrue(near['complete'])
        self.assertEqual((moves(near, 'B'), near['led']), ([], 'off'))


class ForkProgramTests(TestCase):
    def test_drives_lifts_returns_and_lowers(self):
        program = lesson('driving-bas3/fork.py')
        self.assertTrue(program.compile().startswith(b'LEGO'))
        self.assertFalse(program.simulate({'button0': 0}, seconds=3)['complete'])
        data = program.simulate({'button0': [[0, 0], [.2, CENTRE], [.4, 0]]}, seconds=30)
        self.assertTrue(data['complete'])
        self.assertEqual([(e[2], e[3]) for e in data['events'] if e[1] == 'move'],
                         [('BC', [20, 20]), ('A', [10]), ('BC', [-20, -20]), ('A', [-10])])
        for angle in data['angles'].values():
            self.assertAlmostEqual(angle, 0, delta=.01)


class ScorpionProgramTests(TestCase):
    program = lesson('spik3r/remote.py')
    armed = [[0, 0], [.1, 3], [.2, 0]]  # simulator button 3 = Right

    def run_with(self, keys, stop=5, seconds=10):
        return self.program.simulate({'remote4': keys,
                                      'button0': self.armed + [[stop, CENTRE], [stop+.2, 0]]}, seconds=seconds)

    def test_duplicate_outputs_in_studio_cannot_arm(self):
        source = (ROOT / 'robots/spik3r/remote.py').read_text('utf8')
        for before, after in [('LEGS = "B"', 'LEGS = "A"'), ('LEGS = "B"', 'LEGS = "D"'),
                              ('TAIL = "D"', 'TAIL = "A"')]:
            with self.subTest(after=after):
                program = Lesson(from_python(source.replace(before, after), wrapper_module='studio'))
                program.compile()
                data = program.simulate({'remote4': [[0, 0], [.5, 1]], 'button0': self.armed}, seconds=2)
                self.assertTrue(data['complete'])
                self.assertFalse(any(e[1] in ('move', 'power') for e in data['events']))

    def test_requires_confirmation_then_a_fresh_request(self):
        self.assertTrue(self.program.compile().startswith(b'LEGO'))
        for keys, buttons in ((1, self.armed), ([[0, 0], [.5, 3]], [[0, 0]]),
                              ([[0, 0], [.5, 9]], [[0, 3], [.2, 0]])):
            data = self.program.simulate({'remote4': keys, 'button0': buttons}, seconds=3)
            self.assertFalse(any(e[1] in ('move', 'power') for e in data['events']))

    def test_red_buttons_drive_a_full_cycle_and_release(self):
        for key, speed in ((1, 30), (2, -30)):
            data = self.run_with([[0, 0], [.5, key], [2.2, 0]])
            self.assertTrue(data['complete'])
            self.assertEqual({v for v, in moves(data, 'B')}, {speed})
            self.assertGreater(data['angles']['B'] * speed / 30, 360)
            self.assertTrue(all(t < 2.2 and duration <= .06
                                for t, op, _, _, duration in (e for e in data['events'] if e[1] == 'move')))
            self.assertEqual((data['angles']['A'], data['angles']['D'], data['led']), (0, 0, 'off'))
        self.assertFalse(moves(self.run_with([[0, 0], [.5, 5]]), 'B'))

    def test_full_strokes_once_per_press_return_to_the_original_mark(self):
        for key, port, speed, goal in ((3, 'A', 15, 102), (9, 'D', 10, 80)):
            keys = [[0, 0], [.5, key], [4, 4], [4.2, 0], [4.4, key], [8, 4], [8.2, 0], [8.4, key]]
            data = self.run_with(keys, stop=12, seconds=14)
            self.assertTrue(data['complete'])
            commands = [e for e in data['events'] if e[1] in ('power', 'move')]
            self.assertEqual([(e[2], e[3][0]) for e in commands], [(port, speed), (port, -speed)] * 3)
            angle = 0
            for start, _, _, (v,), _ in commands:
                end = next(t for t, op, motor, *_ in data['events'] if t > start and op == 'stop' and motor == port)
                angle += (end - start) * v * 10
                self.assertAlmostEqual(angle, goal if v > 0 else 0, delta=5)
            self.assertAlmostEqual(data['angles'][port], 0, delta=5)
            self.assertEqual(data['angles']['B'], 0)

    def test_reappearing_signal_cannot_start_a_second_move(self):
        for key in (1, 2, 3, 9):
            run = self.run_with([[0, 0], [.5, key], [1, 0], [3.2, key]])
            events = [e for e in run['events'] if e[1] in ('move', 'power')]
            self.assertTrue(events)
            self.assertFalse(any(e[0] >= 3.2 for e in events))
            self.assertEqual(run['led'], 'off')

    def test_mixed_cycle_under_asymmetric_shaft_speeds(self):
        from ev3libs.machine import Machine, Simulator

        class Uneven(Simulator):
            def motor(self, ports, speeds, duration, power=False):
                # Different travel rates in each direction, not a timed reversal.
                rate = {"A": (.6, 1.5), "D": (1.15, .7), "B": (.8, .8)}
                actual = [v * rate[p][v < 0] for p, v in zip(ports, speeds)]
                super().motor(ports, actual, duration, power)

        keys = [[0, 0], [.5, 1], [3, 0], [3.1, 4], [3.3, 0], [3.5, 2], [5, 0],
                [5.1, 4], [5.3, 0], [5.5, 3], [6, 0], [8.6, 4], [8.8, 0],
                [9, 9], [9.1, 0], [12.1, 4], [12.3, 0], [12.5, 3], [12.6, 0]]
        rig = Uneven({'remote4': keys, 'button0': self.armed + [[16, CENTRE]]})
        data = Machine(self.program.program, rig).run(18)
        self.assertTrue(data['complete'])
        self.assertGreaterEqual(data['seconds'], 16)
        self.assertFalse(rig.running)
        commands = [(e[2], e[3][0] > 0) for e in data['events'] if e[1] in ('move', 'power')]
        self.assertIn(('B', True), commands)
        self.assertIn(('B', False), commands)
        self.assertEqual([c for c in commands if c[0] != 'B'],
                         [(p, forward) for p in 'ADA' for forward in (True, False)])
        for p in 'AD':
            self.assertLessEqual(abs(rig.position[p]), 5)

    def test_continuous_walk_times_out_and_needs_release(self):
        data = self.run_with([[0, 0], [.5, 1], [6.5, 2], [7, 4], [7.2, 0], [7.5, 2]], stop=8)
        starts = [(e[0], e[3][0]) for e in data['events'] if e[1] == 'move' and e[2] == 'B']
        self.assertLess(max(t for t, v in starts if v > 0), 5.6)
        self.assertGreaterEqual(min(t for t, v in starts if v < 0), 7.5)
        self.assertTrue(data['complete'])

    def test_short_centre_press_stops_during_motion_or_pause_without_returning(self):
        for key in (1, 2, 3, 9):
            for stop in (.65, 1.35, 1.85):
                data = self.run_with([[0, 0], [.5, key]], stop=stop)
                self.assertTrue(data['complete'])
                self.assertLessEqual(data['seconds'], stop+.1)
                self.assertEqual(data['led'], 'off')
                self.assertEqual([e[2] for e in data['events'][-5:-2]], ['B', 'A', 'D'])
                self.assertTrue(any(e[1] in ('move', 'power') for e in data['events']))

    def test_missed_return_stall_and_drift_disarm_all_motors(self):
        from ev3libs.machine import Machine, Simulator

        for key, axis in ((3, 'A'), (9, 'D')):
            for fault in ('freeze', 'drift', 'reverse', 'stuck'):
                class Fault(Simulator):
                    def read(self, kind, port=0):
                        value = super().read(kind, port)
                        if kind == 'degrees' and port == axis:
                            if fault == 'freeze':
                                return 0
                            if fault == 'drift' and self.now >= 3:
                                return value + 9
                            if fault == 'reverse':
                                return -value
                            if fault == 'stuck' and self.now >= 1.6:
                                return max(value, 10)
                        return value

                rig = Fault({'remote4': [[0, 0], [.5, key], [3, 0], [3.5, 1]], 'button0': self.armed})
                data = Machine(self.program.program, rig).run(5)
                self.assertTrue(data['complete'])
                self.assertEqual(data['variables']['safe'], 0)
                self.assertFalse(rig.running)
                self.assertFalse(moves(data, 'B'))
                self.assertLess(data['seconds'], 3.5)


class BunnyProgramTests(TestCase):
    def test_nods_and_pushes_four_times(self):
        program = lesson('east3r-bunny/dance.py')
        self.assertTrue(program.compile().startswith(b'LEGO'))
        self.assertFalse(program.simulate({'button0': 0}, seconds=3)['complete'])
        data = program.simulate({'button0': [[0, 0], [.2, CENTRE], [.4, 0]]}, seconds=40)
        self.assertTrue(data['complete'])
        self.assertEqual(moves(data, 'A'), [[15], [-15], [15]]*4)
        self.assertEqual(moves(data, 'BC'), [[15, 15], [-15, -15]]*4)
        for angle in data['angles'].values():
            self.assertAlmostEqual(angle, 0, delta=.01)


class DirectionTests(TestCase):
    """Work out from the models which way the motors turn at a plus speed.

    A large motor turns its hub about its own -x axis. A medium motor turns its hub
    clockwise as seen from the hub, which sits at the part's -z end. In LDraw's axes
    that is a turn about the part's +z axis.
    """
    tracks = 'bonus/geometry/models/gripp3r'
    snake = 'bonus/geometry/models/r3ptar'
    rooster = 'classroom/geometry/models/roost3r'
    fork = 'classroom/geometry/models/driving-bas3'
    scorpion = 'bonus/geometry/models/spik3r'
    bunny = 'classroom/geometry/models/east3r-bunny'

    def test_plus_goes_toward_the_infrared_sensor(self):
        for model, count in ((self.tracks, 2), (self.snake, 1), (self.rooster, 1), (self.scorpion, 1)):
            (sensor,) = placed(model, '95654.dat')
            looks = [-n for n in sensor[1][2]]
            motors = placed(model, '95658.dat')
            self.assertEqual(len(motors), count)
            for _, axes in motors:
                # The top of a wheel or crank moves the way the robot goes.
                top = cross([-n for n in axes[0]], [0, -1, 0])
                self.assertGreater(sum(a*b for a, b in zip(top, looks)), .9, model)

    def test_the_claw_closes_at_a_plus_speed(self):
        (motor,) = placed(self.tracks, '99455.dat')
        self.assertEqual(motor[0], [0, 0, 0])
        turn = motor[1][2]
        self.assertEqual(turn, [0, 0, -1])
        # The first 20-tooth gear stands on the robot's left side of the motor's gear, as on LEGO page 8.
        gears = {p[0][2]: p[0][0] for p in placed(self.tracks, '32269.dat')}
        self.assertEqual(gears, {90: 20, 50: -20, 130: 0})
        rim = cross(turn, [gears[50], 0, 0])       # movement of the teeth that meet
        axle = 1 if cross([1, 0, 0], [0, 0, -1])[1] * rim[1] > 0 else -1
        # Two more pairs of gears turn the last axle the same way as the first.
        for x in (100, -100):
            top = cross([axle, 0, 0], [0, -1, 0])  # top of the knob wheel on the axle
            jaw = 1 if cross([0, 1, 0], [-x, 0, 0])[2] * top[2] > 0 else -1
            tip = cross([0, jaw, 0], [0, 0, 1])    # the jaws reach forward
            self.assertLess(tip[0] * x, 0)         # toward the middle at a plus speed

    def test_plus_lifts_the_fork(self):
        (motor,) = placed(self.fork, '99455.dat')
        gears = placed(self.fork, '32270.dat')
        (drive,) = [g for g in gears if g[0][0] == 0]
        (driven,) = [g for g in gears if g[0][0] != 0]
        rim = cross(motor[1][2], [driven[0][0] - drive[0][0], 0, 0])
        axle = 1 if cross([1, 0, 0], [0, 0, -1])[1] * rim[1] > 0 else -1
        self.assertLess(cross([axle, 0, 0], [0, 0, 1])[1], 0)

    def test_the_bunny_pushes_toward_its_head_and_plus_lifts_the_nose(self):
        (head,) = placed(self.bunny, '99455.dat')
        hubs = placed(self.bunny, '99550c01.dat')
        self.assertEqual(sorted(hub[0][2] for hub in hubs), [-80, 80])
        for place, axes in hubs:
            foot = cross([-n for n in axes[0]], [0, 1, 0])  # a foot below the hub
            self.assertLess(foot[0] * (head[0][0] - place[0]), -300)
        (pinion,), (gear,) = placed(self.bunny, '6589.dat'), placed(self.bunny, '32198a.dat')
        teeth = cross(head[1][2], [0, 0, gear[0][2] - pinion[0][2]])
        back = [pinion[0][n] - gear[0][n] for n in range(2)] + [0]
        lever = cross([0, 0, 1], back)
        turn = 1 if sum(a*b for a, b in zip(teeth, lever)) > 0 else -1
        self.assertLess(cross([0, 0, turn], [1, 0, 0])[1], 0)
