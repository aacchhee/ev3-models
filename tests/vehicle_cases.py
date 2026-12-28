"""Shared wiring checks for each independently installable classroom vehicle."""

from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from ev3libs.devices import DEVICE_TYPES
from ev3libs.testing import simulate

from examples.__main__ import main
from examples.catalog import DEMOS
from models import PROFILES, robot_for
from outcomes import Result
from tests.test_models import moves
from tests.test_profiles import snippet
from vehicle import Geometry


def check_vehicle(case, name, *, track, forward, has_range):
    model = PROFILES[name]
    wiring = {"B": "large", "C": "large"}
    roles = {"left": "B", "right": "C"}
    alternate = {"left": "D", "right": "A"}
    if has_range:
        wiring["4"] = "ultrasonic"
        roles["ultrasonic"] = "4"
        alternate["ultrasonic"] = 2
    case.assertEqual((model.kit, model.lesson, model.wiring, model.roles, model.optional),
                     (45544, name, wiring, roles, ""))
    case.assertEqual(robot_for(name)().geometry, Geometry(0.056, track))

    cls = robot_for(name, **alternate)
    case.assertEqual(cls.profile.roles, {role: str(port) for role, port in alternate.items()})
    case.assertNotIn("gyro", cls.signature("drive_straight").parameters)
    with patch("sys.argv", ["examples", name, "--api"]), redirect_stdout(StringIO()) as output:
        main()
    case.assertIn("robot.drive_straight(distance, *, speed=25)\n", output.getvalue())
    by_role = robot_for(name, roles=alternate)
    by_port = robot_for(name, ports={roles[role]: port for role, port in alternate.items()})
    lesson = snippet(cls, ["r.mission()"])
    image, requirements = lesson.compile_with_ports()
    case.assertEqual(image, snippet(by_role, ["r.mission()"]).compile())
    case.assertEqual(image, snippet(by_port, ["r.mission()"]).compile())
    case.assertEqual(requirements.devices, {port: DEVICE_TYPES[kind]
                                           for port, kind in cls.profile.wiring.items()})

    demo = DEMOS[name]
    inputs = {2: next(iter(demo.inputs.values()))} if has_range else {}
    events, status, _ = simulate(lesson, inputs=inputs)
    case.assertEqual(status[-1], Result.DONE)
    case.assertTrue(moves(events))
    case.assertTrue(all(mask == 9 and speed * forward > 0 for mask, speed, _ in moves(events)))
    case.assertIn(("stop", 0, 9, 0), events)

    scan = {port: expected[0] for port, expected in requirements.devices.items()}
    case.assertEqual(cls.profile.mismatches(scan), [])
    for port, kind in cls.profile.wiring.items():
        with case.subTest(port=port):
            case.assertEqual(cls.profile.mismatches({p: v for p, v in scan.items() if p != port}),
                             [f"{port} expects {kind}"])
            wrong = DEVICE_TYPES["medium" if kind == "large" else "color"][0]
            case.assertEqual(cls.profile.mismatches({**scan, port: wrong}), [f"{port} expects {kind}"])
            case.assertEqual(requirements.mismatch({**scan, port: wrong})["port"], port)

    for bad in ({"left": "C"}, {"left": 1}, {"right": None}, {"ultrasonic": "A"},
                {"ultrasonic": None}):
        with case.subTest(settings=bad), case.assertRaises(ValueError):
            robot_for(name, **bad)

    raw = snippet(cls, ["r.drive(0.3, speed=10)", "r.move(0.3, speed=10)",
                        "r.drive_straight(-0.05, speed=10)", "r.drive_turn(45, speed=10)"])
    emitted, status, _ = simulate(raw)
    case.assertEqual(status[-1], Result.DONE)
    case.assertEqual([speed for _, speed, _ in moves(emitted)], [10, 10 * forward,
                                                                -10 * forward, 10 * forward])

    for fault in (126, DEVICE_TYPES["medium"][0]):
        with case.subTest(motor_type=fault):
            events, status, _ = simulate(lesson, inputs=inputs,
                                         motor_types={0: DEVICE_TYPES["large"][0], 3: fault})
            expected = Result.NO_MOTOR if fault == 126 else Result.MIXED
            case.assertEqual(status[-1], expected)
            case.assertFalse(moves(events))
    medium = DEVICE_TYPES["medium"][0]
    two_medium = {**scan, "D": medium, "A": medium}
    case.assertCountEqual(cls.profile.mismatches(two_medium), ["D expects large", "A expects large"])
    case.assertIsNotNone(requirements.mismatch(two_medium))
    # The pinned VM allows a same-size motor pair. The host check distinguishes size.
    events, status, _ = simulate(lesson, inputs=inputs, motor_types={0: medium, 3: medium})
    case.assertEqual(status[-1], Result.DONE)
    case.assertTrue(moves(events))

    if has_range:
        for fault in (126, DEVICE_TYPES["color"][0]):
            with case.subTest(sensor_type=fault):
                events, status, _ = simulate(lesson, inputs={2: (fault, (0,))})
                case.assertEqual(status[-1], Result.WRONG_SENSOR)
                case.assertFalse(moves(events))
