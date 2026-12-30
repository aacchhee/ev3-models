"""Offline checks for the supervised game. Button presses stand in for witnesses."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator
from ev3libs.language import from_python
from models import robot_for
from tests.test_profiles import snippet


SOURCE = Path(__file__).parents[1] / "robots/sh3ll-game/shuffle.py"
ROUND = Lesson(from_python(SOURCE.read_text(encoding="utf8"), wrapper_module="studio"))


def keys(*choices):
    return {"button0": [pair for t, key in zip((.5, 6, 11, 16, 20), choices)
                        for pair in ((t, key), (t + .35, 0))]}


class LostMotion(Simulator):
    """Drop or shorten one commanded stroke independently of the button script."""

    def __init__(self, stroke, shortfall=None):
        super().__init__(keys(1, 4, 3, 4, 4))
        self.stroke = stroke
        self.shortfall = shortfall

    def motor(self, ports, speeds, duration, power=False):
        self.stroke -= 1
        if self.stroke == 0:
            if self.shortfall is None:
                return
            duration -= self.shortfall / abs(10 * speeds[0])
        super().motor(ports, speeds, duration, power)


def strokes(result):
    return [(port, round(speed * t * 10)) for _, op, port, (speed,), t in
            (row for row in result["events"] if row[1] == "move")]


def messages(result):
    return [row[2] for row in result["events"] if row[1] == "write"]


class ShellGameTests(TestCase):
    def test_wiring_and_compilation(self):
        self.assertTrue(ROUND.compile().startswith(b"LEGO"))
        self.assertEqual(set(ROUND.robot().compile_with_ports()[1].devices), set("ABC"))
        cls = robot_for("sh3ll-game", roles={"left_bar": "D", "right_bar": "B", "lift": "C"})
        self.assertEqual(snippet(cls, ["r.swap_left()"]).motor_mask, 8)
        self.assertEqual(snippet(cls, ["r.swap_right()"]).motor_mask, 2)
        self.assertEqual(snippet(cls, ["r.try_lift()"]).motor_mask, 4)
        for roles in (dict(left_bar="C"), dict(right_bar=3), dict(lift=None), dict(typo=1)):
            with self.assertRaises(ValueError):
                robot_for("sh3ll-game", roles=roles)

    def test_shared_motor_port_never_moves(self):
        for first, duplicate in (("A", "B"), ("A", "C"), ("B", "C")):
            with self.subTest(first=first, duplicate=duplicate):
                source = SOURCE.read_text(encoding="utf8").replace(f'"{first}"', f'"{duplicate}"')
                program = Lesson(from_python(source, wrapper_module="studio"))
                self.assertTrue(program.compile().startswith(b"LEGO"))
                result = program.simulate(keys(1, 4, 3, 4, 4), seconds=30)
                self.assertTrue(result["complete"])
                self.assertFalse(strokes(result))

    def test_all_starts_and_guesses(self):
        for start, answer, order in ((1, 3, "BCC"), (2, 1, "BCB"), (3, 2, "BC")):
            for guess in (1, 2, 3):
                with self.subTest(start=start, guess=guess):
                    result = ROUND.simulate(keys(start, 4, guess, 4, 4), seconds=30)
                    self.assertTrue(result["complete"])
                    expected = [(p, angle) for p in order for angle in (237, -57)]
                    self.assertEqual(strokes(result), expected + [("A", 133), ("A", -133)])
                    self.assertEqual(result["angles"]["A"], 0)
                    for p in "BC":
                        self.assertEqual(result["angles"][p], 180 * order.count(p))
                    text = messages(result)
                    self.assertLess(text.index("Guess L / M / R"), text.index("See token?"))
                    self.assertEqual(text[-2:], ["Correct" if guess == answer else "Miss", "Power off. Reset."])

    def test_denied_reveal_timeout_and_held_key(self):
        for inputs in (keys(1, 4, 3, 4, 5), keys(1, 4, 3, 4), {"button0": [(0.5, 1), (1, 0), (6, 4),
                                                                            (7, 0), (11, 3), (12, 0), (16, 4)]}):
            result = ROUND.simulate(inputs, seconds=34)
            self.assertTrue(result["complete"])
            self.assertEqual(strokes(result)[-1], ("A", -133))
            self.assertIn("No result", messages(result))
            self.assertFalse({"Correct", "Miss"} & set(messages(result)))

    def test_interrupt_or_no_fresh_press(self):
        for inputs, count in (({}, 0), ({"button0": 2}, 0), (keys(5), 0), (keys(1), 2),
                              (keys(1, 5), 2), (keys(1, 4, 5), 4), (keys(1, 4, 1, 5), 6)):
            result = ROUND.simulate(inputs, seconds=29)
            self.assertTrue(result["complete"])
            self.assertEqual(len(strokes(result)), count)
            self.assertFalse({"Correct", "Miss", "See token?"} & set(messages(result)))

    def test_disabled_or_short_stroke_cannot_score(self):
        for n in range(1, 9):
            for shortfall in (None, 4):
                with self.subTest(stroke=n, shortfall=shortfall):
                    device = LostMotion(n, shortfall)
                    result = Machine(ROUND.program, device).run(seconds=35)
                    self.assertTrue(result["complete"])
                    self.assertFalse(device.running)
                    self.assertEqual(device.stroke, 0)
                    self.assertFalse({"Correct", "Miss"} & set(messages(result)))
