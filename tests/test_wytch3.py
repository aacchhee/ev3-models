"""Wytch3 direction and broom. The remote readings are simulated."""

from pathlib import Path
from unittest import TestCase

from ev3libs.testing import simulate
from examples.__main__ import replay
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet

MODEL = Path(__file__).parents[1] / "cad/classroom/geometry/models/wytch3/model.ldr"


class Wytch3Tests(TestCase):
    def run_lines(self, *lines, **settings):
        events, status, _ = simulate(snippet(robot_for("wytch3", **settings), list(lines)))
        self.assertEqual(status[-1], Result.DONE)
        return [event for event in events if event[0] in ("sync", "step", "step_sync")]

    def test_remote_keys(self):
        for key, expected in ((0, []), (5, [(6, -15, 200)]), (9, [(6, -15, 250)])):
            self.assertEqual(moves(replay("wytch3", keys=[key]).events), expected)

    def test_positive_power_drives_away_from_the_sensor(self):
        """A large motor turns its hub about its own -x axis. LDraw's y points down."""
        rows = [line.split() for line in MODEL.read_text(encoding="utf8").splitlines()]
        def placed(name):
            return [[float(v) for v in row[2:14]] for row in rows if row[:1] == ["1"] and row[14] == name]
        (sensor,), motors = placed("95654.dat"), placed("95658.dat")
        self.assertEqual(sorted(motor[2] for motor in motors), [-140, 140])
        for motor in motors:
            axis = [-motor[3], -motor[6], -motor[9]]
            self.assertEqual(axis, [0, 0, -1])
            # The lower edge of the track moves against the robot, by axis z times wheel radius.
            self.assertLess(axis[2] * sensor[0], 0)
        self.assertEqual(robot_for("wytch3").ratio, -1)

    def test_forward_moves_use_her_own_left(self):
        self.assertEqual(self.run_lines("r.ride()"), [("sync", 0, 6, -15, 0, 200, 1)])
        self.assertEqual(self.run_lines("r.move(0.2, speed=15)"), self.run_lines("r.ride()"))
        # Turning left slows C, which is on her left when she looks past the sensor.
        self.assertEqual(self.run_lines("r.move(0.2, speed=15, turn=100)"), [("sync", 0, 6, -15, 100, 200, 1)])
        self.assertEqual(self.run_lines("r.move(0.2, speed=15)", gear_ratio=1), [("sync", 0, 6, 15, 0, 200, 1)])

    def test_sweep_turns_only_the_broom(self):
        self.assertEqual(self.run_lines("r.sweep()"), [("step", 0, 1, 20, 0, 90, 0, 1)])

    def test_devices(self):
        model, fitted = PROFILES["wytch3"], {"A": 8, "B": 7, "C": 7, "4": 33}
        self.assertFalse(model.mismatches(fitted))
        for socket in ("B", "C", "4"):
            self.assertTrue(model.mismatches({**fitted, socket: 126}))
        self.assertTrue(model.mismatches({**fitted, "A": 7}))
