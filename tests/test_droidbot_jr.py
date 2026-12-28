"""DroidBot Jr direction and devices. The infrared readings are simulated."""

import json
from pathlib import Path
from unittest import TestCase

from ev3libs.testing import simulate
from examples import ev3lessons as lessons
from examples.__main__ import replay
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet

MODEL = Path(__file__).parents[1] / "cad/lessons/geometry/models/droidbot-jr/model.ldr"


class DroidBotJrTests(TestCase):
    def placed(self, name):
        rows = [line.split() for line in MODEL.read_text(encoding="utf8").splitlines()]
        return [[float(v) for v in row[2:14]] for row in rows if row[:1] == ["1"] and row[14] == name]

    def test_positive_power_drives_away_from_the_infrared_sensor(self):
        """A large motor turns its hub about its own -x axis. LDraw's y points down."""
        motors = self.placed("95658.dat")
        (infrared,), (tool,) = self.placed("95654.dat"), self.placed("99455.dat")
        self.assertEqual([motor[2] for motor in motors], [0, 120])
        for motor in motors:
            axis = [-motor[3], -motor[6], -motor[9]]
            self.assertEqual(axis, [0, 0, 1])
            # The lower edge of the wheel moves against the robot, by axis z times wheel radius.
            self.assertGreater(axis[2] * tool[0], 0)
            self.assertLess(axis[2] * infrared[0], 0)
        self.assertEqual(robot_for("droidbot-jr").ratio, 1)

    def test_b_is_the_left_motor(self):
        """Looking along +x with y down, the left side has the larger z."""
        routes = json.loads(MODEL.with_name("plan.json").read_text(encoding="utf8"))["routes"]
        rows = [line.split() for line in MODEL.read_text(encoding="utf8").splitlines() if line.startswith("1 ")]
        b, c = (rows[routes[port]["device"] - 1] for port in "BC")
        self.assertEqual((b[14], c[14]), ("95658.dat", "95658.dat"))
        self.assertGreater(float(b[4]), float(c[4]))
        events, _, _ = simulate(snippet(robot_for("droidbot-jr"), ["r.move(0.2, speed=15, turn=100)"]))
        # A sharp turn to the left stops B, the left one.
        self.assertEqual([e for e in events if e[0] == "sync"], [("sync", 0, 6, 15, -100, 200, 1)])

    def test_lesson_reverses_until_something_is_near(self):
        events, status, data = simulate(lessons.droidbot_jr(), inputs={4: (33, [70, 26, 25])})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual([m[1] for m in moves(events)], [-15, -15])
        self.assertEqual([row[-1] for row in data.rows], [70, 26, 25])
        self.assertFalse(moves(simulate(lessons.droidbot_jr(), inputs={4: (33, [0])})[0]))
        self.assertEqual(moves(replay("droidbot-jr").events), moves(events))

    def test_no_forward_travel_towards_the_rear_sensor(self):
        robot = robot_for("droidbot-jr")
        for name in ("drive_until_obstacle", "drive_until_proximity"):
            self.assertNotIn(name, robot.api())
            with self.assertRaisesRegex(ValueError, "looks backwards"):
                simulate(snippet(robot, [f"r.{name}()"]))
        self.assertTrue({"proximity", "obstacle_ahead", "drive_until_touch", "tool"} <= set(robot.api()))
        self.assertIn("drive_until_obstacle", robot_for("enterprise-range").api())

    def test_tool_turns_only_the_medium_motor(self):
        events, status, _ = simulate(snippet(robot_for("droidbot-jr"), ["r.tool(-45)"]))
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual([e for e in events if e[0] in ("sync", "step", "step_sync")], [("step", 0, 1, -15, 0, 45, 0, 1)])

    def test_devices(self):
        model, fitted = PROFILES["droidbot-jr"], {"A": 8, "B": 7, "C": 7, "1": 16, "3": 29, "4": 33}
        self.assertFalse(model.mismatches(fitted))
        for socket in ("B", "C", "4"):
            self.assertTrue(model.mismatches({**fitted, socket: 126}))
