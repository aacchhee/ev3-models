"""A double drive hub can be drawn with either face pointing outwards."""
import unittest

import numpy as np

from geometry import motor_bearings


class MotorHub(unittest.TestCase):
    def test_only_coaxial_centred_unique_hub(self):
        case = (1, 1, '99550c01', 15, np.eye(4))
        pose = np.eye(4)
        hub = (2, 1, '99617c01', 4, pose)
        self.assertEqual(list(motor_bearings([case, hub])), [(0, 1)])
        pose[:3, :2] *= -1
        self.assertEqual(list(motor_bearings([hub, case])), [(1, 0)])
        self.assertFalse(list(motor_bearings([hub, case, hub])))
        pose[0, 3] = 1
        self.assertFalse(list(motor_bearings([hub, case])))
        pose[0, 3] = 0
        pose[:3, :3] = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]
        self.assertFalse(list(motor_bearings([hub, case])))


if __name__ == '__main__':
    unittest.main()
