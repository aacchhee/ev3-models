"""Exercise the published lesson without an EV3."""
import json
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from models import PROFILES
from tests.test_profiles import snippet

FOLDER = Path(__file__).parents[1] / 'robots/ev3ram-clock-2'
LESSON = Lesson(from_python((FOLDER / 'lesson.py').read_text(encoding='utf8'), wrapper_module='studio'))
MODEL = PROFILES['ev3ram-clock-2']


class ClockTwoTests(TestCase):
    def test_profile(self):
        self.assertEqual(MODEL.roles, {'minutes': 'A', 'hours': 'B', 'switch': '1'})
        self.assertTrue(snippet(MODEL.configure(), ['r.fifty_seconds()']).compile().startswith(b'LEGO'))
        self.assertEqual(MODEL.configure(minutes='C').profile.wiring['C'], 'medium')
        for wrong in ('B', '1', None):
            with self.assertRaises(ValueError):
                MODEL.configure(minutes=wrong)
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
        self.assertEqual(self.motion({}), [('A', 40), ('B', -3), ('A', 40), ('B', -3), ('A', 40), ('B', -2), ('A', 40), ('B', -3), ('A', 40), ('B', -3)])

    def test_deadlines(self):
        data = LESSON.simulate({'button0': [[.4, 2]]}, seconds=60)
        minute = [e[0] for e in data['events'] if e[1:3] == ['move', 'A'] or tuple(e[1:3]) == ('move', 'A')]
        self.assertEqual(len(minute), 5)
        for tick, instant in enumerate(minute, 1):
            self.assertAlmostEqual(instant, .4 + tick * 10, delta=.02)
        self.assertEqual(data['angles']['B'], -14)
