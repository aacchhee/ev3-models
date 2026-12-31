"""Regress the brakes and steering signs on the free steering rollers."""
import unittest

from examples.__main__ import replay


class ThroughShaftTest(unittest.TestCase):
    def test_bends_keep_drive_and_brakes(self):
        run = replay("through-shaft")
        angles = [r[2] for r in run.data.rows]
        self.assertEqual((len(angles), min(angles), max(angles), angles[-1]), (32, -9, 9, 0))
        for state in [-9, 9]:
            self.assertGreaterEqual(angles.count(state), 5)
        moves = [e for e in run.events if e[0] == "time"]
        self.assertEqual(moves[-1][2:4], (2, 13))
        self.assertGreaterEqual(sum(e[5] == 460 for e in moves), 10)
        for j, move in enumerate(moves):
            self.assertEqual(move[7], 1)
            if move[2] == 1:
                self.assertEqual(moves[j-1][2:6], (2, -13, 0, 60))
                self.assertEqual(abs(move[3]), 3)
