"""Verify logical sides, accessory and gyro on simulated ports."""

from unittest import TestCase

from studio.guides.catalogue import catalogue

from ev3libs.testing import simulate
from ev3lessons import CompactBot, CompactWiring
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet, types


class Compact(TestCase):
    def test_suggested_roles(self):
        entry = next(row for row in catalogue() if row["id"] == "compact-bot")
        profile = entry["profiles"][0]
        self.assertEqual(profile["roles"], {
            "A": "wireMiddle",
        })

    def test_direct_drive_pair(self):
        robot = CompactBot(motors="DC")
        self.assertEqual(robot._ports, (8, 4))
        self.assertEqual(robot.wiring, CompactWiring(left_motor="D"))
        for pair in ("AB", "BA", "DD", None):
            with self.assertRaises(ValueError):
                CompactBot(motors=pair)

    def test_wiring(self):
        model = PROFILES["compact-bot"]
        self.assertEqual(model.kit, "45544 + 1 large motor")
        motors = {"A": 7, "B": 7, "C": 7}
        self.assertFalse(model.mismatches(motors))
        self.assertFalse(model.mismatches({**motors, "2": 32}))
        for p in motors:
            self.assertTrue(model.mismatches({**motors, p: 126}))
        self.assertTrue(model.mismatches({**motors, "2": 29}))
        for invalid in (dict(tool_motor="B"), dict(right_motor=None), dict(left_motor="2"),
                        dict(gyro=5), dict(gyro=True)):
            with self.assertRaises(ValueError):
                CompactWiring(**invalid)

    def test_direction_and_remapping(self):
        layout = CompactWiring(left_motor="D", right_motor="A", tool_motor="B", gyro=None)
        cls = robot_for("compact-bot", ports=layout.ports())
        self.assertNotIn("angle", cls.api())
        self.assertEqual((cls.connections["B"], cls.connections["C"]), ("D", "A"))
        events, status, _ = simulate(snippet(cls, ["r.move(degrees=30)", "r.mission()", "r.attachment(-10)"]),
                                     buttons=[2], motor_types=types(cls.profile))
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(9, 25, 30), (9, -15, 40), (2, 15, 20),
                                         (2, -15, 20), (2, -15, 10)])
        self.assertIn(("stop", 0, 11, 0), events)

    def test_gyro_and_disconnected_motor(self):
        cls = robot_for("compact-bot", ports=CompactWiring(gyro=4).ports())
        lesson = snippet(cls, ["angle = r.angle()", "r.log(angle)", "r.mission()"])
        for kind, motor, ok in [(32, 7, True), (29, 7, False), (32, 126, False)]:
            events, status, _ = simulate(lesson, inputs={4: (kind, [12])}, buttons=[2], motor_types={1: motor})
            self.assertEqual(status[-1] == Result.DONE, ok)
            self.assertEqual(bool(moves(events)), ok)
