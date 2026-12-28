"""Check the two socket shapes and an axle passing through a beam into a motor."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "cad/lessons/geometry")]

from connections import Library
from pull import joints
import sight
import socket_marks


class SocketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = Library(ROOT / "ldraw/used-parts.zip")
        cls.addClassCleanup(cls.lib.zip.close)
        # One axle, a beam, a medium motor and both holes of a black liftarm.
        cls.rows = [
            ("41239", 71, [100, 0, -160], [0, 1, 0, 1, 0, 0, 0, 0, 1]),
            ("99455", 15, [90, 0, -260], [0, 0, -1, 0, 1, 0, 1, 0, 0]),
            ("32073", 71, [120, 0, -260], np.eye(3)),
            ("60483", 0, [120, 0, -260], [0, 1, 0, 0, 0, -1, -1, 0, 0]),
            ("2780", 0, [130, -20, -260], np.eye(3)),
        ]
        cls.shifts = np.zeros((5, 3))
        cls.shifts[2:, 0] = [90, 185, 235]

    def test_each_receiver(self):
        marks = socket_marks.marks(self.lib, self.rows, self.shifts, joints(self.lib, self.rows))
        sockets = {key for _, _, key in marks}
        self.assertEqual(len(marks), 8)
        self.assertCountEqual([(k.part, bool(k.arm)) for k in sockets],
                              [("41239", False), ("99455", True), ("60483", True), ("60483", False)])
        for centre, normal, key in marks:
            if key.part == "60483":
                self.assertEqual(centre[1], 0 if key.arm else -20)
            if key.arm:
                self.assertAlmostEqual(normal @ key.arm, 0)
                self.assertEqual(socket_marks.cross_samples(centre, normal, key.arm).shape, (24, 3))
            self.assertEqual(len(socket_marks.renderer_mark(centre, normal, key.arm)), 3 if key.arm else 2)

    def test_h25_crank_gear(self):
        # Only the central hole of the 24-tooth gear is keyed. Rotate
        # the gear to check that the green cross rotates with the part.
        d = np.sqrt(.5)
        rotation = np.array([[d, -d, 0], [d, d, 0], [0, 0, 1]])
        ends = np.array([[0., 0, -10], [0., 0, 10]])
        for number in ("3648b", "3648"):
            row = (number, 72, [0, 0, 0], rotation)
            np.testing.assert_allclose(socket_marks.cross_arm(self.lib, row, ends), [d, d, 0])
            for x in (-10, 10):
                for y in (-10, 10):
                    crank = ends + rotation @ [x, y, 0]
                    self.assertIsNone(socket_marks.cross_arm(self.lib, row, crank))

    def test_lesson_marks(self):
        marks = sight.marks(self.lib, self.rows, self.shifts)
        self.assertEqual(len(marks), 8)
        self.assertEqual(sum(arm is not None for *_, arm in marks), 4)
        self.assertEqual(sight.marks(self.lib, self.rows, np.zeros_like(self.shifts)), [])


if __name__ == "__main__":
    unittest.main()
