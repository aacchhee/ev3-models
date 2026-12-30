"""Robot Arm H25. Exercise the compiled FoamMove file without hardware."""

from itertools import repeat
from unittest import TestCase
from unittest.mock import Mock

import ev3_dc as ev

from ev3libs.testing import simulate
from examples import core
from examples.encoder_samples import encoder_counts
from examples.send_checked import PROJECT, transfer_checked
from models import robot_for
from outcomes import Result
from robot import brick_lesson


# The default tracer completes each STEP by its first poll. Allow the
# extra 100 ms settling delay between poses, including after each return.
HOME = (("C", 8), ("C", 8), ("C", 8), ("C", 6))
STROKES = (("C", -30), *HOME, ("B", 30), ("A", 35), ("B", -28),
           ("C", -30), ("C", -48), ("B", 32), ("A", -35), ("B", -34),
           ("C", 48), *HOME)
GATES = (0, 1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18)
TRAVEL = tuple((3020 + i*20 + 100*sum(0 < g <= i for g in GATES), port, angle)
               for i, (port, angle) in enumerate(STROKES))
# Touch and key readings include each individual approach step.
BOUNDARIES = (0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 14, 15, 16, 17, 18)
SWITCH = (100, 100) + (0,)*5 + (100,)*4 + (0,)*10 + (100,)
KEYS = (2, 0) + (0, 1)*len(BOUNDARIES)


def run(lesson=None, *, touch=SWITCH, light=repeat(50), buttons=KEYS, counts=None,
        motors=None, inputs=None, **kwargs):
    events, status, _ = simulate(lesson or core.arm_transfer(),
                                 motor_types=motors or {0: 8, 3: 126},
                                 inputs=inputs or {1: (16, touch), 3: (29, light)},
                                 buttons=buttons, counts=counts or encoder_counts(TRAVEL), **kwargs)
    strokes = [("ABCD"[e[2].bit_length()-1], e[5] if e[3] > 0 else -e[5])
               for e in events if e[0] in ("step", "time")]
    return tuple(strokes), status[-1], events


class ArmTransfer(TestCase):
    def test_closed_through_lift_slew_and_set_down_then_clear_before_return(self):
        moves, result, events = run()
        self.assertEqual(result, Result.DONE)
        self.assertEqual(moves, STROKES)
        self.assertIn(("show", "Check block and home", 0), events)
        self.assertIn(("stop", 0, 15, 1), events)
        self.assertIn(("stop", 0, 15, 0), events)
        steps = [e for e in events if e[0] in ("step", "time")]
        self.assertTrue(all(e[0] == "step" and abs(e[3]) == 10 and e[-1] == 1 for e in steps))
        closed, opening = (events.index(steps[i]) for i in (6, 11))
        self.assertFalse(any(e[0] == "stop" and e[2] & 1 for e in events[closed:opening]))
        self.assertNotEqual(core.arm_transfer().compile(), core.robot_arm().compile())

    def abort(self, count, *, reason=Result.TARGET, **kwargs):
        moves, result, events = run(**kwargs)
        self.assertEqual(result, reason)
        self.assertEqual(moves, STROKES[:count])
        self.assertNotIn(("show", "Check block and home", 0), events)
        self.assertIn(("stop", 0, 15, 0), events)

    def test_start_and_every_motion_boundary_require_consent(self):
        for keys in ((0,), (2, 1), (2, 0, 2)):
            self.abort(0, buttons=keys)
        for i, count in enumerate(BOUNDARIES):
            self.abort(count, buttons=KEYS[:2+2*i])

    def test_bad_home_lost_reference_and_missed_switch_stop_the_sequence(self):
        for i, moves in enumerate((0, *BOUNDARIES)):
            with self.subTest(touch_sample=i):
                self.abort(moves, touch=SWITCH[:i]+(100-SWITCH[i],)*2,
                           counts=encoder_counts(((0, "A", 0), (0, "B", 0), *TRAVEL[:moves])))
        for i, moves in ((0, 0), (1, 0), (6, 8), (7, 9), (8, 10), (11, 13), (13, 18)):
            self.abort(moves, light=[32]*i+[31])
        # Missing switch. Exit at the index without driving past it.
        self.abort(5, touch=SWITCH[:4]+(0,)*40)

    def test_frozen_reversed_or_drifting_shaft_cannot_pass(self):
        nominal = encoder_counts(TRAVEL)
        for shaft, count in enumerate((7, 6, 1)):
            self.abort(count, reason=Result.NO_ROTATION,
                       counts=lambda p, t: 0 if p == shaft else nominal(p, t))
            self.abort(count, counts=lambda p, t: -nominal(p, t) if p == shaft else nominal(p, t))
            self.abort(count, reason=Result.LOST_MOTOR, lost=16+shaft)
        wrong_way = ((0, "A", 0), (0, "B", 0), TRAVEL[0], (TRAVEL[1][0], "C", -8))
        self.abort(2, touch=SWITCH[:4]+(0,)*3, counts=encoder_counts(wrong_way))
        for shaft, offset in ((0, -3), (1, 3), (2, -3)):
            self.abort(9, counts=lambda p, t: nominal(p, t)+(offset if p == shaft and t >= TRAVEL[8][0] else 0))

    def test_small_stop_error_is_taken_out_of_the_next_stroke(self):
        # A closes 2° short. Opening must use the actual 33° and finish at zero.
        adjusted = list(TRAVEL)
        for n, delta in ((6, 33), (11, -33)):
            adjusted[n] = (TRAVEL[n][0], "A", delta)
        moves, result, _ = run(counts=encoder_counts(adjusted))
        self.assertEqual(result, Result.DONE)
        self.assertEqual(moves[11], ("A", -33))

    def test_each_run_commands_all_three_shafts_back_to_the_start(self):
        for port in "ABC":
            self.assertEqual(sum(angle for p, angle in STROKES if p == port), 0)
        raised = list(TRAVEL)
        raised[12] = (TRAVEL[12][0], "B", -35)
        self.abort(13, counts=encoder_counts(raised))

    def test_runtime_devices_and_remap(self):
        for i, kind in enumerate((7, 8, 126)):
            self.abort(0, reason=Result.NO_MOTOR, motors={0: 8, 3: 126, i: kind})
        for kind in (7, 8, 125, 127):
            self.abort(0, reason=Result.PARAMETERS, motors={0: 8, 3: kind})
        self.abort(0, reason=Result.NO_TOUCH, inputs={1: (126, ())})
        self.abort(0, reason=Result.NO_COLOR, inputs={1: (16, [100]), 3: (126, ())})
        ports = {"A": "D", "B": "A", "C": "B", 1: 4, 3: 2}
        arm = robot_for("robot-arm", ports=ports)

        @brick_lesson(robot=arm)
        def remapped(robot):
            robot.transfer_foam()

        moves, result, _ = run(remapped(), motors={2: 126, 3: 8},
                               inputs={4: (16, SWITCH), 2: (29, repeat(32))},
                               counts=encoder_counts(TRAVEL, ports))
        self.assertEqual(result, Result.DONE)
        self.assertEqual(moves, tuple((ports[p], a) for p, a in STROKES))

    def test_checked_upload_is_a_separate_stock_program(self):
        brick = Mock(spec=ev.FileSystem)
        with self.assertRaises(ValueError):
            transfer_checked(brick, "cor3", foam=True)
        brick.send_direct_cmd.side_effect = [ev.STOPPED + bytes(5),
                                             bytes.fromhex("0800 0700 0700 7e00 1000 7e00 1d00 7e00")]
        brick.list_dir.side_effect = [(("PyRBF",), ()), ((), ())]
        brick.read_file.return_value = image = core.arm_transfer().compile()
        path = f"{PROJECT}/FoamMove.rbf"
        self.assertEqual(transfer_checked(brick, "robot-arm", foam=True), path)
        brick.write_file.assert_called_once_with(path, image, check=False)
        brick.read_file.assert_called_once_with(path)
        self.assertEqual(brick.send_direct_cmd.call_count, 2)
