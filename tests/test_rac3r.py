"""The RAC3R Studio lesson on virtual shafts and a simple steering model."""

from math import asin, cos, degrees, pi, radians, tan
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator


SOURCE = Path(__file__).resolve().parents[1] / "robots" / "rac3r" / "remote.py"
PROGRAM = from_python(SOURCE.read_text(encoding="utf8"), wrapper_module="studio")


class Truck(Simulator):
    """Record wheel travel on release, including any steering error there.

    The 16 mm parallel arms are on the positive flank at the starting mark.
    Allow 1 mm of reversal play. The path is a no-slip estimate at the rear
    axle centre, independent of the speed difference between the rear tyres.
    """

    def __init__(self, keys, stop=20, offset=0, fault=None):
        super().__init__({"remote4": keys, "button0": [[0, 0], [stop, 2]]})
        self.position["A"] = offset
        self.yaw = offset * 12 / 20
        self.legs = []
        self.marks = []
        self.fault = fault

    def read(self, kind, port=0):
        value = super().read(kind, port)
        if kind == "degrees" and "B" in self.running:
            if port == "A" and self.fault == "drift":
                return value + 5
            if port == "C" and self.fault == "reverse":
                return -value
            if port == "C" and self.fault == "slow":
                return value / 2
        return value

    def advance(self, seconds):
        before = self.position.copy()
        super().advance(seconds)
        if self.fault in self.position:
            self.position[self.fault] = before[self.fault]
        angle = self.position["A"] * 12 / 20
        self.yaw = max(angle, min(self.yaw, angle + degrees(asin(1/16))))

    def motor(self, ports, speeds, duration, power=False):
        if ports == "A" and ("B" in self.running or "C" in self.running):
            raise AssertionError("steering before rear-wheel brake")
        if ports == "B":
            self.start = self.position.copy()
        super().motor(ports, speeds, duration, power)

    def stop(self, ports):
        if "B" in ports and "B" in self.running:
            left, right = [self.start[p] - self.position[p] for p in "BC"]
            travel = (left + right) / 2 * pi * 43.2 / 360
            curvature = tan(radians(self.yaw)) / 168
            side = (1 - cos(travel * curvature)) / curvature if curvature else 0
            self.legs.append((self.now, left, right, self.yaw, travel, side))
        super().stop(ports)

    def display(self, op, args):
        if op == "led" and args[0] == "green":
            self.marks.append(self.yaw)
        super().display(op, args)


class Remote(TestCase):
    def run_truck(self, truck):
        result = Machine(PROGRAM, truck).run(seconds=94)
        self.assertTrue(result["complete"])
        self.assertEqual(result["led"], "off")
        self.assertFalse(truck.running)
        self.assertTrue(all(truck.stopped[p] == "brake" for p in "ABC"))
        return result

    def test_staggered_buttons_take_the_pair_before_turn_or_trim(self):
        for first, pair in ((1, 5), (3, 5), (2, 8), (4, 8)):
            for gap in (.04, .08, .12):
                with self.subTest(first=first, gap=gap):
                    truck = Truck([[0, 0], [.30, first], [.30 + gap, pair], [1.5, 0]], stop=3)
                    self.run_truck(truck)
                    self.assertEqual(len(truck.legs), 1)
                    stop, b, c, angle, _, _ = truck.legs[0]
                    self.assertAlmostEqual(stop, 1.5, delta=.025)
                    self.assertEqual(b, c)
                    self.assertGreater(b if pair == 5 else -b, 100)
                    self.assertEqual(angle, 0)
                    self.assertEqual(truck.position["A"], 0)

    def test_studio_file_compiles(self):
        compiled = Lesson(PROGRAM).compile()
        self.assertTrue(compiled.startswith(b"LEGO"))

    def test_steering_motor_on_either_rear_port_inhibits_motion(self):
        _, required = Lesson(PROGRAM).robot().compile_with_ports()
        self.assertIsNone(required.mismatch({"A": 8, "B": 7, "C": 7, "4": 33}))
        for swapped in "BC":
            fitted = {"A": 7, "B": 7, "C": 7, "4": 33, swapped: 8}
            self.assertIsNotNone(required.mismatch(fitted))

    def test_brake_monitors_leave_the_spare_port_free(self):
        for steering in "AD":
            for left, right in ("BC", "CB"):
                text = SOURCE.read_text(encoding="utf8")
                for name, old, new in (("STEERING", "A", steering), ("LEFT", "B", left), ("RIGHT", "C", right)):
                    text = text.replace(f'{name} = "{old}"', f'{name} = "{new}"')
                lesson = Lesson(from_python(text, wrapper_module="studio"))
                _, scan = lesson.robot().compile_with_ports()
                fitted = dict.fromkeys("ABCD1234", 126)
                fitted.update({steering: 8, left: 7, right: 7, "4": 33})
                self.assertIsNone(scan.mismatch(fitted))
                for required in (steering, left, right, "4"):
                    self.assertIsNotNone(scan.mismatch({**fitted, required: 126}))

    def test_port_changes_and_duplicate_motor_inhibit(self):
        source = SOURCE.read_text(encoding="utf8")

        def changed(old, new):
            return Lesson(from_python(source.replace(old, new), wrapper_module="studio"))

        for original, invalid in [('STEERING = "A"', 'STEERING = "3"'), ("EYES = 4", "EYES = 5")]:
            with self.assertRaises(ValueError):
                changed(original, invalid).compile()
        inputs = {"remote4": [[0, 0], [.5, 1]], "button0": [[0, 0], [2, 2]]}
        for role, duplicate in [('STEERING = "A"', 'STEERING = "B"'), ('STEERING = "A"', 'STEERING = "C"'),
                                ('RIGHT = "C"', 'RIGHT = "B"')]:
            result = changed(role, duplicate).simulate(inputs, seconds=3)
            self.assertTrue(result["complete"])
            self.assertFalse(any(e[1] == "move" for e in result["events"]))
        remapped = changed('STEERING = "A"', 'STEERING = "D"').simulate(inputs, seconds=3)
        self.assertAlmostEqual(remapped["angles"]["D"], -25)
        self.assertEqual(remapped["angles"]["A"], 0)
        self.assertLess(remapped["angles"]["C"], -200)

    def test_three_powered_courses_after_correcting_different_start_marks(self):
        for offset in (0, 4, -4):
            with self.subTest(offset=offset):
                keys = [[0, 0]]
                if offset:
                    for at in (.4, 1.4):
                        keys.extend([[at, 2 if offset > 0 else 4], [at + .4, 0],
                                     [at + .65, 9], [at + .8, 0]])
                ends = []
                for n, key in enumerate((5, 1, 3, 5) * 3):
                    start = 3 + n * 5.5
                    ends.append(start + 4.2)
                    keys.extend([[start, key], [ends[-1], 0],
                                 [ends[-1] + .85, 9], [ends[-1] + 1.05, 0]])
                truck = Truck(keys, stop=70, offset=offset)
                self.run_truck(truck)
                self.assertEqual(len(truck.legs), 12)
                self.assertEqual(len(truck.marks), 13 + (2 if offset else 0))
                for mark in truck.marks[-13:]:
                    self.assertAlmostEqual(mark, 0, delta=.5)
                for n, (stop, b, c, angle, distance, side) in enumerate(truck.legs):
                    self.assertAlmostEqual(stop, ends[n], delta=.025)
                    self.assertGreater(distance, 300)
                    self.assertLess(max(b, c), 990)
                    sign = (0, -1, 1, 0)[n % 4]
                    if sign:
                        self.assertGreater(sign * (b-c), 130)
                        self.assertGreater(sign * angle, 9)
                        self.assertGreater(sign * side, 30)
                    else:
                        self.assertAlmostEqual(b, c)
                        self.assertLess(abs(side), 10)

    def test_release_during_steering_and_command_change(self):
        truck = Truck([[0, 0], [.5, 1], [.7, 0], [1.5, 9], [1.7, 0], [2, 8], [3, 5], [5, 0]])
        self.run_truck(truck)
        self.assertEqual(len(truck.legs), 1)
        end, left, right, angle, _, _ = truck.legs[0]
        self.assertLess(left, -170)
        self.assertEqual(left, right)
        self.assertAlmostEqual(end, 3, delta=.025)
        self.assertAlmostEqual(angle, 0)

    def test_no_release_or_an_unrecognised_code_cannot_start(self):
        for keys in (5, [[0, 0], [1, 6], [2, 3]], [[0, 0], [1, 1], [1.03, 0]]):
            truck = Truck(keys, stop=4)
            self.run_truck(truck)
            self.assertEqual(truck.legs, [])
        truck = Truck([[0, 0], [1, 1]], stop=100)
        self.run_truck(truck)
        self.assertAlmostEqual(truck.now, 90, delta=.03)
        self.assertEqual(len(truck.legs), 1)
        self.assertAlmostEqual(truck.legs[0][2], 980, delta=6)
        self.assertLess(truck.legs[0][0], 6)

    def test_recovering_a_held_key_cannot_restart_even_after_the_limit(self):
        for gap in (2, 6):
            truck = Truck([[0, 0], [.5, 5], [gap, 0], [gap+.4, 5], [9, 0],
                           [10, 9], [10.3, 0], [11, 5], [12, 0]])
            self.run_truck(truck)
            self.assertEqual(len(truck.legs), 2)
            self.assertLessEqual(truck.legs[0][0], gap + .025)
            self.assertAlmostEqual(truck.legs[1][0], 12, delta=.025)

    def test_trim_saturates_even_after_five_presses(self):
        for key, expected in ((2, -6), (4, 6)):
            keys = [[0, 0]]
            for n in range(5):
                keys.extend([[n+1, key], [n+1.4, 0], [n+1.65, 9], [n+1.8, 0]])
            truck = Truck(keys, stop=7)
            self.run_truck(truck)
            self.assertEqual(truck.legs, [])
            self.assertAlmostEqual(truck.position["A"], expected, delta=.1)

    def test_centre_brakes_during_steering_or_drive_and_at_start(self):
        for stop in (.7, 2):
            truck = Truck([[0, 0], [.5, 3]], stop=stop)
            self.run_truck(truck)
            self.assertAlmostEqual(truck.now, stop, delta=.03)
            self.assertEqual(len(truck.legs), int(stop > 1))
        held = Truck([[0, 0], [1, 5]], stop=0)
        self.run_truck(held)
        self.assertEqual(held.legs, [])
        self.assertLess(held.now, 2.1)

    def test_stalls_slip_wrong_sign_and_steering_drift_stop_the_run(self):
        for fault in ("A", "B", "C", "drift", "reverse", "slow"):
            with self.subTest(fault=fault):
                truck = Truck([[0, 0], [.5, 3], [4, 0], [5, 5]], fault=fault)
                self.run_truck(truck)
                self.assertLess(truck.now, 1.6)
                self.assertEqual(len(truck.legs), int(fault != "A"))
