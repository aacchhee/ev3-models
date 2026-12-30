"""Offline checks for the remote control program of DINOR3X."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python

LESSON = Lesson(from_python((Path(__file__).parents[1] / 'robots/dinor3x/remote.py').read_text(encoding='utf8'),
                            wrapper_module='studio'))


class DinoProgramTests(TestCase):
    def run_with(self, drive=0, stop=1, seconds=20, start=0):
        return LESSON.simulate({'remote4': drive, 'button0': [[0, start], [.1, 0], [stop, 2]]}, seconds=seconds)

    def test_legs_follow_channel_1(self):
        """Minus walks toward the head. The red buttons belong to the left legs on B."""
        self.assertTrue(LESSON.compile().startswith(b'LEGO'))
        for key, left, right in ((0, 0, 0), (1, -20, 0), (2, 20, 0), (3, 0, -20), (4, 0, 20), (5, -20, -20),
                                 (6, -20, 20), (7, 20, -20), (8, 20, 20)):
            data = self.run_with(key)
            self.assertTrue(data['complete'])
            speeds = {(e[2], tuple(e[3])) for e in data['events'] if e[1] == 'move'}
            self.assertEqual(speeds, {('BC', (left, right))} if left or right else set())
            self.assertEqual((data['angles']['A'], data['led']), (0, 'off'))

    def test_the_beacon_holds_the_jaw_open(self):
        opened = self.run_with([[0, 0], [.3, 9]], stop=30, seconds=3)
        self.assertEqual(opened['angles'], {'A': -45, 'B': 0, 'C': 0, 'D': 0})
        self.assertEqual([e[3] for e in opened['events'] if e[1] == 'move'], [[-15]])
        released = self.run_with([[0, 0], [.3, 9], [2, 0]], stop=4)
        self.assertEqual([e[3] for e in released['events'] if e[1] == 'move'], [[-15], [15]])
        self.assertEqual(released['angles']['A'], 0)

    def test_the_centre_button_ends_the_program_with_the_jaw_closed(self):
        data = self.run_with([[0, 0], [.3, 9]], stop=2)
        self.assertTrue(data['complete'])
        self.assertEqual((data['angles']['A'], data['led']), (0, 'off'))
        self.assertFalse(self.run_with(5, stop=50, seconds=3)['complete'])
        # The press that starts the program does not end it.
        self.assertGreater(sum(e[1] == 'move' for e in self.run_with(5, start=2)['events']), 5)
