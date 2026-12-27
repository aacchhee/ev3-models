"""Compile the same decisions against several layouts without connecting a brick."""
from unittest import TestCase

from ev3lessons import SumoWiring
from ev3libs.testing import simulate
from models import robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet, types


class Wiring(TestCase):
    def test_named_layouts(self):
        for left, right, edge, distance, flag in [('B','C',3,4,'D'), ('D','A',1,2,'C')]:
            layout = SumoWiring(left_motor=left, right_motor=right, edge_sensor=edge,
                                ultrasonic=distance, flag_motor=flag)
            cls = robot_for("simple-sugo", wiring=layout)
            self.assertEqual(cls.profile.wiring, layout.devices())
            self.assertEqual(cls.profile.optional, flag)
            for brightness in (20, 80):
                lesson = snippet(cls, ["r.zero_flag()", "if r.at_edge():", "    r.retreat()",
                                       "elif r.distance_mm() < 200:", "    r.move_flag()"])
                events, status, _ = simulate(lesson, inputs={edge: (29,[brightness]), distance: (30,[120])},
                                             motor_types=types(cls.profile))
                self.assertEqual(status[-1], Result.DONE)
                mask = sum(1 << 'ABCD'.index(m) for m in (left+right if brightness == 80 else flag))
                self.assertEqual(moves(events), [(mask, -15, 60)] if brightness == 80 else [(mask, 15, 15)])
            events, status, _ = simulate(snippet(cls, ["r.mission()"]), inputs={edge: (29,[70])},
                                         motor_types=types(cls.profile))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(len(moves(events)), 1)

    def test_dual_and_optional_roles(self):
        cls = robot_for("simple-sugo", wiring=SumoWiring(left_motor='C', right_motor='A',
                        edge_sensor=4, second_edge=2))
        self.assertNotIn("move_flag", cls.api())
        self.assertNotIn("distance_mm", cls.api())
        for port in (4, 2):
            events, status, _ = simulate(snippet(cls, ["if r.at_edge():", "    r.retreat()"]),
                         inputs={p: (29, [80 if port == p else 20]) for p in (2, 4)},
                         motor_types=types(cls.profile))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(5,-15,60)])

    def test_collisions_and_wrong_ports(self):
        for override in (dict(edge_sensor=True), dict(ultrasonic=3), dict(second_edge=3),
                         dict(right_motor='B'), dict(flag_motor='C'), dict(edge_sensor=5)):
            with self.assertRaises(ValueError):
                SumoWiring(**(dict(left_motor='B',right_motor='C',edge_sensor=3) | override))

    def test_optional_devices_and_remapped_drive(self):
        cls = robot_for("enterprise", ports={"A":None,"B":"D","C":"B",1:None,2:None,3:1,4:None})
        self.assertEqual(cls.profile.wiring, {"D":"large", "B":"large", "1":"color"})
        self.assertEqual(cls.profile.optional, "1")
        self.assertNotIn("pressed", cls.api())
        with self.assertRaisesRegex(ValueError, "port B is assigned to both"):
            robot_for("enterprise", ports={"C":"B"})
        with self.assertRaises(ValueError):
            robot_for("enterprise", ports={"B":None})
