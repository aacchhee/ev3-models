"""Offline checks for standard and community builds using the two EV3 sets."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import repeat
import unittest
from unittest.mock import patch

from examples import core
from examples.__main__ import main, replay
from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts, sorter_travel
from inspect_brick import snapshot
from models import ColorSorter, GyroBoy, KINDS, PROFILES, Puppy, RobotArmH25, STANDARD_MODELS, robot_for
from outcomes import Result
from robot import brick_lesson
from ev3libs.testing import simulate
from ev3libs.testing import INPUTS, INPUT_READS, MOTOR_READS, MOTORS, brick


def moves(events):
    return [(e[2], e[3], e[5]) for e in events if e[0] in ("sync", "step", "time", "step_sync")]


def simulate_arm(robot, *, motor_types=None, **hardware):
    hardware.setdefault("counts", encoder_counts(DEMOS["robot-arm"].encoder_travel))
    types = {0: 8, **(motor_types or {})}
    return simulate(robot, motor_types=types, **hardware)


class ModelProfiles(unittest.TestCase):
    def test_standard_sets(self):
        self.assertEqual({k for k, m in STANDARD_MODELS.items() if m.kit == 45544},
                         {"driving-base", "puppy", "color-sorter", "gyro-boy", "robot-arm"})
        self.assertEqual({k for k, m in STANDARD_MODELS.items() if m.kit == 31313},
                         {"gripp3r", "r3ptar", "track3r", "spik3r", "ev3rstorm"})

    def test_each_profile_uses_expected_class_and_declared_devices(self):
        for alias, model in PROFILES.items():
            with self.subTest(model=alias):
                demo = DEMOS[model.lesson]
                lesson = demo.lesson()
                self.assertIsInstance(lesson, model.robot)
                allowed = sum(1 << "ABCD".index(p) for p in model.wiring if p in "ABCD")
                self.assertEqual(lesson.motor_mask & ~allowed, 0)
                self.assertEqual(replay(alias).image, lesson.compile())
                for port, (kind, _) in (demo.inputs or {}).items():
                    self.assertIn(kind, KINDS[model.wiring[str(port)]])
                types = {p: KINDS[role][0] for p, role in model.wiring.items()}
                self.assertFalse(model.mismatches(types))
                for p in types:
                    self.assertTrue(model.mismatches({**types, p: 127}))
                    self.assertEqual(bool(model.mismatches({**types, p: 126})), p not in model.optional)

    @patch("ev3libs.transport.ev.FileSystem", side_effect=AssertionError("unexpected connection"))
    def test_set_cli_and_aliases_are_offline(self, connection):
        for name in ("sets", *PROFILES):
            with patch("sys.argv", ["examples", name]), redirect_stdout(StringIO()) as output:
                main()
            text = output.getvalue()
            self.assertIn("OFFLINE", text)
            if name == "sets":
                self.assertEqual(text.count("45544"), 5)
                self.assertEqual(text.count("31313"), 5)
            else:
                self.assertIn(PROFILES[name].name, text)
                self.assertIn(PROFILES[name].lesson, text)
        connection.assert_not_called()

    def test_inspector_uses_same_two_read_packets(self):
        device = brick(MOTORS, INPUTS)
        summary = snapshot(device, PROFILES["driving-base"])
        self.assertIn("2 expects gyro", summary)
        self.assertNotIn("1 expects touch", summary)  # NXT touch is compatible.
        self.assertNotIn("A expects", summary)  # No optional attachment.
        self.assertEqual([call.args[0] for call in device.send_direct_cmd.call_args_list],
                         [MOTOR_READS, INPUT_READS])
        devices = {"A": 7, "B": 8, "C": 7, "1": 16, "3": 29}
        self.assertEqual(PROFILES["robot-arm"].mismatches(devices), ["A expects medium", "B expects large"])

    def test_unsupported_pair_and_unbounded_travel_rejected(self):
        for robot in (ColorSorter(), GyroBoy(), RobotArmH25()):
            with self.assertRaises(ValueError):
                robot.drive(1)
        with self.assertRaises(ValueError):
            GyroBoy().motor("D", seconds=1)
        for method, value in ((RobotArmH25().elbow, 11), (RobotArmH25().elbow, -11),
                              (RobotArmH25().swivel, 31), (RobotArmH25().swivel, -31),
                              (ColorSorter().sort_bin, 0), (ColorSorter().sort_bin, 5)):
            with self.assertRaises(ValueError):
                method(value)

        @brick_lesson(robot=GyroBoy)
        def unsafe(r):
            r.drive(1)

        with self.assertRaises(ValueError):
            unsafe()


class Lessons(unittest.TestCase):
    def test_eight_color_ids_and_home_switch(self):
        for shade, position in enumerate((0, 0, 18, 162, 306, 450, 0, 0)):
            inputs = {1: (16, [100]*2 + [0]*(3 + position//18) + [100]), 3: (29, [shade])}
            events, status, data = simulate(core.color_sorter(), inputs=inputs, buttons=[0, 2],
                                            motor_types={0: 8, 3: 7},
                                            counts=encoder_counts(sorter_travel(position)))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(data.rows[0][2], shade)
            expected = [(8, 20, position), (1, 20, 180), (1, -20, 180)] + [(8, -10, 18)] * (position//18 - 1) + [(8, -10, 6)] * 3
            self.assertEqual(moves(events), expected if position else [])
        for home, key in ((0, 2), (100, 0)):
            events, _, _ = simulate(core.color_sorter(), inputs={1: (16, [home]), 3: (29, [5])},
                                    buttons=[0, key])
            self.assertFalse(moves(events))

    def test_belt_stall_cancels_feeder_and_releases_both(self):
        events, status, data = simulate(core.color_sorter(), inputs={1: (16, [100, 100, 100]), 3: (29, [4])},
                                         buttons=[0, 2], counts=lambda i, t: 0)
        self.assertEqual(status[2:], [4, Result.NO_ROTATION])
        self.assertEqual(moves(events), [(8, 20, 306)])
        self.assertIn(("stop", 0, 9, 0), events)
        self.assertFalse(data.complete)

    def test_arm_only_lowers_from_the_level_reference(self):
        cls = robot_for("robot-arm")

        @brick_lesson(robot=cls)
        def check_arm(r):
            r.lift_object(6)

        for light in (31, 32):
            events, _, _ = simulate_arm(check_arm(), inputs={1: (16, [100]), 3: (29, [light])})
            self.assertEqual(moves(events), [] if light < 32 else [
                (2, 10, 30), (1, 10, 35), (1, -10, 35), (2, -10, 30)])
        @brick_lesson(robot=cls)
        def stroke(r):
            r.empty_stroke()

        for port in (0, 1, 2):
            events, result, _ = simulate_arm(stroke(), motor_types={port: 126})
            self.assertEqual(result[-1], Result.NO_MOTOR)
            self.assertFalse(moves(events))
        for angle in (-1, 0, 11, True, 3.5):
            with self.assertRaises(ValueError):
                cls().empty_stroke(angle)

    def test_arm_requires_manual_pose_and_enter(self):
        for home, light, button in [(0, 60, 2), (100, 31, 2), (100, 60, 0), (100, 60, 4)]:
            events, _, _ = simulate_arm(core.robot_arm(),
                                        inputs={1: (16, [home]), 3: (29, [light])},
                                        buttons=[button])
            self.assertEqual(moves(events), [])
            self.assertIn(("stop", 0, 15, 1), events)

    def test_arm_checks_switch_and_moves_each_axis_in_the_verified_direction(self):
        run = replay("robot-arm")
        self.assertEqual(moves(run.events), [(4, -10, 30), (4, 10, 8), (4, 10, 8), (4, 10, 8), (4, 10, 6),
                                            (2, 10, 30), (1, 10, 35),
                                            (1, -10, 35), (2, -10, 30)])
        self.assertIn(("show", "Returned", 0), run.events)
        # Measured steps apply the brake at the target in the STEP command.
        self.assertEqual([e[-1] for e in run.events if e[0] == "step" and e[2] == 4], [1]*5)
        self.assertIn(("stop", 0, 15, 0), run.events)

    def test_arm_rechecks_the_base_after_the_unloaded_stroke(self):
        # It found home and still held contact just after braking C.
        # The switch then opened while the gripper and elbow were moving.
        events, _, _ = simulate_arm(core.robot_arm(), buttons=[2], inputs={
            1: (16, [100, 0, 0, 0, 0, 0, 100, 0]), 3: (29, [50, 50])})
        self.assertEqual(moves(events)[-1], (2, -10, 30))
        self.assertNotIn(("show", "Returned", 0), events)
        self.assertIn(("show", "Check arm home", 0), events)
        self.assertIn(("stop", 0, 15, 0), events)

    def test_arm_failed_switch_never_drives_past_the_index_or_powers_the_elbow(self):
        approach = [(4, -10, 30), (4, 10, 8), (4, 10, 8), (4, 10, 8), (4, 10, 6)]
        for touch, result, expected in (
            ([100, 100], Result.DONE, [(4, -10, 30)]),
            ((100, *([0] * 48)), Result.TARGET, approach),
            ([100, 0, 0, 100, 100], Result.TARGET, approach[:2]),
            ([100, 0, 0, 100, 0], Result.TARGET, approach[:2]),
        ):
            with self.subTest(result=result, touch=touch):
                events, status, _ = simulate_arm(core.robot_arm(), buttons=[2], inputs={
                    1: (16, touch), 3: (29, [50])})
                self.assertEqual(moves(events), expected)
                self.assertEqual(status[-1], result)
                self.assertNotIn(("show", "Returned", 0), events)
                self.assertIn(("stop", 0, 15, 0), events)
                if len(expected) == 1:
                    self.assertIn(("show", "Base switch stayed on", 0), events)

    def test_arm_missing_devices_abort_before_motion(self):
        for index, wrong in enumerate((7, 8, 8)):
            for found in (wrong, 126):
                events, status, _ = simulate_arm(core.robot_arm(), buttons=[2],
                                                 motor_types={index: found}, inputs={})
                self.assertEqual(status[2:], [index + 1, Result.NO_MOTOR])
                self.assertFalse(moves(events))
                self.assertIn(("stop", 0, 15, 0), events)
        for port, expected in ((1, Result.NO_TOUCH), (3, Result.NO_COLOR)):
            inputs = {1: (16, [100]), 3: (29, [50]), port: (126, [])}
            events, status, _ = simulate_arm(core.robot_arm(), buttons=[2], inputs=inputs)
            self.assertEqual(status[2:], [port, expected])
            self.assertFalse(moves(events))

    def test_arm_stalled_swivel_stops_without_seeking_or_moving_the_lift(self):
        events, status, _ = simulate_arm(core.robot_arm(), buttons=[2], counts=lambda port, ms: 0,
                                         inputs={1: (16, [100]), 3: (29, [50])})
        self.assertEqual(status[2:], [3, Result.NO_ROTATION])
        self.assertEqual(moves(events), [(4, -10, 30)])
        self.assertIn(("stop", 0, 15, 0), events)

    def test_arm_rejects_bad_swivel_feedback_but_still_needs_visual_elbow_checks(self):
        counts = encoder_counts(DEMOS["robot-arm"].encoder_travel)
        for reversed_port in range(3):
            with self.subTest(port="ABC"[reversed_port]):
                events, status, _ = simulate_arm(
                    core.robot_arm(), buttons=[2], inputs=DEMOS["robot-arm"].inputs,
                    counts=lambda port, ms: counts(port, ms) * (-1 if port == reversed_port else 1))
                if reversed_port == 2:
                    self.assertEqual(status[-1], Result.TARGET)
                    self.assertEqual(moves(events), [(4, -10, 30)])
                else:
                    self.assertEqual(status[-1], Result.DONE)
                    self.assertIn(("show", "Returned", 0), events)

    def test_arm_base_that_stays_on_the_switch_never_reaches_the_lift_or_grip(self):
        """A base turning the wrong way, or B and C swapped, leaves the switch pressed."""
        remapped = robot_for("robot-arm", ports={"A": "D", "B": "A", "C": "B", 1: 4, 3: 2})

        @brick_lesson(robot=remapped)
        def check(r):
            r.mission()

        for robot, types, ports, base in (
            (core.robot_arm(), {0: 8, 1: 7, 2: 7}, (1, 3), 4),
            (check(), {0: 7, 1: 7, 3: 8}, (4, 2), 2),
        ):
            for sign in (1, -1):
                with self.subTest(base=base, sign=sign):
                    events, _, _ = simulate(
                        robot, buttons=[2], motor_types=types,
                        inputs={ports[0]: (16, repeat(100)), ports[1]: (29, repeat(50))},
                        counts=lambda port, ms: sign * ms // 10)
                    self.assertEqual(moves(events), [(base, -10, 30)])
                    self.assertIn(("show", "Base switch stayed on", 0), events)
                    self.assertNotIn(("show", "Returned", 0), events)
                    self.assertIn(("stop", 0, 15, 0), events)

    def test_arm_checks_elbow_reference_after_its_return(self):
        events, _, _ = simulate_arm(core.robot_arm(), buttons=[2], inputs={
            1: (16, [100, 0, 0, 0, 0, 0, 100, 100]), 3: (29, [50, 15])})
        self.assertIn(("show", "Check elbow", 0), events)
        self.assertNotIn(("show", "Returned", 0), events)

    def test_arm_remap_keeps_roles_and_requires_all_five_connections(self):
        cls = robot_for("robot-arm", ports={"A": "D", "B": "A", "C": "B", 1: 4, 3: 2})
        self.assertFalse(cls.profile.mismatches({"D": 8, "A": 7, "B": 7, "4": 16, "2": 29}))
        self.assertEqual(cls.profile.mismatches({"D": 7, "A": 7, "B": 8, "4": 16, "2": 29}),
                         ["D expects medium", "B expects large"])

        @brick_lesson(robot=cls)
        def check(r):
            r.mission()

        events, status, _ = simulate(check(), buttons=[2], motor_types={0: 7, 1: 7, 3: 8},
                                     inputs={4: (16, [100, 0, 0, 0, 0, 0, 100, 100]), 2: (29, repeat(50))},
                                     counts=encoder_counts(DEMOS["robot-arm"].encoder_travel, cls.connections))
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(2, -10, 30), (2, 10, 8), (2, 10, 8), (2, 10, 8), (2, 10, 6),
                                         (1, 10, 30), (8, 10, 35), (8, -10, 35), (1, -10, 30)])
        events, status, _ = simulate(check(), buttons=[2], inputs={},
                                     motor_types={0: 7, 1: 8, 3: 7})
        self.assertEqual(status[2:], [4, Result.NO_MOTOR])
        self.assertFalse(moves(events))
        for ports in ({"A": "B"}, {1: 3}, {"C": 2}, {3: "D"}, {1: None}, {"A": None}):
            with self.subTest(ports=ports), self.assertRaises(ValueError):
                robot_for("robot-arm", ports=ports)

    def test_puppy_one_response_per_gesture(self):
        self.assertEqual(moves(replay("puppy").events),
                         [(9, -15, 25), (9, 15, 25), (4, 20, 360), (4, -20, 360)])
        robot = Puppy()
        robot.nod()
        self.assertEqual(robot.motor_mask, 4)
        self.assertFalse(moves(simulate(core.puppy(), inputs={1: (16, [0]*10), 4: (29, [0]*10)})[0]))

    def test_gyro_boy_remains_passive_on_obstacle_and_no_echo(self):
        run = replay("gyro-boy")
        self.assertEqual(core.gyro_boy().motor_mask, 0)
        self.assertFalse(any(e[0] in ("sync", "step_sync", "time", "step", "stop") for e in run.events))
        self.assertEqual(run.data.columns, ("elapsed_ms", "rate", "color", "mm", "key"))
        self.assertEqual([row[-1] for row in run.data.rows], [0, 5, 5, 7, 6, 8, 5, 8, 8, 0, 0, 0])

    def test_hammer_and_driving_base(self):
        self.assertEqual(moves(replay("hammer", keys=[9, 9, 0]).events), [(1, 15, 175), (1, -15, 175)])
        self.assertEqual([m[0] for m in moves(replay("driving-base").events)], [6, 6, 6])
