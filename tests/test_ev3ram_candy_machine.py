"""Trace the service example, the Studio lesson and the supported packet stack."""

from itertools import repeat
from pathlib import Path
from runpy import run_path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python, render
from ev3libs.machine import Machine, Simulator
from ev3libs.testing import simulate
from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts
from models import PROFILES
from outcomes import Result
from tests.test_profiles import snippet, types

ROOT = Path(__file__).parents[1]
KEY = "ev3ram-candy-machine"
SOURCE = (ROOT / "robots" / KEY / "dispense.py").read_text(encoding="utf8")
PROGRAM = Lesson(from_python(SOURCE, wrapper_module="studio"))
feed = run_path(str(ROOT / "cad/licensed/geometry/models" / KEY / "check_feed.py"))["feed"]
ONE = [[0, 2], [.15, 0]]
THREE = [[0, 3], [.15, 0], [3.5, 2], [3.8, 0], [8, 2], [8.5, 0]]
PRESS = [[.5, 1], [1, 0], [4.5, 1], [5, 0], [9, 1], [10, 0]]


def moves(result):
    return [(p, v, t) for _, op, *args in result["events"] if op == "move"
            for p, (v,), t in [args]]


class CandyMachineTests(TestCase):
    def test_mapped_sockets(self):
        model = PROFILES[KEY]
        cls = model.configure(crank="A", switch=2, chute=3)
        self.assertEqual(cls.profile.wiring, {"A": "large", "2": "touch", "3": "color"})
        self.assertEqual(snippet(cls, ["r.dispense()"]).motor_mask, 1)
        for settings in (dict(chute=1), dict(switch="B"), dict(crank=3), dict(chute=None)):
            with self.assertRaises(ValueError):
                model.configure(**settings)
        shifted = SOURCE.replace('"D"', '"A"').replace("SWITCH = 1", "SWITCH = 2").replace("CHUTE = 4", "CHUTE = 3")
        program = Lesson(from_python(shifted, wrapper_module="studio"))
        self.assertEqual(program.robot().compile_with_ports()[1].devices,
                         {"A": (7, 8), "2": (16, 1), "3": (29,)})
        trial = program.simulate({"button0": ONE, "touch2": PRESS})
        self.assertEqual([port for port, _, _ in moves(trial)], ["A", "A"])
        conflict = Lesson(from_python(SOURCE.replace("CHUTE = 4", "CHUTE = 1"), wrapper_module="studio"))
        self.assertFalse(conflict.robot().compile_with_ports()[1].devices["1"])
        self.assertFalse(moves(conflict.simulate({"button0": ONE, "touch1": PRESS})))

    def trial(self, key=ONE, switch=PRESS, light=40):
        result = PROGRAM.simulate({"button0": key, "touch1": switch, "reflection4": light}, seconds=40)
        self.assertTrue(result["complete"])
        self.assertEqual(result["angles"]["D"], 0)
        return result

    def test_loaded_stack_and_rearm(self):
        image, ports = PROGRAM.robot().compile_with_ports()
        self.assertTrue(image.startswith(b"LEGO"))
        self.assertEqual(ports.devices, {"D": (7, 8), "1": (16, 1), "4": (29,)})
        self.assertEqual(from_python(render(PROGRAM.program[0])), PROGRAM.program)
        for count, buttons in [(1, ONE), (2, [[0, 4], *THREE[1:]]), (3, THREE)]:
            result = self.trial(buttons)
            self.assertEqual(moves(result), [("D", 8, .625), ("D", -6, 5/6)] * count)
            self.assertEqual(result["variables"]["left"], 0)
            turns = [speed * t * 10 for _, speed, t in moves(result)]
            for n in range(1, count+1):
                self.assertEqual(feed(turns[:2*n], count),
                                 (list(range(1, n+1)), list(range(n+1, count+1))))
        self.assertEqual(feed([0]*6, 3), ([], [1, 2, 3]))
        self.assertEqual(feed([35, -35]*3, 3), ([], [1, 2, 3]))
        for change in [dict(length=35), dict(height=9), dict(friction=.4), dict(backing=4),
                       dict(chute_friction=.2), dict(index=-6)]:
            with self.assertRaises(ValueError):
                feed([50, -50], 3, **change)

    def test_timeout_light_bounce_and_late_press(self):
        for buttons, switch, light in [(0, PRESS, 0), (2, PRESS, 0), (ONE, 1, 40),
                                       (ONE, 0, [[0, 35], [1, 60], [2, 10]]),
                                       (ONE, PRESS, [[0, 35], [.2, 47]]),
                                       (ONE, PRESS, [[0, 35], [.2, 23]]),
                                       (ONE, [[.51, 1], [.535, 0]], 40),
                                       (ONE, [[9.95, 1]], 40)]:
            result = self.trial(buttons, switch, light)
            self.assertFalse(moves(result))
            self.assertLess(result["seconds"], 11.1)
        self.assertEqual(len(moves(self.trial(light=[[0, 35], [.2, 46]]))), 2)
        # Restoring the light during a press is not another trigger.
        result = self.trial(light=[[0, 35], [.2, 50], [.6, 35]])
        self.assertGreaterEqual(next(e[0] for e in result["events"] if e[1] == "move"), 4.5)

    def test_held_switch_or_missing_confirmation(self):
        for buttons, switch in [(THREE, [[.5, 1]]), (THREE[:2], PRESS),
                                (THREE[:2] + [[1.5, 2]], PRESS)]:
            result = self.trial(buttons, switch)
            self.assertEqual(len(moves(result)), 2)
            self.assertEqual(result["led"], "red")

    def test_disabled_and_missed_targets(self):
        class Shaft(Simulator):
            def stop(self, ports):
                if self.running:
                    self.position["D"] += next(errors)
                super().stop(ports)

        for faults in ([-50], [2], [-2], [0, -2], [0, 2]):
            errors = iter(faults)
            brick = Shaft({"button0": THREE, "touch1": PRESS})
            result = Machine(PROGRAM.program, brick).run(30)
            self.assertEqual(result["led"], "red")
            self.assertEqual(len(moves(result)), len(faults))
            self.assertEqual(brick.stopped["D"], "brake")
            self.assertEqual(result["variables"]["left"], 3)

    def test_compiled_empty_diagnostic(self):
        demo = DEMOS[KEY]
        for inputs, travel, expected, pairs in [
                (demo.inputs, demo.encoder_travel, Result.DONE, [(8, 50), (-6, 50)]),
                (demo.inputs, (), Result.TARGET, [(8, 50)]),
                ({1: (16, repeat(100)), 4: (29, repeat(40))}, (), Result.DONE, []),
                ({1: (16, repeat(0)), 4: (29, repeat(40))}, (), Result.DONE, []),
                ({1: (16, repeat(0)), 4: (16, repeat(40))}, (), Result.NO_COLOR, [])]:
            events, status, _ = simulate(demo.lesson(), inputs=inputs, buttons=demo.buttons,
                                         motor_types=types(PROFILES[KEY]), counts=encoder_counts(travel))
            self.assertEqual(status[-1], expected)
            self.assertEqual([(e[3], e[5]) for e in events if e[0] == "step"], pairs)
