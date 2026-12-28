"""Check the extended input, display and motor contracts with no EV3 present."""

from unittest import TestCase
from unittest.mock import patch

from examples import classroom as c, robots as r
from outcomes import Result
from rbf import Program
from readings import decode
from recording import LOG_PATH
from robot import Robot, brick_lesson
from runner import wait_idle
from ev3libs.testing import ACTIVE, IDLE, RUNNING, STOPPED, fake_brick, simulate
from vm_trace import trace


@brick_lesson
def mixed_motion(robot):
    """Exercise the mixed-output runner on a synthetic test fixture."""
    value = robot.distance_mm()
    robot.log(value)
    if value > 35:
        robot.drive(0.1, speed=10)
        value = robot.distance_mm()
    if value <= 35:
        robot.motor("A", degrees=30, speed=10)
        robot.drive(0.2, speed=-20)
        robot.motor("A", degrees=30, speed=-10)
        robot.drive(0.2, speed=-20)


class Devices(TestCase):


    def test_wrong_sensor_or_invalid_range_never_starts_drive(self):
        for kind, samples, code in ((5, [], Result.WRONG_SENSOR), (30, [2551]*10, Result.INVALID_SAMPLE),
                                    (30, [-1]*10, Result.INVALID_SAMPLE)):
            events, status, data = simulate(c.ultrasonic(), inputs={4: (kind, samples)})
            self.assertEqual(status[2:], [4, code])
            self.assertFalse(data.complete)
            self.assertEqual([event for event in events if event[0] in ("step", "sync", "time")], [])
            self.assertIn(("stop", 0, 6, 0), events)


class MotorSafety(TestCase):
    def test_single_output_guard_and_signed_direction(self):
        robot = c.jog("D", -25, 12)
        self.assertEqual(robot.motor_mask, 8)
        self.assertIn("Motor D at -12%", robot.steps()[0])
        events, status, _ = simulate(robot)
        self.assertEqual(status[-1], Result.DONE)
        self.assertIn(("step", 0, 8, -12, 0, 25, 0, 1), events)
        self.assertIn(("stop", 0, 8, 0), events)
        for args in (dict(seconds=0), dict(degrees=0), dict(speed=0, seconds=1),
                     dict(degrees=1, rotations=2), dict(rotations=0.00001)):
            with self.assertRaises(ValueError):
                Robot().motor("A", **args)

    def test_stalled_attachment_releases_entire_group_before_reporting(self):
        for lost, expected in ((None, Result.NO_ROTATION), (16, Result.LOST_MOTOR)):
            events, status, log = simulate(mixed_motion(), inputs={4: (30, [34])},
                                           motor_types={0: 8}, lost_after_stop=lost,
                                           counts=lambda port, t: 0 if port == 0 else t)
            self.assertEqual(status[2:], [1, expected])
            self.assertFalse(log.complete)
            self.assertLess(events.index(("stop", 0, 7, 0)), events.index(("write", 1)))
            self.assertFalse(any(e[0] == "sync" for e in events))


    def test_single_and_pair_have_separate_type_checks_and_masks(self):
        events, status, _ = simulate(mixed_motion(), inputs={4: (30, [100, 35])}, motor_types={0: 8})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual([e[2] for e in events if e[0] in ("step", "sync", "stop")],
                         [6, 1, 6, 1, 6, 7])
        self.assertIn(("speeds", 0, 0, 0), events)
        for kind, expected in ((126, Result.NO_MOTOR), (8, Result.MIXED)):
            _, status, _ = simulate(mixed_motion(), inputs={4: (30, [100])}, c=kind)
            self.assertEqual(status[-1], expected)

    def test_motion_permission_and_busy_check_cover_all_ports(self):
        for robot in (c.brake(), c.jog(), r.scorpion(), mixed_motion()):
            brick = fake_brick()
            with self.assertRaises(PermissionError):
                robot.run_live(brick)
            self.assertFalse(brick.mock_calls)
        for ports in [(8,), (2, 4, 1), (1, 2, 4, 8)]:
            brick = fake_brick(IDLE + bytes([1]) + bytes(len(ports)))
            with self.assertRaisesRegex(RuntimeError, "busy"):
                wait_idle(brick, ports)
            call = brick.send_direct_cmd.call_args
            self.assertIn(bytes([0xa9, 0, sum(ports)]), call.args[0])
            self.assertEqual(call.kwargs["global_mem"], 2 + len(ports))

    @patch("runner.time.sleep")
    def test_mixed_lesson_uses_same_image_with_mocked_live_runner(self, _):
        robot = mixed_motion()
        quiet = IDLE + bytes(4)
        _, status, _ = simulate(robot, inputs={4: (30, [35])}, motor_types={0: 8})
        done = RUNNING + bytes([1, 0, 0, *status])
        fs = fake_brick(IDLE, quiet, RUNNING, ACTIVE, done, STOPPED, quiet)
        robot.run_live(fs, allow_motion=True)
        self.assertEqual(fs.write_file.call_args.args[1], robot.compile())
        checks = [c for c in fs.send_direct_cmd.call_args_list if c.kwargs["global_mem"] == 5]
        self.assertEqual(len(checks), 2)
        for check in checks:
            self.assertIn(bytes([0xa9, 0, 7]), check.args[0])
