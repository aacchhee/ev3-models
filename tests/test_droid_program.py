"""Offline checks for the remote control program of EV3D4."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python

ROOT = Path(__file__).parents[1]
LESSON = Lesson(from_python((ROOT / 'robots/ev3d4/remote.py').read_text(encoding='utf8'), wrapper_module='studio'))


class DroidProgramTests(TestCase):
    def run_with(self, key=0, stop=1, seconds=20):
        return LESSON.simulate({'remote4': key, 'touch1': [[0, 0], [stop, 1]]}, seconds=seconds)

    def test_wheels_follow_channel_1(self):
        self.assertTrue(LESSON.compile().startswith(b'LEGO'))
        for key, left, right, light in ((0, 0, 0, 'off'), (1, -25, 0, 'green'), (2, 25, 0, 'red'), (3, 0, -25, 'green'),
                                        (4, 0, 25, 'red'), (5, -25, -25, 'green'), (6, -25, 25, 'off'),
                                        (7, 25, -25, 'off'), (8, 25, 25, 'red'), (9, 0, 0, 'orange')):
            data = self.run_with(key)
            self.assertTrue(data['complete'])
            speeds = {tuple(e[3]) for e in data['events'] if e[1] == 'move'}
            self.assertEqual(speeds, {(left, right)} if left or right else set())
            self.assertIn(light, [e[2] for e in data['events'] if e[1] == 'led'])
            self.assertEqual(data['led'], 'off')
            self.assertEqual(data['angles']['A'], 0)

    def test_the_touch_sensor_ends_the_program(self):
        self.assertFalse(self.run_with(5, stop=50, seconds=3)['complete'])
        self.assertTrue(self.run_with(5, stop=0)['complete'])

    def test_minus_power_drives_toward_the_display(self):
        """A large motor turns its hub about its own -x axis. LDraw's y points down."""
        rows = [line.split() for line in (ROOT / 'cad/bonus/geometry/models/ev3d4/model.ldr').read_text(encoding='utf8').splitlines()]
        def placed(part):
            return [[float(v) for v in row[2:14]] for row in rows if row[:1] == ['1'] and row[14] == part]
        (brick,), motors = placed('95646.dat'), placed('95658.dat')
        self.assertEqual(sorted(motor[0] for motor in motors), [-140, 140])
        looks = -brick[10]  # The display is on the -y side of the part.
        for motor in motors:
            self.assertLess(motor[3] * looks, 0)
