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
        self.assertEqual(self.play(light=60, mm=50), [(6, -12, 29)] * 11)

    def test_search_and_approach_are_bounded(self):
        self.assertEqual(self.play(mm=601), [(6, 10, 24)] * 4)
        self.assertEqual(self.play(mm=150), [(6, 15, 26)])  # stale
        for distance in (30, 55, 2550):
            self.assertEqual(self.play(mm=distance), [])

    def test_lift_returns_to_start(self):
        demo = DEMOS["flipper-sumo-core"]
        events, _, _ = simulate(demo.lesson(), buttons=demo.buttons, inputs=demo.inputs)
        self.assertEqual(moves(events), [(6, 10, 24)] + [(6, 15, 26)] * 3 + [(6, 12, 8)] * 3
                         + [(1, -10, 8), (1, -10, 7), (1, 10, 15)] + [(6, -12, 29)] * 3)
