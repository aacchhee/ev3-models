"""Floor exercises with a stationary cardboard target. No brick connection."""
from math import cos, pi, radians, sin, tan
from pathlib import Path
from unittest import TestCase

from ev3libs import Lesson
from ev3libs.language import from_python
from ev3libs.machine import Machine, Simulator
from ev3libs.testing import simulate
from examples.catalog import DEMOS
from outcomes import Result
from tests.test_models import moves

TORQUE, CORE, SAM = "triple-torque", "flipper-sumo-core", "sambot"
ROOT = Path(__file__).resolve().parents[1]


def program(name):
    source = (ROOT / "robots" / name / "ring.py").read_text(encoding="utf8")
    return Lesson(from_python(source, wrapper_module="studio"))


class Lane(Simulator):
    """Compute echoes from travel and yaw. Model a 10° half cone and a distant backdrop.

    The range origin is calibrated on the floor. Straight motion is projected
    onto the target normal. Slippage here concerns translation only.
    """

    def __init__(self, name, distance, bearing=0, slip=0, disabled=False):
        super().__init__()
        self.name, self.distance, self.bearing = name, distance, bearing
        self.yaw, self.slip, self.disabled = 0, slip, disabled
        self.lift, self.forward, self.clearance = 0, 0, []
        self.strokes = []

    def read(self, kind, port=0):
        if kind == "button":
            return 2
        if kind == "reflection":
            return 25
        if kind != "distance":
            return super().read(kind, port)
        if self.name != SAM:
            return round(self.distance)
        # Ultrasonic mouths 128 mm apart, 90 mm ahead of axle. Target width 136 mm.
        yaw = radians(self.bearing - self.yaw)
        centre = (self.distance + 90) * sin(yaw)
        lateral = abs(centre - (64 if port == 2 else -64))
        echo = (self.distance + 90) * cos(yaw) - 90
        return round(echo) if lateral <= 68 + echo * tan(radians(10)) else 800

    def motor(self, ports, speeds, duration, power=False):
        super().motor(ports, speeds, duration, power)
        if self.disabled:
            return
        angle = speeds[0] * 10 * duration
        if ports == "A":
            self.lift += angle * (-1 if self.name == CORE else 1)
            self.clearance.append((self.distance, self.lift))
        elif speeds[0] == -speeds[1]:
            self.yaw -= angle * 37 / 120
        else:
            travel = angle * pi * (37 if self.name == SAM else 56) / 360
            travel *= (1-self.slip) / (3 if self.name == TORQUE else 1)
            self.strokes.append(travel)
            self.distance -= travel * cos(radians(self.bearing - self.yaw))
            self.forward = max(self.forward, sum(self.strokes))


class RingMissions(TestCase):
    def run_lane(self, lane):
        lesson = program(lane.name)
        self.assertTrue(lesson.compile().startswith(b"LEGO"))
        result = Machine(lesson.program, lane).run(60)
        self.assertTrue(result["complete"])
        self.assertFalse(lane.running)
        return lane

    def test_fork_entry_lift_reset_and_escape(self):
        for name, rise in ((TORQUE, 10), (CORE, 15)):
            for slip in (0, .05, .12):
                lane = self.run_lane(Lane(name, 200, slip=slip))
                self.assertGreater(lane.forward, 145)
                self.assertAlmostEqual(lane.lift, 0)
                self.assertAlmostEqual(max(a for _, a in lane.clearance), rise)
                for gap, _ in lane.clearance:
                    # Calibrated first-entry range 60 ± 2 mm, 36 mm deep pocket.
                    self.assertTrue(5 <= 58-gap <= 62-gap <= 19)
                self.assertLess(sum(lane.strokes[-3:]), -35)
            self.assertFalse(self.run_lane(Lane(name, 200, disabled=True)).clearance)

    def test_single_box_at_two_distances(self):
        for distance in (140, 210):
            for bearing in (-16, 0, 16):
                with self.subTest(distance=distance, bearing=bearing):
                    lane = self.run_lane(Lane(SAM, distance, bearing=bearing, slip=.08))
                    self.assertAlmostEqual(lane.yaw, bearing, delta=.1)
                    self.assertTrue(53 <= lane.distance <= 60)
                    self.assertGreater(lane.forward, distance-61)
                    self.assertGreater(64-lane.distance, 3)  # scoop overlap
                    # Nearest wire 9 mm behind the tips. Allow 8 mm of range bias.
                    self.assertGreater(lane.distance - 52 + 9, 9)
                    self.assertEqual(self.run_lane(Lane(SAM, distance, bearing, disabled=True)).forward, 0)

    def test_no_arm_no_motion(self):
        for name in (SAM, CORE, TORQUE):
            lesson = DEMOS[name].lesson()
            events, status, _ = simulate(lesson, inputs=DEMOS[name].inputs, buttons=[0]*25)
            self.assertEqual(status[-1], Result.DONE)
            self.assertFalse(moves(events))

    def test_no_wall_pursuit_or_missing_echo(self):
        for a, b in ((180, 180), (180, 800), (800, 180), (2550, 180),
                     (180, 2550), (180, 300), (300, 180)):
            events, _, _ = simulate(DEMOS[SAM].lesson(), buttons=[2],
                                    inputs={2: (30, [a]*8), 4: (30, [b]*8)})
            self.assertFalse([e for e in events if e[0] == "step_sync" and e[4] == 0])

    def test_target_loss_jump_or_stall_inhibits_lift(self):
        for name in (CORE, TORQUE):
            for bad in (250, 150, 0, 2550):
                inputs = {1: (29, [25]*3), 3: (29, [25]*3), 4: (30, [150, bad])}
                events, _, _ = simulate(DEMOS[name].lesson(), inputs=inputs, buttons=[2])
                self.assertEqual(len(moves(events)), 1)
                self.assertEqual(moves(events)[0][0], 6)

    def test_edges_during_engagement(self):
        for name, edges, amount in ((CORE, [3], 8), (TORQUE, [1, 3], 5)):
            for edge in edges:
                demo = DEMOS[name]
                inputs = dict(demo.inputs)
                inputs[edge] = (29, [25]*9 + [60, 20, 20, 20])
                events, status, _ = simulate(demo.lesson(), inputs=inputs, buttons=[2])
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual([a for mask, speed, a in moves(events) if mask == 1], [amount, amount])
                self.assertLess(moves(events)[-1][1], 0)
                inputs[edge] = (29, [60, 20, 20, 20])
                inputs[4] = (30, [2550])
                events, _, _ = simulate(demo.lesson(), inputs=inputs, buttons=[2])
                self.assertEqual(len(moves(events)), 3)
                self.assertTrue(all(speed < 0 for _, speed, _ in moves(events)))

    def test_deep_border_and_uncleared_floor(self):
        class Border(Lane):
            def read(self, kind, port=0):
                if kind == "reflection":
                    return 80 if port == edge and depth + sum(self.strokes) >= 0 else 25
                return super().read(kind, port)

        for name, edge in ((CORE, 3), (TORQUE, 3), (TORQUE, 1)):
            for depth in (50, 95, 500):
                lane = Border(name, 2550, slip=.10)
                self.run_lane(lane)
                self.assertTrue(all(d < 0 for d in lane.strokes))
                expected = 11 if depth == 500 else 8 if depth == 95 else (5 if name == TORQUE else 4)
                self.assertEqual(len(lane.strokes), expected)
                self.assertEqual(depth + sum(lane.strokes) >= 0, depth == 500)
                dark = [25]*13
                inputs = {1: (29, dark), 3: (29, dark), 4: (30, [2550])}
                inputs[edge] = (29, [80]*len(lane.strokes) + [80 if depth == 500 else 25])
                events, _, _ = simulate(DEMOS[name].lesson(), inputs=inputs, buttons=[2])
                self.assertEqual(len(moves(events)), len(lane.strokes))
                self.assertEqual(("led", 2) in events, depth == 500)

    def test_one_stale_eye_and_failed_scan(self):
        class Echoes(Lane):
            def read(self, kind, port=0):
                return next(streams[port]) if kind == "distance" else super().read(kind, port)

        for pairs, advances in (
                ([(180, 180)]*2, 0), ([(180, 800)]*2, 0), ([(800, 180)]*3, 0),
                ([(210, 210), (800, 130), (130, 800)], 0),
                ([(180, 180), (800, 160), (160, 800), (160, 160), (148, 160)], 1),
                ([(180, 180), (800, 160), (160, 800), (160, 160), (160, 154)], 1)):
            inputs = {2: (30, [a for a, _ in pairs]), 4: (30, [b for _, b in pairs])}
            streams = {p: iter(seq) for p, (_, seq) in inputs.items()}
            lane = self.run_lane(Echoes(SAM, 180))
            self.assertAlmostEqual(lane.yaw, 0)
            self.assertEqual(len(lane.strokes), advances)
            events, _, _ = simulate(DEMOS[SAM].lesson(), inputs=inputs, buttons=[2])
            turns = [e for e in events if e[0] == "step_sync" and e[4]]
            self.assertEqual(sum(e[4]*e[5] for e in turns), 0)
            self.assertEqual(len(moves(events))-len(turns), advances)
