"""Run with the drawing dependencies and the repository's pinned parts archive."""
from pathlib import Path
import unittest

import numpy as np

import geometry as g


class Battery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        g.init(Path(__file__).resolve().parents[2] / "ldraw/used-parts.zip")

    def test_factory_pose_only(self):
        body = np.array([[-1., 0., 0., 0.], [0., .8, -.6, -420.],
                         [0., -.6, -.8, 40.], [0., 0., 0., 1.]])
        pack = body.copy()
        pack[:3, 3] = (0, -348, -14)
        rows = [(1, 1, "99141c01", 15, body), (2, 2, "95656", 71, pack)]
        for order in (rows, rows[::-1]):
            self.assertEqual(len(g.welds(order)), 1)
            self.assertEqual(g.volume_faults(order), [])
        pack[0, 3] += 2
        self.assertEqual(g.welds(rows), [])
        self.assertTrue(g.volume_faults(rows))
        pack[0, 3] = 0
        pack[:3, :2] *= -1
        self.assertEqual(g.welds(rows), [])


if __name__ == "__main__":
    unittest.main()
