"""Puppy's leg and head directions. No robot is connected."""

import json
from pathlib import Path
import re
from unittest import TestCase

from models import PROFILES, Puppy, robot_for
from tests.test_models import moves
from tests.test_profiles import snippet
from ev3libs.testing import simulate

MODEL = Path(__file__).parents[1] / "cad/rovers/geometry/models/puppy/model.ldr"


class PuppyTests(TestCase):
    def setUp(self):
        self.rows = [line.split() for line in MODEL.read_text(encoding="utf8").splitlines()]

    def placed(self, name):
        return [[float(v) for v in row[2:14]] for row in self.rows if row[:1] == ["1"] and row[14] == name]

    def test_stretch_rises_from_sitting_and_returns(self):
        """A large motor turns its hub about its own -x axis. LDraw's y points down."""
        (sensor,), motors = self.placed("95650.dat"), self.placed("95658.dat")
        self.assertEqual(sorted(motor[0] for motor in motors), [-80, 80])
        for motor in motors:
            axis = [-motor[3], -motor[6], -motor[9]]
            self.assertEqual(axis, [1, 0, 0])
            # Positive power folds the feet under the body, towards the head with the colour sensor.
            self.assertGreater(axis[0] * (sensor[2] - motor[2]), 0)
        events, _, _ = simulate(snippet(robot_for("puppy"), ["r.stretch()"]))
        self.assertEqual(moves(events), [(9, -15, 25), (9, 15, 25)])

    def test_nod_is_five_degrees_of_the_head(self):
        teeth = {"3648b.dat": 24, "32270.dat": 12, "32498.dat": 36}
        self.assertEqual([len(self.placed(name)) for name in teeth], [1, 2, 2])
        self.assertEqual(len(self.placed("4716.dat")), 1)
        ratio = teeth["3648b.dat"] * teeth["32498.dat"] / teeth["32270.dat"]
        events, _, _ = simulate(snippet(robot_for("puppy"), ["r.nod()"]))
        down, up = moves(events)
        self.assertEqual((down[0], down[2] / ratio, down[1]), (4, 5, -up[1]))
        self.assertGreater(down[1], 0)
        self.assertEqual(up[2], down[2])
        self.assertIs(PROFILES["puppy"].robot, Puppy)

    def test_notes_name_the_right_steps(self):
        """The battery goes in and motor C may first run at the steps that the preparation notes name."""
        steps = [step["id"] for step in json.loads(MODEL.with_name("plan.json").read_text(encoding="utf8"))["steps"]]
        notes = (Path(__file__).parents[1] / "studio/guides/lessons/needs.yml").read_text(encoding="utf8")
        fit = notes[notes.index("\npuppy:\n"):].partition("  fit:\n")[2].splitlines()[:2]
        for line, step in zip(fit, ("battery", "start"), strict=True):
            self.assertEqual(re.findall(r"\d+", line), [str(steps.index(step) + 1)] * 4)

    def test_devices(self):
        model, fitted = PROFILES["puppy"], {"A": 7, "C": 8, "D": 7, "1": 16, "4": 29}
        self.assertFalse(model.mismatches(fitted))
        for socket in fitted:
            self.assertTrue(model.mismatches({**fitted, socket: 126}))
