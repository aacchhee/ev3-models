"""Exercise the published lesson without an EV3."""
import json
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from models import PROFILES
from tests.test_profiles import snippet

FOLDER = Path(__file__).parents[1] / 'robots/ev3ram-rudolph'
LESSON = Lesson(from_python((FOLDER / 'lesson.py').read_text(encoding='utf8'), wrapper_module='studio'))
MODEL = PROFILES['ev3ram-rudolph']


class RudolphTests(TestCase):
    def test_profile(self):
        self.assertEqual(MODEL.roles, {'right_front': 'A', 'head': 'B', 'left_front': 'D', 'nose': '1', 'beacon': '4'})
        self.assertTrue(snippet(MODEL.configure(), ['r.tilt(6)']).compile().startswith(b'LEGO'))
        self.assertEqual(MODEL.configure(right_front='C').profile.wiring['C'], 'large')
        for wrong in ('B', '1', None):
            with self.assertRaises(ValueError):
                MODEL.configure(right_front=wrong)
        self.assertTrue(MODEL.mismatches({'A': 16}))

    def test_wait(self):
        data = LESSON.simulate({'button0': [[.3, 1], [.5, 0]]}, seconds=3)
        self.assertFalse(data['complete'])
        self.assertFalse(any(e[1] == 'move' for e in data['events']))

    def motion(self, sensors):
        inputs = {'button0': [[.4, 2], [.6, 0]], **sensors}
        data = LESSON.simulate(inputs, seconds=60)
        self.assertTrue(data['complete'])
        blocks = Lesson(json.loads((FOLDER / 'blocks.json').read_text()))
        self.assertEqual(blocks.simulate(inputs, seconds=60), data)
        self.assertEqual(blocks.compile(), LESSON.compile())
        moves = []
        for e in data['events']:
            if e[1] == 'move':
                self.assertGreaterEqual(e[0], .4)
                self.assertLessEqual(abs(e[3][0]), 15)
                moves.append((e[2], round(e[3][0] * 10 * e[4])))
        return moves

    def test_sequence(self):
        self.assertEqual(self.motion({}), [('B', 6), ('B', -12), ('B', 6)])

    def test_touch_and_limit(self):
        self.assertFalse(self.motion({'touch1': 1}))
        for too_far in (-13, 0, 13):
            with self.assertRaises(ValueError):
                snippet(MODEL.configure(), [f'r.tilt({too_far})']).compile()
