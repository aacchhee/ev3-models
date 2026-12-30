"""Offline checks of motor type enforcement and the stock EV3 transfer."""

from unittest import TestCase
from unittest.mock import Mock, patch

import ev3_dc as ev

from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts
from examples.checked_motors import CheckedMotors
from examples.profile import mission
from examples.send_checked import FILENAMES, PROJECT, available_models, transfer_checked
from models import PROFILES, robot_for
from outcomes import MAGIC, Result
from robot import brick_lesson
from vm_trace import trace

FAMILIES = {"large": ev.EV3_LARGE_MOTOR, "medium": ev.EV3_MEDIUM_MOTOR}
OUTPUT_OPS = {"reset", "step", "step_sync", "sync", "time"}
REMAP = {
    "robot-arm": {"A": "D", "B": "A", "C": "B", "1": "4", "3": "2"},
    "cor3": {"A": "B", "B": "C", "C": "D", "1": "3", "4": "2"},
}


def motor_types(profile):
    return {"ABCD".index(port): FAMILIES[family] for port, family in profile.wiring.items()
            if port in "ABCD"}


def drive_events(events):
    return [event for event in events if event[0] in OUTPUT_OPS - {"reset"}]


class RuntimeChecks:
    def cases(self):
        demo = DEMOS[self.model]
        yield demo.lesson(), PROFILES[self.model], demo.inputs
        cls = robot_for(self.model, ports=REMAP[self.model])
        yield brick_lesson(mission, robot=cls)(), cls.profile, {
            int(REMAP[self.model][str(port)]): fixture for port, fixture in demo.inputs.items()
        }

    def test_uploader_offers_only_guarded_example(self):
        self.assertIn(self.model, available_models())
        self.assertIsInstance(DEMOS[self.model].lesson(), CheckedMotors)

    def test_correct_families_leave_motion_and_requirements_intact(self):
        for lesson, profile, inputs in self.cases():
            with self.subTest(wiring=profile.wiring):
                types = motor_types(profile)
                image, required = lesson.compile_with_ports()
                self.assertEqual(image, lesson.compile())
                self.assertEqual({port: required.devices[port] for port in "ABCD"
                                  if "ABCD".index(port) in types},
                                 {"ABCD"[port]: (kind,) for port, kind in types.items()})
                status = bytearray(4)
                samples = DEMOS[self.model].encoder_travel
                ports = REMAP[self.model] if profile != PROFILES[self.model] else {}
                events = trace(image, reply=status, inputs=inputs, motor_types=types,
                               counts=encoder_counts(samples, ports),
                               mask=lesson.motor_mask, buttons=(2,), busy_ticks=None)
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(len(drive_events(events)), 9 if self.model == "robot-arm" else 4)

    def test_wrong_or_missing_family_exits_before_sensor_read_or_motor_reset(self):
        for lesson, profile, _ in self.cases():
            types = motor_types(profile)
            for port, expected in types.items():
                other = 8 if expected == 7 else 7
                for connected in (other, 125, 126, 127):
                    with self.subTest(wiring=profile.wiring, port=port, connected=connected):
                        status = bytearray(4)
                        events = trace(lesson.compile(), reply=status, inputs={}, buttons=(2,),
                                       motor_types={**types, port: connected}, mask=lesson.motor_mask)
                        self.assertEqual(list(status), [MAGIC, 1, port + 1, Result.NO_MOTOR])
                        self.assertIn(("text", f"No motor on {'ABCD'[port]}"), events)
                        self.assertFalse([event for event in events if event[0] in OUTPUT_OPS])

    @patch("examples.checked_motors.run_lesson")
    @patch("examples.checked_motors.read_ports")
    @patch("examples.checked_motors._check_timeout")
    def test_live_requires_consent_and_checks_remapped_families(self, _, read_ports, run_lesson):
        for lesson, profile, _ in self.cases():
            brick = object()
            types = {"ABCD"[i]: kind for i, kind in motor_types(profile).items()}
            sensors = {port: {"touch": 16, "color": 29}[role]
                       for port, role in profile.wiring.items() if port.isdigit()}
            types.update(sensors)
            tool = "A" if "A" in types and types["A"] == 8 else REMAP[self.model]["A"]
            with self.assertRaises(PermissionError):
                lesson.run_live(brick)
            read_ports.assert_not_called()
            read_ports.return_value = {**types, tool: 7}
            with self.assertRaisesRegex(ValueError, f"{tool} expects medium"):
                lesson.run_live(brick, allow_motion=True)
            run_lesson.assert_not_called()
            for port in sensors:
                for wrong in (126, 32):
                    read_ports.return_value = {**types, port: wrong}
                    with self.assertRaisesRegex(ValueError, f"port {port}"):
                        lesson.run_live(brick, allow_motion=True)
                    run_lesson.assert_not_called()
            spare, = set("ABCD") - types.keys()
            for wrong in (7, 8, 125, 127, None):
                read_ports.return_value = {**types, spare: wrong}
                with self.assertRaisesRegex(ValueError, f"output {spare} empty"):
                    lesson.run_live(brick, allow_motion=True)
                run_lesson.assert_not_called()
            read_ports.return_value = {**types, spare: 126}
            lesson.run_live(brick, allow_motion=True)
            self.assertEqual(run_lesson.call_args.args[:2], (brick, lesson.compile()))
            read_ports.reset_mock()
            run_lesson.reset_mock()


class TransferChecks:
    def setUp(self):
        self.lesson = DEMOS[self.model].lesson()
        self.image = self.lesson.compile()

    def brick(self, *, wiring=None, state=ev.STOPPED, existing=None):
        profile = PROFILES[self.model]
        present = {}
        for port, role in profile.wiring.items():
            kind = {"large": 7, "medium": 8, "touch": 16, "color": 29}[role]
            present[port] = kind
        present.update(wiring or {})
        ports = bytes(value for port in "ABCD1234" for value in (present.get(port, 126), 0))
        brick = Mock(spec=ev.FileSystem)
        brick.send_direct_cmd.side_effect = [state + bytes(5), ports]
        brick.list_dir.side_effect = [(("PyRBF",), ()),
                                      ((), () if existing is None else ((FILENAMES[self.model], 1, ""),))]
        brick.read_file.return_value = self.image if existing is None else existing
        return brick

    def send(self, brick):
        return transfer_checked(brick, self.model)

    def test_transfer_accepts_no_substitute_program(self):
        brick = self.brick()
        with self.assertRaises(TypeError):
            transfer_checked(brick, self.model, PROFILES[self.model].robot())
        brick.send_direct_cmd.assert_not_called()
        brick.write_file.assert_not_called()

    def test_transfer_only_issues_read_only_direct_commands(self):
        brick = self.brick()
        expected_path = f"{PROJECT}/{FILENAMES[self.model]}"
        self.assertEqual(self.send(brick), expected_path)
        brick.write_file.assert_called_once_with(expected_path, self.image, check=False)
        brick.read_file.assert_called_once_with(expected_path)
        idle_packet, types_packet = [call.args[0] for call in brick.send_direct_cmd.call_args_list]
        self.assertEqual(idle_packet, bytes.fromhex(
            "0c160160 a9000f61 a800006240 a800016340 a800026440 a800036540"
        ))
        self.assertEqual(types_packet, bytes.fromhex(
            "990500106061 990500116263 990500126465 990500136667"
            "990500006869 990500016a6b 990500026c6d 990500036e6f"
        ))

    def test_wrong_wiring_or_active_program_prevents_any_write(self):
        for hardware, error in (({"wiring": {"A": 7}}, ValueError),
                                ({"state": ev.RUNNING}, RuntimeError)):
            brick = self.brick(**hardware)
            with self.assertRaises(error):
                self.send(brick)
            brick.list_dir.assert_not_called()
            brick.write_file.assert_not_called()

    def test_spare_port_must_be_empty_even_for_an_identical_file(self):
        for kind in (7, 8, 125, 127):
            for existing in (None, self.image):
                brick = self.brick(wiring={"D": kind}, existing=existing)
                with self.assertRaisesRegex(ValueError, "output D empty"):
                    self.send(brick)
                brick.list_dir.assert_not_called()
                brick.write_file.assert_not_called()

    def test_existing_file_is_not_overwritten(self):
        brick = self.brick(existing=b"other")
        with self.assertRaises(FileExistsError):
            self.send(brick)
        brick.write_file.assert_not_called()
        matching = self.brick(existing=self.image)
        self.assertEqual(self.send(matching), f"{PROJECT}/{FILENAMES[self.model]}")
        matching.write_file.assert_not_called()

    def test_transfer_fails_on_read_back_mismatch(self):
        brick = self.brick()
        brick.read_file.return_value = b"other"
        with self.assertRaisesRegex(OSError, "Read-back mismatch"):
            self.send(brick)


class ArmChecks(RuntimeChecks, TransferChecks, TestCase):
    model = "robot-arm"

class Cor3Checks(RuntimeChecks, TransferChecks, TestCase):
    model = "cor3"
