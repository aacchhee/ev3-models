"""Exercise the published lesson without an EV3."""
import json
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from models import PROFILES
from tests.test_profiles import snippet

FOLDER = Path(__file__).parents[1] / 'robots/ev3ram-card-shuffler'
LESSON = Lesson(from_python((FOLDER / 'lesson.py').read_text(encoding='utf8'), wrapper_module='studio'))
MODEL = PROFILES['ev3ram-card-shuffler']


class CardShufflerTests(TestCase):
    def test_profile(self):
        self.assertEqual(MODEL.roles, {'left_feed': 'A', 'right_feed': 'D', 'pause': '4'})
        self.assertTrue(snippet(MODEL.configure(), ['r.alternate()']).compile().startswith(b'LEGO'))
        self.assertEqual(MODEL.configure(left_feed='C').profile.wiring['C'], 'large')
        for wrong in ('D', '1', None):
            with self.assertRaises(ValueError):
                MODEL.configure(left_feed=wrong)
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
        self.assertEqual(self.motion({}), [('A', -245), ('D', -245), ('A', -245), ('D', -245)])

    def test_skip_feeder(self):
        self.assertEqual(self.motion({'touch4': 1}), [('D', -245), ('A', -245), ('D', -245)])
        for signal in ([[0, 0], [1, 1]], [[0, 0], [1, 1], [2.55, 0]]):
            self.assertEqual(self.motion({'touch4': signal}), [('A', -245), ('A', -245), ('D', -245)])
        # Release for a complete turn boundary before requesting another skip.
        signal = [[0, 1], [1, 0], [2.8, 1]]
        self.assertEqual(self.motion({'touch4': signal}), [('D', -245), ('A', -245)])
