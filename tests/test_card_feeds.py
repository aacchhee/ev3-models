"""Exercise the compiled examples with the two different touch policies."""
from unittest import TestCase

from ev3libs.testing import simulate
from examples.catalog import DEMOS
from models import PROFILES
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet

DEAL = "ev3ram-card-dispenser"
SHUFFLE = "ev3ram-card-shuffler"


class CardFeedTests(TestCase):
    def replay(self, name, result=Result.DONE, **hardware):
        demo = DEMOS[name]
        robot = demo.lesson()
        hardware.setdefault("inputs", demo.inputs)
        events, status, _ = simulate(robot, buttons=demo.buttons, **hardware)
        self.assertEqual(status[-1], result)
        self.assertIn(("stop", 0, robot.motor_mask, 0), events)
        return moves(events)

    def test_two_light_readings_and_independent_turns(self):
        out, back, card = (4, -5, 8), (4, 5, 8), (8, -10, 245)
        for first in (0, 100):
            for second in (0, 100):
                inputs = {1: (29, [0, 100]), 2: (16, [first, second])}
                expected = [out] + ([] if first else [card]) + [back, back]
                expected += ([] if second else [card]) + [out]
                self.assertEqual(self.replay(DEAL, inputs=inputs), expected)

    def test_release_rearms_only_after_a_sample(self):
        for levels, order in (([0]*4, "ADAD"), ([100]*4, "DAD"),
                              ([100, 0, 100, 0], "DD"), ([100, 100, 0, 100], "DA")):
            expected = [(1 if p == "A" else 8, -15, 245) for p in order]
            self.assertEqual(self.replay(SHUFFLE, inputs={4: (16, levels)}), expected)

    def test_stall_missing_motor_or_bad_input_ends_cycle(self):
        for name in (SHUFFLE, DEAL):
            self.assertEqual(len(self.replay(name, Result.NO_ROTATION, counts=lambda i, t: 0)), 1)
            self.assertEqual(self.replay(name, Result.NO_MOTOR, motor_types={i: 126 for i in range(4)}), [])
        self.assertEqual(self.replay(SHUFFLE, Result.NO_TOUCH, inputs={4: (126, [0])}), [])
        for result, inputs in ((Result.NO_COLOR, {1: (126, [0])}),
                               (Result.NO_TOUCH, {1: (29, [80]), 2: (29, [0])})):
            self.assertEqual(self.replay(DEAL, result, inputs=inputs), [(4, -5, 8)])

    def test_configured_roles_reach_the_brick(self):
        for name, roles, action, inputs, masks in (
            (DEAL, dict(base="D", rollers="C", card="4", skip="3"), "r.deal_pair()",
             {4: (29, [10, 20]), 3: (16, [100, 0])}, [8, 8, 8, 4, 8]),
            (SHUFFLE, dict(left_feed="B", right_feed="C", pause="2"), "r.alternate(2)",
             {2: (16, [100]*4)}, [4, 2, 4]),
        ):
            robot = snippet(PROFILES[name].configure(**roles), [action])
            events, status, _ = simulate(robot, inputs=inputs)
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual([mask for mask, speed, amount in moves(events)], masks)
