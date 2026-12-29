"""Offline checks for the two-player deal."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from models import PROFILES
from tests.test_profiles import snippet

SOURCE = Path(__file__).parents[1] / 'robots/ev3ram-card-dispenser/deal.py'
LESSON = Lesson(from_python(SOURCE.read_text(encoding='utf8'), wrapper_module='studio'))
MODEL = PROFILES['ev3ram-card-dispenser']


class CardDispenserTests(TestCase):
    def test_same_ports(self):
        self.assertEqual(MODEL.roles, {'base': 'C', 'rollers': 'D', 'card': '1', 'skip': '2'})
        self.assertEqual(MODEL.configure(base='D', rollers='C', card='4', skip='3').profile.wiring,
                         {'C': 'large', 'D': 'large', '4': 'color', '3': 'touch'})
        for bad in ({'base': 'D'}, {'base': '1'}, {'card': 'B'}, {'skip': '1'}, {'rollers': None}):
            with self.assertRaises(ValueError):
                MODEL.configure(**bad)
        self.assertEqual(len(MODEL.mismatches({'C': 8, 'D': 8, '1': 16, '2': 29})), 4)

    def test_limits(self):
        cls = MODEL.configure()
        self.assertTrue(snippet(cls, ['r.deal_pair(8)']).compile().startswith(b'LEGO'))
        for n in (-9, 9, 0):
            with self.assertRaises(ValueError):
                snippet(cls, [f'r.deal_pair({n})']).compile()

    def test_wait(self):
        data = LESSON.simulate({'button0': [[.2, 1], [.6, 0]], 'touch2': 1}, seconds=3)
        self.assertFalse(data['complete'])
        self.assertFalse(any(e[1] == 'move' for e in data['events']))

    def test_angles_and_interlock(self):
        self.assertTrue(LESSON.compile().startswith(b'LEGO'))
        for touch, angle in ((1, 0), (0, -490), ([[0, 1], [.70, 0]], -490),
                             ([[0, 1], [1.45, 0]], -245)):
            data = LESSON.simulate({'button0': [[.5, 2], [.8, 0]], 'touch2': touch,
                                    'reflection1': 73}, seconds=15)
            self.assertTrue(data['complete'])
            self.assertEqual(data['angles'], {'A': 0, 'B': 0, 'C': 0, 'D': angle})
            self.assertEqual([e[2] for e in data['events'] if e[1] == 'write'][-2:], [73, 73])
            base = []
            for event in data['events']:
                if event[1] == 'move':
                    self.assertGreaterEqual(event[0], .5)
                    if event[2] == 'C':
                        self.assertEqual(abs(event[3][0]), 5)
                        base.append((base[-1] if base else 0) + event[3][0] * event[4] * 10)
            self.assertEqual(base, [-8, 8, 0])
