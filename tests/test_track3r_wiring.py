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
                             ("ball", [25])):
            with self.subTest(tool=tool):
                cls = robot_for("track3r-" + tool, **settings)
                lesson = DEMOS[tool].lesson(**settings)
                self.assertEqual(lesson.compile(), snippet(cls, ["r.mission()"]).compile())
                events, status, _ = simulate(lesson, inputs={1: (33, [9, 9, 0, 5, 8]+[0]*5)},
                                             motor_types={0: 7, 2: 8, 3: 7})
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual([(mask, speed) for mask, speed, _ in moves(events)],
                                 [(4, s) for s in speeds] + [(9, 25), (9, -25)])
                if tool == "hammer":
                    self.assertEqual(moves(events)[:2], [(4, 15, 175), (4, -15, 175)])
                elif tool == "ball":
                    self.assertEqual(moves(events)[0], (4, 25, 1080))

    def test_claw_keeps_grip_through_turn_on_remapped_outputs(self):
        settings = dict(left_motor="D", right_motor="A", tool_motor="C", infrared=1)
        cls = robot_for("track3r-claw", **settings)
        lesson = DEMOS["claw"].lesson(**settings)
        self.assertEqual(lesson.compile(), snippet(cls, ["r.mission()"]).compile())
        self.assertEqual(lesson.compile_with_ports()[1].devices,
                         {"A": (7,), "C": (8,), "D": (7,), "1": (33,)})
        hardware = {0: 7, 2: 8, 3: 7}
        inputs = {1: (33, [5, 9, 0, 5, 1, 4, 4, 4, 4, 8])}
        events, status, _ = simulate(lesson, inputs=inputs, motor_types=hardware)
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(9, 12, 150), (4, 8, 10), (9, 12, 150),
                                        (9, 10, 150), (4, -8, 10), (9, -12, 150)])
        self.assertIn(("sync", 0, 9, 10, -100, 150, 1), events)
        for port in hardware:
            events, status, _ = simulate(lesson, inputs=inputs,
                                         motor_types={**hardware, port: 15-hardware[port]})
            self.assertEqual(status[-1], Result.NO_MOTOR)
            self.assertEqual(moves(events), [])

    def test_claw_neutral_and_incomplete_release(self):
        lesson = DEMOS["claw"].lesson()
        for keys in ([9, 9, 0, 5, 8, 4, 4, 4, 0, 4], [9, 5, 6, 7, 2, 8, 0, 0, 0, 0]):
            events, status, _ = simulate(lesson, inputs={4: (33, keys)}, motor_types={0: 8})
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(1, 8, 10), (6, 12, 150)])
            self.assertEqual([e for e in events if e[0] in ("sync", "step", "stop")][-1],
                             ("stop", 0, 7, 0))
