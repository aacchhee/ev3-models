"""Offline checks for the remote control program of EV3RSTORM."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python

ROOT = Path(__file__).parents[1]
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
        rows = [line.split() for line in (ROOT / 'cad/bonus/geometry/models/ev3rstorm/model.ldr').read_text(encoding='utf8').splitlines()]
        def placed(part):
            return [[float(v) for v in row[2:14]] for row in rows if row[:1] == ['1'] and row[14] == part]
        (sensor,), motors = placed('95654.dat'), placed('95658.dat')
        self.assertEqual(sorted(motor[0] for motor in motors), [-80, 80])
        looks = -sensor[11]  # The lenses are on the -z side of the part.
        for motor in motors:
            self.assertGreater(motor[3] * looks, 0)
