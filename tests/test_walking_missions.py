"""Run the three floor exercises with the Studio simulator and EV3 instruction tracer."""
from itertools import repeat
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
PROGRAMS = {"im-possible-too": "walk.py", "porter": "follow.py", "seesaw": "rock.py"}
TYPES = {"im-possible-too": {0: 8}, "porter": {0: 8, 3: 7}, "seesaw": {1: 7, 2: 7}}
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
                self.assertEqual(set(required.devices), {"ABCD"[p] for p in devices}
                                 | ({"4"} if name == "porter" else set()))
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

    def test_porter_file_and_swapped_motors(self):
        lesson = DEMOS["porter"].lesson()
        self.assertNotIn(b"Samples.bin", lesson.compile())
        events, status, _ = simulate(lesson, buttons=(2,), motor_types={0: 7, 3: 8},
                                     inputs={4: (33, repeat((10, 45)))})
        self.assertEqual(status[-1], Result.NO_MOTOR)
        self.assertFalse(moves(events))

    def test_porter_cold_seek_and_stuck_sensor(self):
        # Start in proximity. IR-SEEK can still be busy at 1100 ms.
        for busy, expected, waits in ((11, Result.DONE, 12), (20, Result.INVALID_SAMPLE, 14)):
            events, status, _ = simulate(DEMOS["porter"].lesson(), buttons=(2,),
                                         motor_types=TYPES["porter"], modes=[0, 1],
                                         settling=[1] * busy, inputs={4: (33, repeat((0, 45)))})
            self.assertEqual(status[-1], expected)
            self.assertEqual(events.count(("wait", 100)), waits)
            self.assertEqual(traced(events), [("D", -90)] * (16 if expected == Result.DONE else 0))

        # The longer allowance is for startup only, even in a loop.
        events, status, _ = simulate(DEMOS["porter"].lesson(), buttons=(2,),
                                     motor_types=TYPES["porter"], settling=[0, 0] + [1] * 12,
                                     inputs={4: (33, repeat((0, 45)))})
        self.assertEqual(status[-1], Result.INVALID_SAMPLE)
        self.assertEqual(traced(events), [("D", -90)])
        self.assertEqual(events.count(("wait", 100)), 9)

    def test_steering_disconnect_prevents_next_crank_pulse(self):
        for replaced in (126, 7):
            motors = dict(TYPES["porter"])

            def beacon():
                yield (-8, 50)
                motors[0] = replaced
                yield from repeat((-8, 50))

            events, status, _ = simulate(DEMOS["porter"].lesson(), buttons=(2,),
                                         motor_types=motors, inputs={4: (33, beacon())})
            self.assertEqual(status[-1], Result.NO_MOTOR)
            self.assertEqual(traced(events), [("A", 88)])

    def test_beacon_following(self):
        # Each bearing covers one complete crank turn. The roller must remain
        # on the chosen side as D turns. A button code does not select a side.
        pulse = [("D", -90)] * 4
        expected = ([("A", 88)] + pulse + [("A", -88)] + pulse
                    + [("A", -88)] + pulse + [("A", 88)] + pulse)
        data = load("porter").simulate({**START, "beacon_distance4": 45,
                                       "beacon_heading4": [[0, -12], [2, 0], [4.3, 12], [6.55, 0]]}, seconds=30)
        self.assertTrue(data["complete"])
        self.assertEqual(travel(data), expected)
        self.assertEqual(traced(replay("porter").events), expected)
        self.assertEqual(data["angles"]["D"], -1440)

    def test_no_restart_before_reset(self):
        lesson = load("porter")
        for distance in (-1, 0, 14, 86, 100):
            self.assertFalse(travel(lesson.simulate({**START, "beacon_distance4": distance})))
        for bearing in (-4, 0, 4):
            data = lesson.simulate({**START, "beacon_heading4": bearing,
                                    "beacon_distance4": [[0, 35], [.2, -1], [.8, 40]]})
            self.assertEqual(travel(data), [("D", -90)])
        # A new start with a valid signal can walk again.
        self.assertEqual(travel(lesson.simulate({**START, "beacon_distance4": 35})), [("D", -90)] * 16)
        for sign in (-1, 1):
            data = lesson.simulate({**START, "beacon_heading4": sign * 5,
                                    "beacon_distance4": [[0, 35], [.2, -1]]})
            self.assertEqual(travel(data), [("A", -sign * 88)])
            events, status, _ = simulate(DEMOS["porter"].lesson(), buttons=(2,),
                                         inputs={4: (33, [(sign * 5, 35), (0, -2147483648)])},
                                         motor_types=TYPES["porter"])
            self.assertEqual(status[-1], Result.DONE)
            self.assertEqual(traced(events), travel(data))

    def test_reject_impossible_bearing_before_and_after_steering(self):
        lesson = load("porter")
        for sign in (-1, 1):
            inputs = {**START, "beacon_distance4": 45, "beacon_heading4": 26 * sign}
            self.assertFalse(travel(lesson.simulate(inputs)))
            inputs["beacon_heading4"] = [[0, 25 * sign], [.2, 26 * sign]]
            self.assertEqual(travel(lesson.simulate(inputs)), [("A", -sign * 88)])

    def test_infrared_fault_blocks_propulsion(self):
        for kind, sample, fault in ((126, (0, 0), Result.WRONG_SENSOR),
                                    (33, (0, 101), Result.INVALID_SAMPLE),
                                    (33, (26, 25), Result.INVALID_SAMPLE)):
            events, status, _ = simulate(DEMOS["porter"].lesson(), inputs={4: (kind, repeat(sample))},
                                         buttons=(2,), motor_types=TYPES["porter"])
            self.assertEqual(status[-1], fault)
            self.assertFalse(moves(events))
