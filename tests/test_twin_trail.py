"""Regress the brakes and steering signs on the one-set roller skis."""
import unittest

from examples.__main__ import replay
from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts
from classroom_vehicles.twin_trail import samples
from ev3libs.testing import simulate


class TwinTrailTest(unittest.TestCase):
    def test_bends_keep_drive_and_brakes(self):
        run = replay("twin-trail")
        self.assertNotIn(b"Samples.bin", DEMOS["twin-trail"].lesson().compile())
        moves = [e for e in run.events if e[0] == "time"]
        self.assertEqual(moves[-1][2:4], (2, -16))
        self.assertGreaterEqual(sum(e[5] == 460 for e in moves), 10)
        for j, move in enumerate(moves):
            self.assertEqual(move[7], 1)
            if move[2] == 1:
                self.assertEqual(moves[j-1][2:6], (2, 16, 0, 140))
                self.assertEqual(abs(move[3]), 3)

    def test_swap_and_reversed_b_stop_before_steering(self):
        lesson = DEMOS["twin-trail"].lesson()
        for mapping in ({0: 7, 1: 8}, {0: 7, 1: 7}, {0: 8, 1: 8}):
            events = simulate(lesson, motor_types=mapping)[0]
            self.assertFalse(any(e[0] == "time" for e in events))
        rows = [(t, p, -v if p == "B" else v) for t, p, v in samples()]
        events = simulate(lesson, counts=encoder_counts(rows), motor_types={0: 8, 1: 7})[0]
        self.assertEqual([e[2] for e in events if e[0] == "time"], [2])
        self.assertIn(("show", "Check axles", 0), events)
