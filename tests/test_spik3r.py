"""Replay the compiled package example with good and faulty sensor feedback."""
from unittest import TestCase

from ev3libs.testing import simulate
from examples.catalog import DEMOS, ir
from examples.encoder_samples import encoder_counts
from models import robot_for
from outcomes import Result
from tests.test_profiles import snippet


class ScorpionTests(TestCase):
    demo = DEMOS["scorpion"]

    def run_vm(self, *, buttons=(4,), travel=None, **hardware):
        return simulate(self.demo.lesson(), inputs=self.demo.inputs, buttons=buttons,
                        counts=encoder_counts(self.demo.encoder_travel if travel is None else travel),
                        motor_types=hardware.pop("motor_types", {0: 8}), **hardware)

    def test_exact_steps_and_braking(self):
        events, status, log = self.run_vm()
        self.assertEqual(status[-1], Result.DONE)
        self.assertTrue(log.complete)
        shifts = [(e[2], e[3], e[5], e[7]) for e in events if e[0] == "step"]
        self.assertEqual(shifts, [(1, 15, 17, 1)] * 6 + [(1, -15, 17, 1)] * 6 +
                         [(8, 15, 16, 1)] * 5 + [(8, -15, 16, 1)] * 5)
        self.assertIn(("time", 0, 2, 30, 0, 130, 0, 1), events)
        self.assertIn(("stop", 0, 11, 0), events)

    def test_signal_gap_never_rearms_the_package(self):
        inputs = {1: (16, (0, 100, 100, 0)), **ir((4, 0, 0, 0) + (0, 9) * 128)}
        events, status, _ = simulate(self.demo.lesson(), inputs=inputs, buttons=(4,),
                                     counts=encoder_counts(self.demo.encoder_travel), motor_types={0: 8})
        self.assertEqual([e[2] for e in events if e[0] == "step"], [1] * 12)
        self.assertFalse(any(e[0] == "time" for e in events))
        self.assertNotEqual(status[-1], Result.DONE)

    def test_no_index_wrong_motor_and_no_confirm(self):
        cls = robot_for("spik3r")
        for name in ("snap", "tail", "crawl"):
            with self.assertRaises(ValueError):
                snippet(cls, [f"r.{name}()"])
        for config in ({"buttons": ()}, {"motor_types": {0: 7}}, {"motor_types": {0: 8, 3: 126}}):
            events, status, _ = self.run_vm(**config)
            self.assertNotEqual(status[-1], Result.DONE)
            self.assertFalse(any(e[0] in ("step", "time") for e in events))

    def test_centre_and_feedback_faults_cancel_later_requests(self):
        for config in ({"buttons": (4, 0, 0, 2)}, {"buttons": (4,) + (0,) * 20 + (2,)},
                       {"travel": self.demo.encoder_travel[:-1]}, {"lost": 16}):
            events, status, _ = self.run_vm(**config)
            self.assertNotEqual(status[-1], Result.DONE)
            self.assertIn(("stop", 0, 11, 0), events)
            self.assertFalse(any(e[0] == "time" for e in events))
