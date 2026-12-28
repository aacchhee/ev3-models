"""Each TRACK3R configuration exposes only the motions of the fitted tool."""
from unittest import TestCase

from ev3libs.testing import simulate
from examples.catalog import DEMOS
from models import robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet


class TrackedBuilds(TestCase):
    def test_required_devices(self):
        for name in ("track3r", "track3r-ball", "track3r-claw", "track3r-hammer", "track3r-spinner"):
            with self.subTest(name=name):
                cls = robot_for(name)
                plugged = {"B": 7, "C": 7, "4": 33}
                if name != "track3r":
                    plugged["A"] = 8
                    with self.assertRaises(ValueError):
                        robot_for(name, tool_motor=None)
                self.assertEqual("hammer" in cls.api(), name == "track3r-hammer")
                self.assertEqual(cls.profile.mismatches(plugged), [])
                for port in plugged:
                    self.assertTrue(cls.profile.mismatches({**plugged, port: 126}))
                    self.assertTrue(cls.profile.mismatches({**plugged, port: 8 if plugged[port] == 7 else 7}))
                for settings in (dict(left_motor="C"), dict(tool_motor="B"), dict(infrared="A"),
                                 dict(left_motor=3), dict(infrared=None), dict(right_motor=None)):
                    with self.assertRaises(ValueError):
                        robot_for(name, **settings)

    def test_optional_sensor_and_chassis(self):
        cls = robot_for("track3r-spinner", color=None)
        self.assertNotIn("reflection", cls.api())
        self.assertIn("reflection", robot_for("track3r-spinner", color=2).api())
        with self.assertRaises(ValueError):
            robot_for("track3r-spinner", color=4)
        cls = robot_for("track3r", tool_motor=None)
        self.assertEqual(cls.profile.wiring, {"B": "large", "C": "large", "4": "infrared"})
        lesson = DEMOS["tracker"].lesson(tool_motor=None)
        events, status, _ = simulate(lesson, inputs={4: (33, [9, 0, 5, 8] + [0]*6)})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual([(mask, speed) for mask, speed, _ in moves(events)], [(6, 25), (6, -25)])

    def test_each_tool_on_remapped_outputs(self):
        settings = dict(left_motor="D", right_motor="A", tool_motor="C", infrared=1)
        for tool, speeds in (("hammer", [15, -15]), ("spinner", [15, 15]),
                             ("ball", [25]), ("claw", [20, -20])):
            with self.subTest(tool=tool):
                cls = robot_for("track3r-" + tool, **settings)
                lesson = DEMOS[tool].lesson(**settings)
                self.assertEqual(lesson.compile(), snippet(cls, ["r.mission()"]).compile())
                events, status, _ = simulate(lesson, inputs={1: (33, [9, 9, 0, 5, 8]+[0]*5)},
                                             motor_types={0: 7, 2: 8, 3: 7})
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual([(mask, speed) for mask, speed, _ in moves(events)],
                                 [(4, s) for s in speeds] + [(9, 25), (9, -25)])
                if tool == "claw":
                    self.assertEqual(moves(events)[:2], [(4, 20, 10), (4, -20, 10)])
                elif tool == "hammer":
                    self.assertEqual(moves(events)[:2], [(4, 15, 175), (4, -15, 175)])
                elif tool == "ball":
                    self.assertEqual(moves(events)[0], (4, 25, 1080))
