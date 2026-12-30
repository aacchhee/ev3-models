"""Check TRACK3R's two crank links, moving tips and foam-block envelope.

Run from the model checkout using the same part archive as the drawings.
All load, compliance and alignment limits are conditions for a physical test.
"""
from functools import cache
from math import cos, dist, radians, sin, tan
from pathlib import Path
from unittest import TestCase, main

import numpy as np

from assemble import claw_pose, project
from connections import Library


class ClawTravel(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.library = Library(Path("ldraw/used-parts.zip"))
        _, _, cls.parts, _ = project()

    @cache
    def mesh(self, name):
        return self.library.triangles(name + ".dat").reshape(-1, 3, 3)

    def vertices(self, pose, ref):
        name, _, origin, turn = pose[ref-1]
        return .4 * (self.mesh(name) @ np.reshape(turn, (3, 3)).T + origin)

    def measure(self, degrees):
        pose = claw_pose(self.parts, degrees)

        def centre(i):
            return np.asarray(pose[i-1][2])

        contacts, clearances = [], []
        for i, side in enumerate((-1, 1)):
            first = 411 + 10*i
            follower, pin = centre(first+4), centre(436+i)
            self.assertAlmostEqual(dist(centre(431+i)[1:], follower[1:]), 20, delta=.001)
            self.assertAlmostEqual(dist(follower, pin), 40, delta=.001)
            # Both actual end holes of the three-hole beam must stay on the pins.
            _, _, origin, turn = pose[446+i-1]
            for sign, point in ((1, follower), (-1, pin)):
                hole = origin + sign*20*np.reshape(turn, (3, 3))[:, 2]
                self.assertLess(dist(hole[1:], point[1:]), .001)
            axle = self.vertices(pose, 431+i)
            link = self.vertices(pose, 446+i)
            self.assertGreaterEqual(axle[:, :, 0].min() - link[:, :, 0].max(), .199)

            triangles = np.concatenate([self.vertices(pose, ref) for ref in range(first, first+10)])
            clearances.append(self.floor - triangles[:, :, 1].max())
            # Clip crossing edges too, so a slanted beam cannot escape the test.
            # Allow 5 mm extra height over the 36 mm block for pitch and flex.
            top = self.floor - 41
            vertices = triangles.reshape(-1, 3)
            near = vertices[vertices[:, 1] >= top]
            ends = np.roll(triangles, 1, axis=1)
            through = (triangles[:, :, 1] < top) & (ends[:, :, 1] >= top)
            a = triangles[through]
            delta = ends[through] - a
            edge = a + delta * ((top - a[:, 1]) / delta[:, 1])[:, None]
            face = np.vstack([near, edge])
            _, y, z = face[np.argmin(side * face[:, 2])]
            self.assertTrue(8 < self.floor - y < 31)
            self.assertTrue(np.all((-178.41 <= near[:, 0]) & (near[:, 0] <= -138.39)))
            contacts.append(z)
        return np.array([*contacts, *clearances])

    def test_close_and_return(self):
        # Both 53992 belts define the flat plate, y increasing down in LDraw.
        self.floor = max(self.vertices(self.parts, i+1)[:, :, 1].max()
                         for i, (name, *_) in self.parts.items() if name.startswith("53992k"))
        self.assertAlmostEqual(self.floor, 22, places=3)
        angles = np.linspace(-2, 12, 141)  # ±1° initial index and ±1 encoder count
        sweep = np.array([self.measure(angle) for angle in angles])
        back = np.array([self.measure(angle) for angle in angles[::-1]])
        np.testing.assert_allclose(back[::-1], sweep, atol=1e-6)
        self.assertTrue(np.all(np.diff(sweep[:, 0]) > 0))
        self.assertTrue(np.all(np.diff(sweep[:, 1]) < 0))
        for angle in (-2, 0, 2, 8, 10, 12):
            left, right, low, high = sweep[(angle+2)*10]
            print(f"A {angle:3}°  contact {left:6.2f} {right:6.2f}  "
                  f"opening {right-left:6.2f}  floor {low:5.2f} {high:5.2f} mm")

        # From the tread contact near x=-20 to the forward tip at -178.4 mm.
        # Budget 1° nose-down, 0.75 mm belt play and 0.75 mm jaw deflection.
        floor_margin = sweep[:, 2:].min() - 160*tan(radians(1)) - .75 - .75
        self.assertGreater(floor_margin, .9)
        # 122 ±1 mm width, centred 9 ±1 mm to the robot's right, yaw ≤1°.
        # A 60 mm deep block must fit at both ends of the drive.
        half = 123/2 + 30*sin(radians(1))
        left, right = sweep[40, :2]  # most closed open pose
        self.assertLess(left, 8-half)
        self.assertGreater(right, 10+half)
        left, right = sweep[100, :2]  # least closed grip
        inside = 121/2*cos(radians(1)) - 30*sin(radians(1))
        self.assertGreater(left, 10-inside)
        self.assertLess(right, 8+inside)
        gap = sweep[:, 1] - sweep[:, 0]
        self.assertLess(123 - gap.min(), 17)
        self.assertGreater(121 - gap[100], 4)
        self.assertAlmostEqual(gap[20], 130.68, delta=.1)
        self.assertAlmostEqual(gap[120], 111.66, delta=.1)
        # Virtual work upper bound for two 0.18 N normal forces, excluding friction.
        torque = .18 * np.max(-np.diff(gap)/np.diff(np.radians(angles)))
        self.assertLess(torque, 27)
        print(f"Combined floor margin {floor_margin:.2f} mm, peak squeeze torque {torque:.2f} mN m")


if __name__ == "__main__":
    main()
