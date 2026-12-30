"""Independent inventories and branch checks for the EV3Lessons collection."""

from itertools import chain, repeat
from unittest import TestCase

from ev3lessons import COMMUNITY_MODELS, COMMUNITY_PROFILES, Quadcopter
from examples import ev3lessons as e
from examples.__main__ import COLLECTIONS, replay
from examples.catalog import DEMOS
from models import robot_for
from outcomes import Result
from ev3libs.testing import simulate
from tests.test_models import moves
from tests.test_profiles import snippet


class Designs(TestCase):
    def test_inventory_and_motor_masks(self):
        expected = {
            0: "quadcopter",
            1: "im-possible-too",
            2: "roost3r",
            6: ("enterprise discovery droidbot-2 droidbot-jr homi3 endeavour cyberbot nxt-rov3r "
                "nxtbot nxt-driving-base nxt-camp-bot domabot sambot four-wheel-sumo "
                "wytch3 seesaw simple-sugo-standard"),
            7: "cor3 driving-bas3 compact-bot triple-torque flipper-sumo flipper-sumo-core east3r-bunny",
            9: "simple-sugo porter",
        }
        masks = {name: mask for mask, names in expected.items() for name in names.split()}
        self.assertEqual(set(masks), set(COMMUNITY_MODELS))
        self.assertEqual(len(masks), 29)
        self.assertEqual(len(COMMUNITY_PROFILES), 33)
        self.assertEqual(COLLECTIONS["ev3lessons"], COMMUNITY_PROFILES)
        for name, mask in masks.items():
            self.assertEqual(DEMOS[name].lesson().motor_mask, mask, name)
        self.assertEqual(sum(m.kit == "NXT+EV3" for m in COMMUNITY_MODELS.values()), 7)
        self.assertEqual(replay("droidbot-2").image, replay("discovery-dual").image)

    def test_enter_interlocks(self):
        for name in ("cor3", "driving-bas3", "compact-bot", "nxt-camp-bot",
                     "seesaw", "east3r-bunny", "im-possible-too"):
            with self.subTest(name=name):
                self.assertTrue(moves(replay(name).events))
                self.assertFalse(moves(simulate(DEMOS[name].lesson(), buttons=[0])[0]))

    def test_seesaw_legs_stay_between_their_stops(self):
        # By calculation a leg swings from 10° to 65° below level. Set it to 16° for the landing platforms.
        # Forward power pushes it down.
        tilt = snippet(robot_for("seesaw"), ["r.tilt()", "r.tilt(20)", "r.tilt(-20)", "r.tilt(-15)"])
        for events in (replay("seesaw").events, simulate(tilt)[0]):
            legs = {2: 16, 4: 16}
            for port, speed, degrees in moves(events):
                legs[port] += degrees if speed > 0 else -degrees
                self.assertTrue(10 < legs[port] < 65, (port, legs))
            self.assertEqual(legs, {2: 16, 4: 16})
        self.assertEqual([m[0] for m in moves(simulate(tilt)[0])], [2, 2, 2, 2, 4, 4, 4, 4])

    def test_single_remote_sample_and_idle(self):
        for name in ("wytch3", "porter", "flipper-sumo"):
            self.assertFalse(moves(replay(name, keys=[0]).events))
            with self.assertRaisesRegex(ValueError, "one remote"):
                replay(name, keys=[5, 9])
        self.assertEqual(moves(replay("porter", keys=[9]).events), [(1, 15, 15), (1, -15, 15)])
        self.assertEqual(moves(replay("porter", keys=[5]).events), [(8, 15, 90)])
        self.assertEqual(moves(replay("flipper-sumo", keys=[5]).events), [(6, 15, 45)])

    def test_balance_of_mixer_and_no_motor_commands(self):
        run = replay("quadcopter")
        self.assertFalse(any(e[0] in ("stop", "step", "time", "step_sync", "sync") for e in run.events))
        self.assertEqual([row[1:3] for row in run.data.rows], [(5, 0), (-5, 0), (0, 5), (0, -5), (0, 0)])
        for row in run.data.rows:
            self.assertEqual((sum(row[3:5]), sum(row[5:])), (40, 40))
        with self.assertRaises(ValueError):
            Quadcopter().drive(0.1)
        with self.assertRaises(ValueError):
            Quadcopter().motor("A", seconds=0.1)

    def test_independent_bumpers_and_sensor_substitution(self):
        for front, rear, speeds in ((0, 0, []), (0, 100, [15]), (100, 0, [-15]), (100, 100, [])):
            events, _, data = simulate(e.nxtbot(), inputs={1: (1, [front]), 2: (16, [rear])})
            self.assertEqual([m[1] for m in moves(events)], speeds)  # away from the end that was hit
            self.assertEqual(data.rows[0][1:], (front // 100, rear // 100))
        events, status, data = simulate(e.cyberbot(), inputs={1: (1, [0]), 3: (2, [40])})
        self.assertFalse(moves(events))
        self.assertEqual(status[2:], [3, Result.NO_COLOR])
        self.assertFalse(data.complete)

    def test_stopping_and_line_direction(self):
        self.assertEqual([r[-1] for r in replay("homi3").data.rows], [0, 30, 55, -10, -55])
        self.assertFalse(moves(simulate(e.droidbot_jr(), inputs={4: (33, [25])})[0]))
        self.assertEqual([m[1] for m in moves(replay("droidbot-jr").events)], [-15, -15])  # the sensor looks backwards
        self.assertFalse(moves(simulate(e.roost3r(), inputs={4: (33, [26])})[0]))

    def test_endeavour_approaches_and_brakes_for_each_stop(self):
        for contact, mm in ((100, 300), (0, 2550), (0, 200)):
            for initial_clear in (False, True):
                with self.subTest(contact=contact, mm=mm, initial_clear=initial_clear):
                    contacts = [0, contact] if initial_clear else [contact]
                    distances = [201, mm] if initial_clear else [mm]
                    events, status, data = simulate(e.endeavour(), inputs={
                        1: (16, contacts), 4: (30, distances),
                    }, motor_types={0: 126, 3: 126})
                    self.assertEqual(status[-1], Result.DONE)
                    self.assertEqual([r[1:] for r in data.rows],
                                     list(zip([p // 100 for p in contacts], distances)))
                    motion = ([("sync", 0, 6, 15, 0, 150, 1)] if initial_clear else [])
                    self.assertEqual([a for a in events if a[0] in ("sync", "stop", "show")],
                                     motion + [("stop", 0, 15, 1), ("show", "Stop", 0, contact // 100, mm),
                                               ("stop", 0, 15, 0)])

    def test_endeavour_remapped_timeout_and_sensor_errors(self):
        lesson = e.endeavour(left_motor="D", right_motor="B", tool_motor=None,
                             touch=2, gyro=None, ultrasonic=1)
        events, status, data = simulate(lesson, inputs={2: (16, [0] * 5), 1: (30, [201] * 5)},
                                        motor_types={0: 126, 2: 126, 3: 7})
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual([r[1:] for r in data.rows], [(0, 201)] * 5)
        self.assertEqual([a for a in events if a[0] in ("sync", "stop", "show")],
                         [("sync", 0, 10, 15, 0, 150, 1)] * 5 +
                         [("stop", 0, 15, 1), ("show", "Approach timeout", 0), ("stop", 0, 15, 0)])

        for inputs, port, reason in (
            ({2: (126, []), 1: (30, [500])}, 2, Result.NO_TOUCH),
            ({2: (16, [0]), 1: (33, [])}, 1, Result.WRONG_SENSOR),
            ({2: (16, [0, 0]), 1: (30, chain([500], repeat(-1)))}, 1, Result.INVALID_SAMPLE),
        ):
            with self.subTest(reason=reason):
                events, status, data = simulate(lesson, inputs=inputs, motor_types={3: 7})
                self.assertEqual(status[2:], [port, reason])
                self.assertFalse(data.complete)
                self.assertEqual(moves(events), [(10, 15, 150)] if reason == Result.INVALID_SAMPLE else [])
                self.assertIn(("stop", 0, 15, 0), events)

    def test_ring_edge_precedes_tool_and_motion(self):
        self.assertEqual(moves(replay("triple-torque").events),
                         [(6, 15, 60)] * 4 + [(6, 12, 24)] * 3 +
                         [(1, 15, 5), (1, 15, 5), (1, -15, 10)] + [(6, -12, 84)] * 3)
        for a, b, mm, button, expected in ((60, 30, 100, 2, [(6, -12, 84)] * 3),
                                           (30, 60, 2550, 2, [(6, -12, 84)] * 3),
                                           (30, 30, 2550, 2, []), (30, 30, 100, 0, []),
                                           (30, 30, 50, 2, [])):
            inputs = {1: (29, [a, 20, 20, 20]), 3: (29, [b, 20, 20, 20]), 4: (30, [mm])}
            events, _, _ = simulate(e.triple_torque(), inputs=inputs, buttons=[button])
            self.assertEqual(moves(events), expected)
        events, _, _ = simulate(e.flipper_sumo(), inputs={3: (29, [60]), 4: (33, [9])})
        self.assertEqual(moves(events), [(6, -15, 45)])
        self.assertEqual(moves(replay("simple-sugo").events), [(9, -15, 60)])
        self.assertEqual(moves(replay("four-wheel-sumo").events), [(6, -15, 45)])

    def test_paired_ultrasonic_ambiguous_and_no_echo(self):
        for left, right in ((400, 400), (350, 400), (119, 400), (2550, 150), (150, 2550), (150, 200)):
            events, _, _ = simulate(e.sambot(), buttons=[2], inputs={2: (30, [left]), 4: (30, [right])})
            self.assertEqual(moves(events), [])
