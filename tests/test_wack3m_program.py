"""Offline checks for the target game of WACK3M."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python

GAME = Path(__file__).parents[1] / 'robots/wack3m/game.py'
LESSON = Lesson(from_python(GAME.read_text(encoding='utf8'), wrapper_module='studio'))
LIFT = {'A': (90, 40), 'B': (25, 20), 'C': (25, 20)}


class TargetGameTests(TestCase):
    def test_waits_for_the_centre_button(self):
        self.assertTrue(LESSON.compile().startswith(b'LEGO'))
        data = LESSON.simulate({'button0': [[0, 0]]}, seconds=3)
        self.assertFalse(data['complete'])
        self.assertFalse(any(e[1] == 'move' for e in data['events']))

    def test_ten_targets_rise_and_drop_again(self):
        data = LESSON.simulate({'button0': [[.4, 2], [.6, 0]]}, seconds=60)
        self.assertTrue(data['complete'])
        self.assertTrue(all(abs(angle) < .01 for angle in data['angles'].values()))
        moves = [(e[2], e[3][0], round(e[3][0] * 10 * e[4])) for e in data['events'] if e[1] == 'move']
        self.assertEqual(len(moves), 20)
        for up, down in zip(moves[::2], moves[1::2]):
            degrees, speed = LIFT[up[0]]
            self.assertEqual(up[1:], (speed, degrees))
            self.assertEqual(down, (up[0], -speed, -degrees))
