"""Run the two floor exercises with the Studio simulator and EV3 instruction tracer."""
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.testing import simulate
from examples.catalog import DEMOS
from examples.__main__ import replay
from outcomes import Result
from tests.test_models import moves


ROOT = Path(__file__).resolve().parents[1]
PROGRAMS = {"im-possible-too": "walk.py", "seesaw": "rock.py"}
TYPES = {"im-possible-too": {0: 8}, "seesaw": {1: 7, 2: 7}}
START = {"button0": [[0, 2], [.1, 0]]}


def load(name):
    source = (ROOT / "robots" / name / PROGRAMS[name]).read_text(encoding="utf8")
    return Lesson(from_python(source, wrapper_module="studio"))


def travel(data):
    return [(e[2], round(e[3][0] * 10 * e[4])) for e in data["events"] if e[1] == "move"]


def traced(events):
    return [("ABCD"[mask.bit_length() - 1], angle if speed > 0 else -angle)
            for mask, speed, angle in moves(events)]


class WalkingPrograms(TestCase):
    def test_start_release_and_devices(self):
        for name, devices in TYPES.items():
            with self.subTest(name=name):
                lesson = load(name)
                image, required = lesson.robot().compile_with_ports()
                self.assertTrue(image.startswith(b"LEGO"))
                self.assertEqual(set(required.devices), {"ABCD"[p] for p in devices})
                for button in (0, 2):
                    self.assertFalse(travel(lesson.simulate({"button0": button})))
                demo = DEMOS[name].lesson()
                self.assertFalse(moves(simulate(demo, buttons=(0,), motor_types=devices)[0]))
                for socket, family in devices.items():
                    for wrong in (126, 15 - family):
                        events, status, _ = simulate(demo, buttons=(2,), motor_types={**devices, socket: wrong})
                        self.assertEqual(status[-1], Result.NO_MOTOR)
                        self.assertFalse(moves(events))

    def test_five_closed_cycles_need_both_directions(self):
        for name, cycle in (("seesaw", [("B", 32), ("B", -32), ("C", 32), ("C", -32)]),
                            ("im-possible-too", [("A", 45), ("A", -90), ("A", 45)])):
            data = load(name).simulate(START, seconds=30)
            self.assertTrue(data["complete"])
            self.assertEqual(set(data["angles"].values()), {0})
            self.assertEqual(travel(data), cycle * 5)
            self.assertEqual(traced(replay(name).events), cycle * 5)
