"""COR3 build and exercise. All input and encoder readings are simulated."""

from unittest import TestCase

from ev3libs.testing import simulate
from ev3lessons import COR3_WIRING, Cor3Wiring
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet


class Cor3Tests(TestCase):
    def cycle(self, layout=COR3_WIRING, *, buttons=(2,), contact=(0, 0), motor_types=None, **hardware):
        cls = robot_for("cor3", ports=layout.ports())
        self.assertEqual(cls.profile.wiring, layout.devices())
        lesson = snippet(cls, ["r.mission()"])
        inputs = {layout.bumper: (16, contact), layout.floor_sensor: (29, (42,))}
        types = {"ABCD".index(layout.tool_motor): 8, **(motor_types or {})}
        events, status, data = simulate(lesson, inputs=inputs, buttons=buttons,
                                        motor_types=types, **hardware)
        self.assertIn(("stop", 0, lesson.motor_mask, 0), events)
        return moves(events), Result(status[-1]), data

    def test_default_and_alternate_loom(self):
        for layout, pair, tool in (
                (COR3_WIRING, 6, 1),
                (Cor3Wiring(left_motor="C", right_motor="D", tool_motor="B",
                            bumper=3, floor_sensor=2), 12, 2)):
            motion, result, data = self.cycle(layout)
            self.assertEqual(result, Result.DONE)
            self.assertEqual(data.rows[0][1], 42)
            self.assertEqual(motion, [(pair, 15, 30), (tool, 10, 15),
                                      (tool, -10, 15), (pair, -15, 30)])
            for port, wrong in ((layout.tool_motor, 7), (layout.left_motor, 8), (layout.right_motor, 8)):
                motion, result, _ = self.cycle(layout, motor_types={"ABCD".index(port): wrong})
                self.assertEqual(result, Result.NO_MOTOR)
                self.assertFalse(motion)

    def test_reversed_drive_reverses_wheels_only(self):
        cls = robot_for("cor3", gear_ratio=-1)
        for method in ("test_cycle", "mission"):
            lesson = snippet(cls, [f"r.{method}()"])
            events, status, _ = simulate(lesson, buttons=(2,), motor_types={0: 8},
                                         inputs={1: (16, (0, 0)), 4: (29, (42,))})
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(6, -15, 30), (1, 10, 15),
                                             (1, -10, 15), (6, 15, 30)])

    def test_start_and_bumper_interlocks(self):
        self.assertFalse(self.cycle(buttons=(0,))[0])
        self.assertFalse(self.cycle(contact=(100,))[0])
        self.assertEqual(self.cycle(contact=(0, 100))[0], [(6, 15, 30)])

    def test_unplugged_stalled_and_disconnected(self):
        model = PROFILES["cor3"]
        types = {"A": 8, "B": 7, "C": 7, "1": 16, "4": 29}
        self.assertFalse(model.mismatches(types))
        for socket in types:
            self.assertTrue(model.mismatches({**types, socket: 126}))
        self.assertTrue(model.mismatches({**types, "A": 7}))
        for index in (0, 1, 2):
            motion, result, _ = self.cycle(motor_types={index: 126})
            self.assertEqual(result, Result.NO_MOTOR)
            self.assertFalse(motion)
        for params, fault in [
            (dict(counts=lambda index, ms: ms if index else 0), Result.NO_ROTATION),
            (dict(lost=16), Result.LOST_MOTOR),
        ]:
            motion, result, _ = self.cycle(**params)
            self.assertEqual(result, fault)
            self.assertFalse(any(speed < 0 for _, speed, _ in motion))

    def test_rejects_unsafe_assignments_and_travel(self):
        for settings in [dict(tool_motor="B"), dict(left_motor=None), dict(floor_sensor=1),
                         dict(bumper=None), dict(bumper=True), dict(floor_sensor=5)]:
            with self.assertRaises(ValueError):
                Cor3Wiring(**settings)
        for travel in [-1, 0, 16, True, 1.5]:
            with self.assertRaises(ValueError):
                robot_for("cor3")().attachment(travel)

    def test_all_passive_tools_use_one_output_and_the_same_limit(self):
        cls = robot_for("cor3")
        for degrees in (1, 5, 15):
            lesson = snippet(cls, [f"r.attachment({degrees})"])
            events, status, _ = simulate(lesson, motor_types={0: 8})
            self.assertEqual(lesson.motor_mask, 1)
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(moves(events), [(1, 10, degrees), (1, -10, degrees)])
