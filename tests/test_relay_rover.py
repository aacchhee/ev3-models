"""Check the actual model lesson after braking at the flag."""
from unittest import TestCase
from ev3libs.testing import simulate
from examples.catalog import DEMOS


class RelayRoverTests(TestCase):
    def test_default_reply(self):
        from examples.__main__ import replay
        self.assertIn(("show", "Pass baton", 0), replay("relay-rover").events)

    def test_range_must_keep_falling(self):
        for echo in ([], [250, 235, 220, 205, 192]):
            readings = echo + [192 if echo else 250] * 32
            events, _, _ = simulate(DEMOS["relay-rover"].lesson(), inputs={
                1: (16, [100, 0]), 3: (29, [45] * 32), 4: (30, readings)})
            self.assertNotIn(("show", "Lift flag", 0), events)
            moves = [e for e in events if e[0] == "sync"]
            self.assertEqual(len(moves), 7 if echo else 4)

    def test_stop_and_reply(self):
        for edge in (5, 21, 22, 44, 68, 69, 83):
            for lift in (0, 44, 45, 60, 75, 76, 2550):
                echoes = [225, 224, 211, 201, 190, 178, 177] + [177 + lift] * 30
                events, _, _ = simulate(DEMOS["relay-rover"].lesson(), inputs={
                    1: (16, [100, 0]), 3: (29, [45] * 5 + [edge]), 4: (30, echoes)})
                asked = 22 <= edge <= 68
                self.assertEqual(("show", "Lift flag", 0) in events, asked)
                self.assertEqual(("show", "Pass baton", 0) in events, asked and 45 <= lift <= 75)
