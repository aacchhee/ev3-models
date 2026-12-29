"""Simulate one cycle with the illustrated home position as zero."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from models import PROFILES
from tests.test_profiles import snippet

KEY = "ev3ram-candy-machine"
SOURCE = (Path(__file__).parents[1] / "robots" / KEY / "dispense.py").read_text(encoding="utf8")
PROGRAM = Lesson(from_python(SOURCE, wrapper_module="studio"))


class CandyMachineTests(TestCase):
    def test_mapped_sockets(self):
        model = PROFILES[KEY]
        cls = model.configure(crank="A", switch=2, chute=3)
        self.assertEqual(cls.profile.wiring, {"A": "large", "2": "touch", "3": "color"})
        self.assertEqual(snippet(cls, ["r.dispense()"]).motor_mask, 1)
        for settings in (dict(chute=1), dict(switch="B"), dict(crank=3), dict(chute=None)):
            with self.assertRaises(ValueError):
                model.configure(**settings)

    def test_wait_and_timeout(self):
        self.assertTrue(PROGRAM.compile().startswith(b"LEGO"))
        self.assertEqual(PROGRAM.simulate({"button0": 1, "touch1": 1})["events"], [])
        result = PROGRAM.simulate({"button0": 2, "reflection4": [[1, 11]]}, seconds=12)
        self.assertTrue(result["complete"])
        self.assertEqual(result["events"], [])

    def test_one_push_per_start(self):
        for trigger in ({"touch1": [[1, 1]]}, {"reflection4": [[1, 12]]},
                        {"reflection4": [[0, 80], [1, 65]]}):
            with self.subTest(trigger=trigger):
                result = PROGRAM.simulate({"button0": [[.4, 2]], **trigger}, seconds=12)
                moves = [e for e in result["events"] if e[1] == "move"]
                self.assertEqual([(p, v, t) for _, _, p, v, t in moves],
                                 [("D", [8], .625), ("D", [-8], .625)])
                self.assertGreaterEqual(moves[0][0], 1)
                self.assertEqual(result["angles"]["D"], 0)
                self.assertTrue(result["complete"])
