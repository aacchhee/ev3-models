"""Exercise 45544 roles, direction, interlocks and missing accessories offline."""

import unittest
from itertools import product

from ev3libs.testing import simulate
from examples import classroom, core
from examples.encoder_samples import encoder_counts, lift_travel, sorter_travel
from models import ColorSorter, DrivingBase, GyroBoy, KINDS, robot_for
from outcomes import Result
from robot import POLL_MS
from tests.test_models import moves
from tests.test_profiles import snippet, types


class Education(unittest.TestCase):
    def test_educator_configurations(self):
        for touch, gyro, color, distance in product((None, 1), (None, 2), (None, 3), (None, 4)):
            layout = dict(touch=touch, gyro=gyro, color=color, ultrasonic=distance, lift=None)
            base = robot_for("driving-base", roles=layout)
            self.assertNotIn("lift", base.api())
            self.assertNotIn("lift_on_contact", base.api())
            self.assertEqual(set(base.sensor_roles), {k for k, v in layout.items() if v})
            self.assertEqual(base.profile.mismatches({"B": 7, "C": 7}), [])
            self.assertEqual(base().geometry.wheel_diameter, .056)
            self.assertEqual(base().geometry.track_width, .120)
            with self.assertRaises(ValueError):
                base().lift()
            run = snippet(base, ["r.drive_straight(0.1)", "r.drive_turn(90)"])
            events, status, _ = simulate(run, motor_types=types(base.profile))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(6, 25, 205), (6, 25, 193)])

    def test_front_sensor_programs_exclude_lift_motion(self):
        for cls in (DrivingBase, robot_for("driving-base"),
                    robot_for("driving-base", ports={"A": "D", "4": 3, "3": 4})):
            for sample in ("value = r.distance_mm()", "value = r.pressed()",
                           "value = r.color()", "r.wait_for_touch()"):
                for commands in ([sample, "r.lift()"], ["r.lift()", sample]):
                    with self.assertRaisesRegex(ValueError, "front sensors"):
                        snippet(cls, commands)
            for encoder in ('a = r.motor_angle("A")', 'r.reset_motor_angle("A")'):
                with self.assertRaisesRegex(ValueError, "front sensors"):
                    snippet(cls, ["value = r.distance_mm()", encoder])
            snippet(cls, ["value = r.gyro_rate()", "r.lift()"]).compile()
        run = classroom.ultrasonic()
        self.assertEqual(run.motor_mask, 6)
        events, status, _ = simulate(run, inputs={4: (30, [80, 35])})
        self.assertEqual(status[-1], Result.DONE)
        self.assertIn(("show", "Block detected", 0), events)

    def test_named_attachments(self):
        self.assertEqual(robot_for("driving-base", roles={}).profile.wiring, {"B":"large", "C":"large"})
        for device, socket in (("touch", 1), ("color", 3), ("ultrasonic", 4)):
            with self.assertRaisesRegex(ValueError, "front sensors"):
                robot_for("driving-base", roles={"lift":"A", device:socket})

    def test_lift_and_reversed_port_order(self):
        for gyro in (None, 3):
            layout = dict(left="D", right="A", lift="C", gyro=gyro, touch=None,
                          ultrasonic=None, color=None)
            base = robot_for("driving-base", roles=layout)
            self.assertIn("lift", base.api())
            self.assertNotIn("lift_on_contact", base.api())
            for degrees in (0, True, -46, -45, -1, 46, 12.5):
                with self.assertRaises(ValueError):
                    base().lift(degrees)
            run = snippet(base, ["r.drive_turn(90)", "r.lift(45)"])
            events, status, _ = simulate(run, motor_types=types(base.profile), counts=encoder_counts(
                lift_travel(45, port="C", delay_ms=POLL_MS)))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(9, 25, 193), (4, 15, 45), (4, -15, 45)])
            self.assertEqual([e[4] for e in events if e[0] == "step_sync"], [200])

    def test_lift_strokes_always_return_to_level(self):
        base = robot_for("driving-base", roles={"lift": "A"})
        for degrees in (-45, -25, -1, 0, 46):
            with self.assertRaises(ValueError):
                snippet(base, [f"r.lift({degrees})"])
        run = snippet(base, ["r.lift(30)", "r.lift(1)", "r.lift_cycle()",
                             'end = r.motor_angle("A")', "r.log(end)"])
        feedback = encoder_counts(((0, "A", 1200), *lift_travel(30, 1, 45)))
        events, status, data = simulate(run, motor_types=types(base.profile), counts=feedback)
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(1, s, d) for d in (30, 1, 45) for s in (15, -15)])
        self.assertEqual(data.rows[0][-1], 1200)

    def test_lift_detects_short_reversed_or_drifting_strokes(self):
        cls = robot_for("driving-base", roles={"lift": "D"})
        run = snippet(cls, ["r.lift(45)", 'r.show("Complete")'])
        pause_end = POLL_MS + 300
        for name, samples, result, count in (
            ("stalled", ((0, "D", 0),), Result.NO_ROTATION, 1),
            ("short rise", ((POLL_MS, "D", 5),), Result.TARGET, 1),
            ("reversed rise", ((POLL_MS, "D", -45),), Result.TARGET, 1),
            ("drift before lowering", ((POLL_MS, "D", 45), (pause_end, "D", -1)), Result.TARGET, 1),
            ("short descent", ((POLL_MS, "D", 45), (pause_end + POLL_MS, "D", -5)), Result.TARGET, 2),
        ):
            with self.subTest(name=name):
                events, status, _ = simulate(run, motor_types=types(cls.profile),
                                             counts=encoder_counts(samples))
                self.assertEqual(status[-1], result)
                self.assertEqual(moves(events), [(8, 15, 45), (8, -15, 45)][:count])
                self.assertIn(("stop", 0, 8, 0), events)
                self.assertNotIn(("show", "Complete", 0), events)

    def test_sorter_direction_check(self):
        """The two short trials in steps 241 and 242 of the Color Sorter guide."""
        cls = robot_for("color-sorter")
        for lines, ports, expected in (
            (['r.motor("D", degrees=36, speed=10)'], {"D": (7,)}, [(8, 10, 36)]),
            (['r.motor("A", degrees=10, speed=10)', "r.wait(2)", 'r.motor("A", degrees=10, speed=-10)'],
             {"A": (8,)}, [(1, 10, 10), (1, -10, 10)]),
        ):
            with self.subTest(ports=ports):
                run = snippet(cls, lines)
                self.assertEqual(run.compile_with_ports()[1].devices, ports)
                events, status, _ = simulate(run, motor_types=types(cls.profile))
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(moves(events), expected)

    def test_encoder_instructions_use_the_connected_motor(self):
        for cls, cmd, ports in (
            (robot_for("driving-base", roles={"lift": "D"}), "r.lift()", "D"),
            (robot_for("color-sorter", roles={"feeder": "B", "conveyor": "C"}), "r.sort_bin(2)", "CB"),
        ):
            steps = snippet(cls, [cmd]).steps()
            notes = [line.split(" motor ")[1] for line in steps
                     if "Remember motor " in line or "Check motor " in line]
            self.assertEqual([text[0] for text in notes if text.endswith(" angle")], list(ports))
            for task in ("range", "travel"):
                self.assertEqual({text[0] for text in notes if text.endswith(task)}, set(ports))

    def test_encoder_range_before_any_motion(self):
        lift = robot_for("driving-base", roles={"lift": "D"})
        sorter = robot_for("color-sorter", roles=dict(feeder="B", conveyor="C", index=4))
        for cls, cmd, port, reach in ((lift, "r.lift()", "D", 45),
                                      (sorter, "r.sort_bin(4)", "C", 450),
                                      (sorter, "r.sort_bin(4)", "B", 180)):
            with self.subTest(port=port):
                feedback = encoder_counts(((0, port, 32768 - reach),))
                events, status, _ = simulate(snippet(cls, [cmd]), counts=feedback,
                                             motor_types=types(cls.profile), inputs={4: (16, [100])})
                self.assertEqual(status[-1], Result.MATH)
                self.assertEqual(moves(events), [])

    def test_compiled_ports_require_the_fitted_motor_sizes(self):
        base = robot_for("driving-base", roles={"left": "A", "right": "D"})
        lesson = snippet(base, ["r.drive_turn(90)"])
        self.assertEqual(lesson.compile_with_ports()[1].devices, {"A": (7,), "D": (7,)})
        with self.assertRaises(ValueError):
            snippet(robot_for("driving-base"), ['r.home_motor("A", speed=-10)'])
        self.assertNotIn("home_motor", robot_for("driving-base").api())
        cls = robot_for("color-sorter", roles={"feeder": "D", "conveyor": "A", "index": 4})
        program = snippet(cls, ["r.sort_bin(2)"])
        image, ports = program.compile_with_ports()
        self.assertEqual(image, program.compile())
        self.assertEqual(ports.devices["D"], (8,))
        self.assertEqual(ports.devices["A"], (7,))
        self.assertIsNotNone(ports.mismatch({"D": 7, "A": 8, "4": 16}))
        self.assertIsNone(ports.mismatch({"D": 8, "A": 7, "4": 16}))

    def test_sorter_device_types_and_return(self):
        cls = robot_for("color-sorter", roles=dict(feeder="B", conveyor="C", index=4, color=2))
        self.assertEqual(cls.profile.wiring, {"B": "medium", "C": "large", "4": "touch", "2": "color"})
        self.assertEqual(len(cls.profile.mismatches({"B": 7, "C": 8, "2": 29, "4": 16})), 2)
        for number in (-1, 0, 5, True, 1.0, "2", None):
            with self.assertRaises(ValueError):
                cls().sort_bin(number)
        for shade, position in enumerate((18, 162, 306, 450), 2):
            events, status, _ = simulate(snippet(cls, ["r.mission()"]), buttons=[0, 2],
                                         inputs={4: (16, [100]*2 + [0]*(3 + position//18) + [100]), 2: (29, [shade])},
                                         motor_types=types(cls.profile), counts=encoder_counts(
                                             sorter_travel(position, feeder="B", conveyor="C")))
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(4, 20, position), (2, 20, 180),
                                             (2, -20, 180)] +
                             [(4, -10, 18)] * (position//18 - 1) + [(4, -10, 6)] * 3)
            self.assertIn(("show", "Home. Check cup", 0, shade - 1), events)

    def test_sorter_contact_fault_stops_the_run(self):
        cls = robot_for("color-sorter", roles=dict(feeder="B", conveyor="C", index=4, color=2))
        run = snippet(cls, ["r.sort_bin(2)", "r.sort_bin(1)"])
        feedback = encoder_counts(sorter_travel(162, feeder="B", conveyor="C", delay_ms=0))
        for samples, count in (([0], 0), ([100, 100], 1), ([100, 0, 100], 3),
                               ([100, 0, 0, 100], 4), ([100, 0, 0, 0, 100], 5),
                               ([100] + [0]*13, 14)):
            events, status, _ = simulate(run, inputs={4: (16, samples)},
                                         motor_types=types(cls.profile), counts=feedback)
            self.assertEqual(status[-1], Result.TARGET)
            self.assertEqual(len(moves(events)), count)
            self.assertIn(("stop", 0, 6, 0), events)

    def test_sorter_rejects_short_travel_before_the_next_stroke(self):
        cls = robot_for("color-sorter", roles=dict(feeder="B", conveyor="C", index=4, color=2))
        run = snippet(cls, ["r.sort_bin(2)", 'r.show("Complete")'])
        nominal = sorter_travel(162, feeder="B", conveyor="C", delay_ms=0)
        motions = [(4, 20, 162), (2, 20, 180), (2, -20, 180)]
        motions += [(4, -10, 18)] * 8 + [(4, -10, 6)] * 3
        for index, degrees in ((0, 1), (0, -162), (1, 1), (2, -1), (3, -1), (13, -1), (0, 159), (3, -15)):
            with self.subTest(stroke=index, degrees=degrees):
                samples = list(nominal)
                elapsed, port, _ = samples[index]
                samples[index] = elapsed, port, degrees
                events, status, _ = simulate(run, inputs={4: (16, [100] + [0]*12 + [100])},
                                             motor_types=types(cls.profile), counts=encoder_counts(samples))
                self.assertEqual(status[-1], Result.TARGET)
                self.assertEqual(moves(events), motions[:index + 1])
                self.assertIn(("stop", 0, 6, 0), events)
                self.assertNotIn(("show", "Complete", 0), events)

    def test_sorter_absolute_error_window(self):
        cls = robot_for("color-sorter")
        run = snippet(cls, ["r.sort_bin(4)"])
        nominal = sorter_travel(450, delay_ms=0)
        for index, error in product((0, 1, 2, 3, 13, 29), (0, -1, 1, -2, 2, -3, 3, -6, 6)):
            with self.subTest(index=index, error=error):
                samples = list(nominal)
                elapsed, port, degrees = samples[index]
                samples[index] = elapsed, port, degrees + error
                events, status, _ = simulate(run, inputs={1: (16, [100] + [0]*28 + [100])},
                                             motor_types=types(cls.profile), counts=encoder_counts(samples))
                expected = Result.DONE if abs(error) <= 2 else Result.TARGET
                if degrees + error == 0:
                    expected = Result.NO_ROTATION
                self.assertEqual(status[-1], expected)
                self.assertEqual(len(moves(events)), 30 if abs(error) <= 2 else index + 1)
        # Three consecutive short return steps must not reset the reference.
        drift = [(t, port, angle + (angle < 0 and port == "D")) for t, port, angle in nominal]
        events, status, _ = simulate(run, inputs={1: (16, [100] + [0]*28 + [100])},
                                     motor_types=types(cls.profile), counts=encoder_counts(drift))
        self.assertEqual(status[-1], Result.TARGET)
        self.assertEqual(len(moves(events)), 6)

    def test_sorter_rechecks_carriage_after_the_feeder_cycles(self):
        cls = robot_for("color-sorter", roles=dict(feeder="B", conveyor="C", index=4, color=2))
        run = snippet(cls, ["r.sort_bin(2)"])
        samples = (*sorter_travel(162, feeder="B", conveyor="C", delay_ms=0), (3 * POLL_MS, "C", -3))
        events, status, _ = simulate(run, inputs={4: (16, [100] + [0]*12 + [100])},
                                     motor_types=types(cls.profile), counts=encoder_counts(samples))
        self.assertEqual(status[-1], Result.TARGET)
        self.assertEqual(moves(events), [(4, 20, 162), (2, 20, 180), (2, -20, 180)])
        self.assertIn(("stop", 0, 6, 0), events)

    def test_sorter_invalid_read_exhausts_retries_without_motion(self):
        for shade in (-1, 8, 255):
            events, status, _ = simulate(core.color_sorter(), buttons=[2],
                                         inputs={1: (16, [100]), 3: (29, [shade] * 100)})
            self.assertEqual(status[-1], Result.INVALID_SAMPLE)
            self.assertEqual(moves(events), [])

    def test_sorter_requires_load_and_clearance(self):
        for buttons, switch in (([2], [100]), ([0, 0], [100]), ([0, 2], [100, 0])):
            events, _, _ = simulate(core.color_sorter(), inputs={1:(16, switch), 3:(29,[4])},
                                     buttons=buttons, motor_types={0:8,3:7})
            self.assertEqual(moves(events), [])
            if not buttons[0]:
                self.assertIn(("wait", 8000), events)

    def test_raw_and_configured_gyro_waits(self):
        for cls, contact, colour in ((GyroBoy, 3, 1),
                                     (robot_for("gyro-boy", roles={"support":1, "color":3}), 1, 3)):
            for line, port in (("r.wait_for_touch()", contact),
                               ("r.wait_for_reflection(below=30)", colour)):
                self.assertEqual(set(snippet(cls, [line]).compile_with_ports()[1].devices),
                                 {str(port)})

    def test_hardware_interlocks(self):
        self.assertNotIn("home_motor", robot_for("color-sorter").api())
        for cls in (ColorSorter, robot_for("color-sorter")):
            with self.assertRaises(ValueError):
                snippet(cls, ['r.home_motor("D", speed=-20)'])
        self.assertNotIn("lift_on_contact", robot_for("driving-base").api())
        self.assertNotIn("lift_cycle", robot_for("driving-base", roles={}).api())
        cls = robot_for("driving-base", roles={"lift": "D"})
        events, _, _ = simulate(snippet(cls, ["r.lift_cycle()"]), motor_types=types(cls.profile),
                                 counts=encoder_counts(lift_travel(45, port="D")))
        self.assertEqual(moves(events), [(8, 15, 45), (8, -15, 45)])

    def test_passive_lesson_cannot_brake_unassigned_motors(self):
        for cls in (GyroBoy, robot_for("gyro-boy")):
            with self.assertRaises(ValueError):
                snippet(cls, ["r.stop_all()"])

    def test_tipping_threshold(self):
        cls = robot_for("gyro-boy", roles={"gyro": 3, "support": 2})
        for threshold in (-1, 32768, 2.5):
            with self.assertRaises(ValueError):
                snippet(cls, [f"value = r.tipping({threshold})"])
        for rate in (-16, -15, 0, 15, 16):
            run = snippet(cls, ["value = r.tipping(15)", "r.log(value)"])
            _, _, data = simulate(run, inputs={3: (32, [rate])})
            self.assertEqual(data.rows[0][-1], abs(rate) > 15)

    def test_passive_stand_contact(self):
        cls = robot_for("gyro-boy", roles=dict(left="B", right="C", arms="A",
                                               gyro=4, color=2, support=1, ultrasonic=3))
        self.assertEqual(cls.profile.wiring, {"A": "medium", "B": "large", "C": "large",
                                              "1": "touch", "2": "color", "3": "ultrasonic", "4": "gyro"})
        run = snippet(cls, ["on_stand = r.pressed()", "r.log(on_stand)"])
        events, _, data = simulate(run, inputs={1: (16, [100])})
        self.assertTrue(data.rows[0][-1])
        self.assertEqual((run.motor_mask, core.gyro_boy().motor_mask, moves(events)), (0, 0, []))

    def test_role_errors_and_disconnected_devices(self):
        for name in ("gyro-boy", "color-sorter", "driving-base"):
            cls = robot_for(name)
            devices = {port: KINDS[kind][0] for port, kind in cls.profile.wiring.items()}
            for role, port in cls.roles.items():
                with self.subTest(name=name, role=role):
                    if str(port) not in cls.profile.optional:
                        with self.assertRaises(ValueError):
                            robot_for(name, roles={role: None})
                        self.assertTrue(cls.profile.mismatches({**devices, str(port): 126}))
                    with self.assertRaises(ValueError):
                        robot_for(name, roles={role: "C" if type(port) is int else 2})
            with self.assertRaises(ValueError):
                robot_for(name, roles={"unknown": 3})
            with self.assertRaises(ValueError):
                robot_for(name, roles={}, ports={})
            with self.assertRaises(ValueError):
                robot_for(name, roles={"color": 2, "gyro": 2} if name != "color-sorter" else {"color": 1})
