"""Travel, edge triggering and a jam at the claw motor, all offline."""
import unittest

from ev3libs.testing import simulate
from examples.robots import gripper
from outcomes import Result


class GripperLimits(unittest.TestCase):
    def replay(self, keys, hits, **settings):
        data = [(0, 0, 0, k) for k in keys]
        events, status, _ = simulate(gripper(), inputs={
            4: (33, data), 1: (16, [100*h for h in hits])}, **settings)
        self.assertIn(('stop', 0, 7, 0), events)
        position = 0
        motion = []
        for e in events:
            if e[0] == 'step' and e[2] == 1:
                self.assertEqual(e[5], 15)
                position += 15 if e[3] > 0 else -15
                self.assertIn(position, (0, 15))
                motion.append(position)
        return motion, status

    def test_held(self):
        for key, expected in [(1, [15]), (2, [])]:
            self.assertEqual(self.replay([key]*10, [0]*10)[0], expected)
        self.assertEqual(self.replay([1]*5 + [2]*5, [0]*10)[0], [15, 0])

    def test_two_contacts_and_startup(self):
        self.assertEqual(self.replay([0]*10, [1]*10)[0], [])
        self.assertEqual(self.replay([0, 0, 2, 0, 0]*2, [0, 1, 1, 1, 0]*2)[0], [15, 0, 15, 0])
        self.assertEqual(self.replay([2]*10, [0, 1]*5)[0], [])

    def test_stall(self):
        motion, status = self.replay([1]*10, [0]*10, counts=lambda index, ms: 0)
        self.assertIn(Result.NO_ROTATION, status)
        self.assertEqual(motion, [15])
