"""Offline checks for the remote control program and the launcher of EV3RSTORM."""
from importlib import import_module
from math import dist
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch

from ev3libs import Lesson
from ev3libs.language import from_python

ROOT = Path(__file__).parents[1]
MODEL = ROOT / 'cad/bonus/geometry/models/ev3rstorm'
LESSON = Lesson(from_python((ROOT / 'robots/ev3rstorm/remote.py').read_text(encoding='utf8'), wrapper_module='studio'))


class StormProgramTests(TestCase):
    def run_with(self, drive=0, tool=0, stop=1, seconds=20):
        return LESSON.simulate({'remote4': drive, 'remote_2_4': tool, 'touch1': [[0, 0], [stop, 1]]}, seconds=seconds)

    def test_tracks_follow_channel_1(self):
        self.assertTrue(LESSON.compile().startswith(b'LEGO'))
        for key, left, right, light in ((0, 0, 0, 'off'), (1, 25, 0, 'green'), (2, -25, 0, 'red'), (3, 0, 25, 'green'),
                                        (4, 0, -25, 'red'), (5, 25, 25, 'green'), (6, 25, -25, 'off'),
                                        (7, -25, 25, 'off'), (8, -25, -25, 'red')):
            data = self.run_with(key)
            self.assertTrue(data['complete'])
            speeds = {tuple(e[3]) for e in data['events'] if e[1] == 'move'}
            self.assertEqual(speeds, {(left, right)} if left or right else set())
            self.assertIn(light, [e[2] for e in data['events'] if e[1] == 'led'])
            self.assertEqual(data['led'], 'off')

    def test_one_press_on_channel_2_gives_three_turns(self):
        for key, turns in ((1, -3), (2, 3), (3, -3), (4, 3)):
            data = self.run_with(tool=[[0, 0], [.3, key], [5, 0]], stop=8)
            self.assertEqual(data['angles'], {'A': 360.0 * turns, 'B': 0, 'C': 0, 'D': 0})
        # The tool waits until the robot stands still.
        self.assertEqual(self.run_with(drive=5, tool=[[0, 0], [.3, 1]], stop=2)['angles']['A'], 0)

    def test_the_touch_sensor_ends_the_program(self):
        self.assertFalse(self.run_with(5, stop=50, seconds=3)['complete'])
        self.assertTrue(self.run_with(5, stop=0)['complete'])

    def test_plus_power_drives_toward_the_infrared_sensor(self):
        """A large motor turns its hub about its own -x axis. LDraw's y points down."""
        rows = [line.split() for line in (MODEL / 'model.ldr').read_text(encoding='utf8').splitlines()]
        def placed(part):
            return [[float(v) for v in row[2:14]] for row in rows if row[:1] == ['1'] and row[14] == part]
        (sensor,), motors = placed('95654.dat'), placed('95658.dat')
        self.assertEqual(sorted(motor[0] for motor in motors), [-80, 80])
        looks = -sensor[11]  # The lenses are on the -z side of the part.
        for motor in motors:
            self.assertGreater(motor[3] * looks, 0)


class StormLauncherTests(TestCase):
    def test_each_fork_hangs_on_one_pin(self):
        lines = (MODEL / 'model.ldr').read_text(encoding='utf8').splitlines()
        parts = {int(name.split()[3]): row.split() for name, row in zip(lines, lines[1:]) if name.startswith('0 !BRICKSTUDIO ID')}
        at = {i: [float(v) for v in row[2:5]] for i, row in parts.items()}
        pins = [i for i, row in parts.items() if row[14] in ('2780.dat', '3673.dat')]
        ahead = [float(parts[453][k]) for k in (10, 13)]  # y and z, pointing back along the launcher
        for fork, grey in ((454, 463), (456, 439)):
            y, z = at[fork][1:]
            # The two round holes lie 20 LDU below the cross hole, 10 before and behind it.
            holes = [(y + 20 * abs(ahead[1]) + 10 * k * ahead[0], z + 20 * ahead[0] + 10 * k * ahead[1]) for k in (-1, 1)]
            inside = [[i for i in pins if abs(at[i][0] - at[fork][0]) < 20 and dist(at[i][1:], hole) < .1] for hole in holes]
            self.assertEqual(inside, [[], [grey]])
            self.assertEqual(parts[grey][14], '3673.dat')
        for connector in (468, 471, 481, 482):
            self.assertTrue(any(abs(at[i][0] - at[connector][0]) < 11 and dist(at[i][1:], at[connector][1:]) < .1 for i in pins))

    def test_the_crank_turns_a_full_circle(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest('The sweep requires numpy')
        with patch.object(sys, 'path', [str(MODEL), *sys.path]), patch.dict(sys.modules):
            launcher = import_module('check_launcher')
        angles, shot, clash = launcher.sweep(launcher.Library(ROOT / 'ldraw/used-parts.zip'), 30)
        self.assertEqual(clash, {})
        self.assertLess(max(angles), 42)
        self.assertTrue(0 < len(shot) < len(angles))
