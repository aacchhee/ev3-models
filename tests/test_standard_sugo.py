"""Simulated Standard chassis, independently of the author's A/D version."""

from unittest import TestCase

from studio.guides.catalogue import catalogue

from ev3libs.testing import simulate
from ev3lessons import SumoWiring
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet, types


class Standard(TestCase):
    name = "simple-sugo-standard"

    def test_suggested_roles(self):
        entry = next(row for row in catalogue() if row["id"] == "simple-sugo-standard")
        profile = entry["profiles"][0]
        self.assertEqual(profile["roles"], {
            "3": "wireColourLeft",
            "1": "wireColourRight",
            "D": "wireFlagCable",
        })

    def test_base_needs_no_accessory_selection(self):
        for ports in (None, {}, {"B": "B"}, {3: 1, "C": "D"}):
            with self.subTest(ports=ports):
                cls = robot_for(self.name, ports=ports)
                self.assertEqual(set(cls.connections), {"B", "C", "3", "4"})
                self.assertNotIn("move_flag", cls.api())
                self.assertNotIn("right_border_light", cls.api())
                self.assertEqual(cls.profile.optional, "")
                sensor = int(cls.connections["3"])
                lesson = snippet(cls, ["r.mission()"])
                events, status, _ = simulate(lesson, inputs={sensor: (29, [70])},
                                             motor_types=types(cls.profile))
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), [(10 if sensor == 1 else 6, -15, 60)])
        self.assertEqual(set(robot_for(self.name).connections), {"B", "C", "3", "4"})
        self.assertNotIn("D", robot_for(self.name, ports={1: 1}).connections)
        self.assertNotIn("1", robot_for(self.name, ports={"D": "D"}).connections)
        with self.assertRaises(ValueError):
            robot_for(self.name, ports={1: 1, 3: 1})

    def test_reflection_threshold(self):
        cls = robot_for("simple-sugo-standard")
        for level in (-1, 101):
            with self.assertRaisesRegex(ValueError, "reflection threshold"):
                snippet(cls, [f"edge = r.at_edge({level})"])

    def test_base_and_all_accessory_combinations(self):
        profile = PROFILES[self.name]
        self.assertEqual(profile.wiring, {"B": "large", "C": "large", "3": "color",
                                          "4": "ultrasonic", "D": "medium", "1": "color"})
        required = {"B": 7, "C": 7, "3": 29, "4": 30}
        self.assertFalse(profile.mismatches(required))
        for p in required:
            self.assertTrue(profile.mismatches({**required, p: 126}))
        for bad in ({"1": 32}, {"D": 7}):
            self.assertTrue(profile.mismatches({**required, **bad}))
        for flag in (False, True):
            for dual in (False, True):
                cls = robot_for(self.name, ports={1: 1 if dual else None, "D": "D" if flag else None})
                self.assertEqual("move_flag" in cls.api(), flag)
                self.assertEqual("zero_flag" in cls.api(), flag)
                self.assertEqual(cls.sensor_roles["color"], (3, 1) if dual else (3,))
                mission = snippet(cls, ["r.mission()"])
                edge_check = snippet(cls, ["if r.at_edge(60):", "    r.retreat()"])
                for bright in (0, 1, 3):
                    inputs = {p: (29, [60 if bright == p else 30]) for p in cls.sensor_roles["color"]}
                    for lesson in (mission, edge_check):
                        events, status, _ = simulate(lesson, inputs=inputs)
                        self.assertEqual(status[-1], Result.DONE)
                        self.assertEqual(moves(events), [(6, -15, 60)] if bright in inputs else [])
        self.assertEqual(PROFILES["simple-sugo"].wiring,
                         {"A": "large", "D": "large", "1": "color", "4": "color"})

    def test_border_ports_cannot_be_overridden_in_lessons(self):
        for ports, mission, edge_check in (
            ({1: 1}, "r.mission(left_edge=3, right_edge=3)", "r.at_edge(left=3, right=3)"),
            ({1: None}, "r.mission(edge=3)", "r.at_edge(edge=3)"),
        ):
            cls = robot_for(self.name, ports=ports)
            for line in (mission, f"edge = {edge_check}"):
                with self.subTest(line=line), self.assertRaisesRegex(ValueError, "unexpected keyword"):
                    snippet(cls, [line])

    def test_remap_and_flag_direction(self):
        cls = robot_for(self.name, wiring=SumoWiring(left_motor="D", right_motor="A",
                        edge_sensor=2, second_edge=4, ultrasonic=1, flag_motor="C"))
        self._check_flag_sequence(cls, 4)
        events, status, _ = simulate(snippet(cls, ["r.move(degrees=45, speed=25)", "r.mission()"]),
                                     motor_types=types(cls.profile), inputs={2: (29, [5]), 4: (29, [80])})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(9, 25, 45), (9, -15, 60)])
        remapped = robot_for(self.name, ports={3: 2, 1: 3})
        edge_check = snippet(remapped, ["if r.at_edge(70):", "    r.retreat()"])
        events, status, _ = simulate(edge_check, inputs={2: (29, [20]), 3: (29, [70])})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(6, -15, 60)])
        with self.assertRaises(ValueError):
            robot_for(self.name, wiring=SumoWiring(left_motor="A", right_motor="B", edge_sensor=1))
        for ports in ({"B": "C"}, {3: 4}, {4: None}, {"D": 1}, {3: "C"}):
            with self.assertRaises(ValueError):
                robot_for(self.name, ports=ports)

    def test_flag_sequence_rezeros_at_each_run(self):
        self._check_flag_sequence(robot_for(self.name, ports={"D": "D"}), 8)
        self._check_flag_sequence(robot_for(self.name, ports={"D": "A"}), 1)

    def test_flag_can_cross_full_range_from_rear_limit(self):
        cls = robot_for(self.name, ports={"D": "D"})
        lesson = snippet(cls, ["r.zero_flag()", "r.move_flag(-80)", "r.move_flag(110)"])
        positions = {0: 0, 20: -80, 40: 30}
        events, status, _ = simulate(lesson, motor_types=types(cls.profile),
                                     counts=lambda index, ms: positions[ms])
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(8, -15, 80), (8, 15, 110)])

    def _check_flag_sequence(self, cls, mask):
        source = ["r.zero_flag()", "r.move_flag(-80)", "r.move_flag(80)",
                  "r.move_flag(30)", "r.move_flag(-30)"]
        positions = {0: 0, 20: -80, 40: 0, 60: 30, 80: 0}
        lesson = snippet(cls, source)
        for offset in (15200, -100000):
            with self.subTest(offset=offset, mask=mask):
                events, status, _ = simulate(lesson, motor_types=types(cls.profile),
                                             counts=lambda index, ms: offset + positions[ms])
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), [(mask, -15, 80), (mask, 15, 80),
                                                 (mask, 15, 30), (mask, -15, 30)])

    def test_flag_refuses_cumulative_excursions_in_compiled_control_flow(self):
        cls = robot_for(self.name, ports={"D": "D"})
        for source, positions, expected in (
            (["r.move_flag(80)"], {0: 0}, []),
            (["r.move_flag(-81)"], {0: 0}, []),
            (["for _ in range(3):", "    r.move_flag(15)"],
             {0: 0, 20: 15, 40: 30}, [(8, 15, 15)] * 2),
            (["for _ in range(3):", "    r.move_flag(-40)"],
             {0: 0, 20: -40, 40: -80}, [(8, -15, 40)] * 2),
            (["if r.button(2):", "    r.move_flag(25)", "r.move_flag(10)"],
             {0: 0, 20: 25}, [(8, 15, 25)]),
            (["r.wait(0.1)", "r.move_flag(-30)"], {0: 0, 100: 31}, []),
            (["r.move_flag(30)", "r.move_flag(-30)"], {0: 0, 20: 31}, [(8, 15, 30)]),
        ):
            with self.subTest(source=source):
                lesson = snippet(cls, ["r.zero_flag()", *source, 'r.show("Complete")'])
                events, status, _ = simulate(lesson, motor_types=types(cls.profile), buttons=[2],
                                             counts=lambda index, ms: 800 + positions[ms])
                self.assertEqual(status[-1], Result.TARGET)
                self.assertEqual(moves(events), expected)
                self.assertIn(("stop", 0, 8, 0), events)
                self.assertNotIn(("show", "Complete", 0), events)

    def test_flag_requires_explicit_first_reference_and_guarded_motion(self):
        cls = robot_for(self.name, ports={"D": "D"})
        for source in (
            ["r.move_flag()"],
            ["r.wait(0.1)", "r.zero_flag()"],
            ["if r.button(2):", "    r.zero_flag()", "r.move_flag()"],
            ["r.zero_flag()", "r.zero_flag()"],
            ["r.zero_flag()", "r.move_flag(111)"],
            ['r.reset_motor_angle("D")', "r.move_flag()"],
            ["r.zero_flag()", 'r.reset_motor_angle("D")'],
            ["r.zero_flag()", 'r.motor("D", degrees=80)'],
            ["r.zero_flag()", 'r.motor_to("D", 80)'],
            ["r.zero_flag()", 'r.motors("B", "D", seconds=0.2, first_speed=10, second_speed=10)'],
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                snippet(cls, source)
        unset = cls()
        with self.assertRaisesRegex(ValueError, "zero_flag"):
            unset.move_flag()
        self.assertEqual(unset.motor_mask, 0)
        unset.zero_flag()
        with self.assertRaisesRegex(ValueError, "move_flag"):
            unset.motor_to("D", 80)
        unset.move_flag(15)
        self.assertEqual(simulate(unset, motor_types=types(cls.profile))[1][-1], Result.DONE)
        lesson = snippet(cls, ["r.zero_flag()", "r.move_flag(-80)"])
        events, status, _ = simulate(lesson, motor_types={3: 126})
        self.assertEqual(status[2:], [4, Result.NO_MOTOR])
        self.assertFalse(moves(events))

    def test_missing_hardware_stops(self):
        cls = robot_for(self.name, ports={1: 1})
        lesson = snippet(cls, ["r.mission()"])
        for inputs, missing, verdict in [({3: (29, [70]), 1: (126, [])}, {}, Result.NO_COLOR),
                                         ({3: (29, [70]), 1: (29, [0])}, {1: 126}, Result.NO_MOTOR)]:
            events, status, _ = simulate(lesson, inputs=inputs, motor_types=missing)
            self.assertEqual(status[-1], verdict)
            self.assertFalse(moves(events))
