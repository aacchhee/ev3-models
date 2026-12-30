"""Check gearing and the single-action edge guard on remapped hardware."""

from unittest import TestCase

from studio.guides.catalogue import catalogue

from ev3libs.testing import simulate
from ev3lessons import TorqueWiring, TripleTorque
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet, types


class Torque(TestCase):
    def test_suggested_roles(self):
        entry = next(row for row in catalogue() if row["id"] == "triple-torque")
        profile = entry["profiles"][0]
        self.assertEqual(profile["roles"], {
            "A": "wireLift",
            "3": "wireColourLeft",
            "1": "wireColourRight",
        })

    def test_reflection_threshold(self):
        cls = robot_for("triple-torque")
        for level in (-1, 101):
            with self.assertRaisesRegex(ValueError, "reflection threshold"):
                snippet(cls, [f"edge = r.at_edge({level})"])

    def test_required_hardware(self):
        model = PROFILES["triple-torque"]
        self.assertEqual(model.kit, "45544 + 1 large motor + 1 colour sensor")
        connected = {"A": 7, "B": 7, "C": 7, "1": 29, "3": 29, "4": 30}
        self.assertFalse(model.mismatches(connected))
        for p in connected:
            self.assertTrue(model.mismatches({**connected, p: 126}))
        for invalid in (dict(lift_motor="B"), dict(left_motor=None), dict(left_edge=1),
                        dict(right_edge=4), dict(range_sensor=None), dict(range_sensor="B")):
            with self.assertRaises(ValueError):
                TorqueWiring(**invalid)

    def test_direct_motor_selection(self):
        for motors, mask in (("BC", 6), ("DC", 12)):
            robot = TripleTorque(motors=motors)
            robot.quarter_wheel()
            robot.try_flipper()
            events, status, _ = simulate(robot)
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(mask, 15, 270), (1, 15, 10), (1, -15, 10)])
        for motors in ("AD", "DA", "AA", "1D", "D"):
            with self.subTest(motors=motors), self.assertRaises(ValueError):
                TripleTorque(motors=motors)

    def test_border_and_range_ports_cannot_be_overridden_in_lessons(self):
        cls = robot_for("triple-torque")
        for line in ("r.mission(left_edge=3, right_edge=3)", "edge = r.at_edge(left=3, right=3)",
                     "r.mission(distance=4)"):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, "unexpected keyword"):
                snippet(cls, [line])

    def test_both_borders_override_lift_and_approach(self):
        layout = TorqueWiring(left_motor="D", right_motor="A", lift_motor="C",
                              left_edge=4, right_edge=2, range_sensor=1)
        cls = robot_for("triple-torque", ports=layout.ports())
        self.assertEqual((cls.connections["B"], cls.connections["C"]), ("D", "A"))
        self.assertEqual(cls.ratio, 3)
        lesson = snippet(cls, ["r.mission()"])
        for left, right, mm, expected in [
            (60, 30, 201, [(9, -12, 84)] * 11), (30, 60, 201, [(9, -12, 84)] * 11),
            (60, 30, 48, [(9, -12, 84)] * 11), (30, 60, 48, [(9, -12, 84)] * 11),
            (59, 59, 2550, []), (59, 59, 201, [(9, 15, 60)]),
            (59, 59, 200, [(9, 15, 60)]), (59, 59, 48, []),
        ]:
            events, status, _ = simulate(lesson, inputs={4: (29, [left]*13), 2: (29, [right]*13), 1: (30, [mm]*9)},
                                         buttons=[2], motor_types=types(cls.profile))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), expected)
            self.assertIn(("stop", 0, 13, 0), events)

        edge_check = snippet(cls, ["if r.at_edge(70):", '    r.show("Edge")'])
        for left, right, expected in ((69, 69, False), (70, 20, True), (20, 70, True)):
            with self.subTest(left=left, right=right):
                events, status, _ = simulate(edge_check, inputs={4: (29, [left]), 2: (29, [right])})
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(("show", "Edge", 0) in events, expected)

    def test_stop_on_a_new_edge(self):
        cls = robot_for("triple-torque")
        lesson = snippet(cls, ["r.mission()"])
        for port in (1, 3):
            inputs = {1: (29, [5]*9), 3: (29, [5]*9), 4: (30, [200, 190, 180])}
            inputs[port] = (29, [5, 5, 60, 25, 25, 25])
            events, status, _ = simulate(lesson, inputs=inputs, buttons=[2])
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(6, 15, 60)] * 2 + [(6, -12, 84)] * 3)
            self.assertIn(("stop", 0, 7, 0), events)
        events, _, _ = simulate(snippet(cls, ["r.quarter_wheel()"]))
        self.assertEqual(moves(events), [(6, 15, 270)])

    def test_errors_abort_before_motion(self):
        cls = robot_for("triple-torque")
        lesson = snippet(cls, ["r.mission()"])
        for bad in ("1", "3", "4", "B", "C"):
            inputs = {1: (29, [20]), 3: (29, [30]), 4: (30, [180])}
            motors = types(cls.profile)
            if bad.isdigit():
                inputs[int(bad)] = (126, [])
            else:
                motors["ABCD".index(bad)] = 126
            events, status, _ = simulate(lesson, inputs=inputs, motor_types=motors, buttons=[2])
            self.assertNotEqual(status[-1], Result.DONE)
            self.assertFalse(moves(events))
            self.assertIn(("stop", 0, 7, 0), events)
