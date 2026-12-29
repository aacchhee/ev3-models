"""Flipper Sumo on one 45544, with light readings and ultrasonic millimetres."""
from unittest import TestCase

from ev3libs.testing import simulate
from examples.catalog import DEMOS
from tests.test_models import moves


class FlipperCore(TestCase):
    def play(self, light=15, mm=2550, buttons=(0, 2)):
        inputs = {3: (29, [light]*15), 4: (30, [mm]*15)}
        events = simulate(DEMOS["flipper-sumo-core"].lesson(), buttons=buttons, inputs=inputs)[0]
        return moves(events)

    def test_wait_and_invalid_distance(self):
        self.assertEqual(self.play(buttons=[0]*25), [])
        self.assertEqual(self.play(mm=29), [])

    def test_edge_takes_priority_over_lift(self):
        self.assertEqual(self.play(light=60, mm=50), [(6, -12, 70), (6, 12, 364)])

    def test_search_and_approach_are_bounded(self):
        self.assertEqual(self.play(mm=601), [(6, 10, 36)]*15)
        for distance in (56, 600):
            self.assertEqual(self.play(mm=distance), [(6, 12, 35)]*15)

    def test_lift_returns_to_start(self):
        for distance in (30, 55):
            self.assertEqual(self.play(mm=distance), [(1, -10, 15), (1, 10, 15)])
