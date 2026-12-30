"""Exercise the named build as well as the source-number lessons."""
import unittest

from ev3libs.testing import simulate
from examples.catalog import DEMOS


class PaddleSkiffTest(unittest.TestCase):
    def test_return_and_drift(self):
        lesson = DEMOS["paddle-skiff"].lesson()
        for direction in (-1, 1):
            trace = (7, 7, 7 + 5 * direction, 7, 7, 7, 7, 13, 19, 19, 19, 19, 13, 7, 7, 7)
            events = simulate(lesson, inputs={2: (32, trace)})[0]
            moves = [e for e in events if e[0] == "sync"]
            self.assertEqual(moves[0][3:5], (-7, -200 * direction))
            self.assertIn(("show", "Back at zero", 0), events)
        events = simulate(lesson, inputs={2: (32, (7, 10))})[0]
        self.assertFalse(any(e[0] == "sync" for e in events))
        self.assertIn(("show", "Keep still", 0), events)
