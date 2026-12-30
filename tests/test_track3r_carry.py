"""Run the Studio file against simulated motors and an independent, level-floor load model."""
from math import cos, dist, radians, sin
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson, Machine, Simulator
from ev3libs.language import from_python


FILE = Path(__file__).resolve().parents[1] / "robots/track3r/carry.py"
# Quiet, approach, grip, beacon off, carry, turn, carry, stop, release and clear.
TRIP = [[0, 0], [.5, 5], [3, 0], [3.3, 9], [3.7, 0], [4, 5], [5.5, 1],
        [7.5, 5], [9, 0], [9.3, 4], [9.9, 0], [10.2, 8], [12.7, 0]]


def lesson(source):
    return Lesson(from_python(source, wrapper_module="studio"))


def run(keys, stop=35, device=Simulator, program=None):
    sample = device({"remote4": keys, "button0": [[0, 0], [stop, 2]]})
    return Machine(program or lesson(FILE.read_text()).program, sample).run(35)


def movements(result):
    return [e for e in result["events"] if e[1] == "move"]


def delivered(result, turn, width=122, mass=.008, normal=.10, floor=.20):
    """Estimate transfer only if a loose block fits, gets squeezed and stays gripped.

    The level-plate assumptions use the measured nominal endpoints from
    cad/lessons/geometry/models/track3r/check_claw.py. Effective rolling radius
    20 mm, track separation 176 mm. No lateral slip of the chassis. Dry jaw
    friction 0.35, acceleration ≤2 m/s² and ≤10 rad/s² at the block.
    """
    x = y = yaw = shaft = 0
    pickup = block = (197.4, 9)
    mark = (pickup[0] + 91, pickup[1] + turn*43)
    grasped = released = False

    def jaws():
        # Axle centre to tooth centre, then 9 mm towards the robot's right.
        return (x + 134.4*cos(yaw) - 9*sin(yaw), y + 134.4*sin(yaw) + 9*cos(yaw))

    for _, _, ports, speeds, duration in movements(result):
        if ports == "A":
            shaft += 10 * speeds[0] * duration
            if shaft == 10 and dist(block, jaws()) < 5 and width < 130.68:
                grasped = 4 < width - 111.66 < 17
            elif shaft == 0 and grasped and width < 130.68:
                grasped, released = False, True
            else:
                return False
            continue

        left, right = [20*radians(10*v*duration) for v in speeds]
        angle = (left - right)/176
        path = (left + right)/2
        if angle:
            x += path/angle * (sin(yaw + angle) - sin(yaw))
            y += path/angle * (cos(yaw) - cos(yaw + angle))
        else:
            x += path*cos(yaw)
            y += path*sin(yaw)
        yaw += angle
        if grasped:
            # Floor drag, acceleration and a conservative extra yaw moment
            # about the block's centre, shared between the two contact faces.
            drag = mass*9.81*floor
            torque = drag*.069 + mass*(.123**2 + .060**2)/12 * 10
            demand = drag + mass*2 + (torque/.053 if angle else 0)
            if demand > 2*normal*.35:
                return False
            block = jaws()
        if released and max(left, right) >= 0:
            return False

    # Both 20 mm jaw overhang and 30 mm half-depth must clear on retreat.
    return (released and not grasped and dist(block, mark) < 6
            and yaw*turn > radians(10) and dist(jaws(), block) > 55)


class Carry(TestCase):
    def test_program_and_repeatable_delivery(self):
        robot = lesson(FILE.read_text()).robot()
        image, ports = robot.compile_with_ports()
        self.assertEqual(image[:4], b"LEGO")
        self.assertEqual(robot.motor_mask, 7)
        self.assertEqual(set(ports.devices), set("ABC4"))
        self.assertEqual(ports.pairs, {("B", "C")})
        self.assertEqual(ports.devices["4"], (33,))
        for turn in (1, -1, 1):
            keys = [[t, 3 if key == 1 and turn < 0 else key] for t, key in TRIP]
            data = run(keys, 13)
            self.assertTrue(data["complete"])
            self.assertEqual(data["angles"]["A"], 0)
            self.assertTrue(delivered(data, turn))
            self.assertFalse(delivered(data, turn, normal=.06))  # insufficient in a turn
            self.assertFalse(delivered(data, turn, width=110))
            self.assertFalse(delivered(data, turn, width=132))
            self.assertFalse(delivered(data, turn, mass=.025))
            self.assertEqual([e[3] for e in movements(data) if e[2] == "A"], [[8], [-8]])
            self.assertIn(["stop", "A", "hold"], [e[1:] for e in data["events"]])

    def test_disabled_motor_or_missing_stage_fails_the_mission(self):
        for skip in ("A", "BC"):
            class Disconnected(Simulator):
                def motor(self, ports, *args, **kwargs):
                    if ports != skip:
                        super().motor(ports, *args, **kwargs)

            result = run(TRIP, device=Disconnected)
            self.assertTrue(result["complete"])
            self.assertLess(result["seconds"], 4)
            self.assertFalse(delivered(result, 1))
        for key in (9, 5, 1, 4, 8):
            with self.subTest(skip=key):
                self.assertFalse(delivered(run([[t, 0 if k == key else k] for t, k in TRIP]), 1))

    def test_release_must_be_deliberate_and_neutral_stops(self):
        data = run([[0, 0], [.4, 9], [.9, 0], [1.2, 5], [1.3, 0], [1.6, 4],
                    [1.8, 0], [2, 4], [2.2, 8], [2.5, 0]])
        self.assertEqual([e[3] for e in movements(data)], [[8], [12, 12]])
        self.assertEqual(data["angles"]["A"], 10)
        self.assertLess(data["seconds"], 8)
        self.assertEqual(data["led"], "off")
        self.assertTrue(data["complete"])
        self.assertLessEqual(movements(data)[-1][4], .15)

    def test_start_interlock_stop_and_deadline(self):
        for held in (9, 5, 4, 1, 8):
            self.assertFalse(movements(run([[0, held]])))
        self.assertFalse(movements(run(TRIP, stop=.2)))
        self.assertFalse(movements(run(TRIP, program=lesson(
            FILE.read_text().replace('JAWS = "A"', 'JAWS = "B"')).program)))
        held = run([[0, 0], [.3, 9], [1, 5]])
        self.assertTrue(held["complete"])
        self.assertLessEqual(held["seconds"], 30.3)
        self.assertEqual(held["angles"]["A"], 10)
        self.assertEqual([e[2] for e in movements(held)].count("A"), 1)
        self.assertEqual(held["led"], "off")

    def test_encoder_error_and_jam_stop_further_motion(self):
        for port, error in (("A", 2), ("A", -2), ("B", -18), ("C", -18)):
            class BadReading(Simulator):
                def read(self, kind, which=0):
                    value = super().read(kind, which)
                    if kind == "degrees" and which == port and value > 0:
                        return value + error
                    return value

            result = run(TRIP, device=BadReading)
            self.assertTrue(result["complete"])
            self.assertLess(result["seconds"], 4)
            self.assertEqual(len(movements(result)), 11 if port == "A" else 1)

    def test_direct_drive_after_beacon_and_release_near_timeout(self):
        data = run([[0, 0], [.3, 9], [.8, 5], [1, 0], [5.6, 4], [6.2, 8], [6.4, 0]], stop=7)
        self.assertEqual([e[3] for e in movements(data)], [[8], [12, 12], [-8], [-12, -12]])
        self.assertEqual(data["angles"]["A"], 0)

    def test_two_strokes_use_the_same_open_reference(self):
        data = run(TRIP + [[13+t, key] for t, key in TRIP], stop=26)
        self.assertTrue(data["complete"])
        self.assertEqual([e[3] for e in movements(data) if e[2] == "A"], [[8], [-8]]*2)
        self.assertEqual(data["angles"]["A"], 0)
        self.assertTrue(delivered({"events": [e for e in data["events"] if e[0] >= 13]}, 1))
