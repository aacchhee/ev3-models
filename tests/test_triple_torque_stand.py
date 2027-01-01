"""Nominal 200 g/m² practice stand, without tape and reflector corrections."""
from math import atan, degrees
from unittest import TestCase


class PracticeStand(TestCase):
    def test_balance_with_rear_overhang(self):
        points = [(0, 25), (36, 25), (36, 0), (70, 0), (70, 25),
                  (62, 25), (62, 120), (60, 120), (60, 25), (36, 25)]
        length = x = y = 0
        folds = []
        for (a, b), (c, d) in zip(points, points[1:]):
            width = abs(a-c) + abs(b-d)
            length += width
            folds.append(length)
            x += width * (a+c)/2
            y += width * (b+d)/2
        self.assertEqual(folds, [36, 61, 95, 120, 128, 223, 225, 320, 344])
        strips = 20 * 26
        mass = (length + strips) * 120 * 200 / 1_000_000
        self.assertTrue(15 <= mass <= 25)
        # Even the lowest possible centroid must tip on the gauge.
        height = (y + strips*120) / (length + strips)
        self.assertGreater(height, 80)
        for overhang in (15.5, 16, 16.5):
            arm = 70 - (x + strips * (70 + overhang - 13)) / (length + strips)
            self.assertTrue(4 <= arm <= 5)
            self.assertLess(degrees(atan(arm / height)), 4)
        self.assertGreater((70 - (x + strips*61)/(length + strips))/height, .07)
