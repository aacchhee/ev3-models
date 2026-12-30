"""Check the 31313 bonus model wiring and student-visible outcomes in memory."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from examples import robots, robotsquare as sq
from examples.__main__ import main, replay
from examples.catalog import DEMOS
from examples.encoder_samples import encoder_counts, rac3r_travel
from models import robot_for
from outcomes import Result
from robotsquare import BONUS_MODELS, El3ctricGuitar, Rac3r, Wack3m
from ev3libs.testing import simulate
from tests.test_models import moves
from tests.test_profiles import snippet


CAD = Path(__file__).parents[1] / "cad/bonus/geometry/models"


class BonusBuilds(TestCase):
    def test_collection_and_output_masks(self):
        expected = {0: "el3ctric-guitar", 1: "mr-b3am wack3m",
                    6: "ev3d4 ev3meg sh3ll-game",
                    7: "rac3r robodoz3r bobb3e dinor3x kraz3 plott3r"}
        masks = {name: mask for mask, names in expected.items() for name in names.split()}
        self.assertEqual(set(masks), set(BONUS_MODELS))
        with patch("sys.argv", ["examples", "robotsquare"]), redirect_stdout(StringIO()) as out:
            main()
        listing = out.getvalue()
        self.assertIn("OFFLINE", listing)
        self.assertEqual(listing.count("31313"), 12)
        for name, model in BONUS_MODELS.items():
            self.assertIn(name, listing)
            self.assertEqual(DEMOS[model.lesson].lesson().motor_mask, masks[name])
        for name, alias in (("dinor3x", "dinosaur"), ("el3ctric-guitar", "guitar"), ("ev3d4", "droid")):
            self.assertEqual(replay(name).image, replay(alias).image)
        with self.assertRaises(ValueError):
            El3ctricGuitar().motor("D", degrees=15)

    def test_steered_truck_and_stall(self):
        for key, sign in ((1, -1), (3, 1)):
            run = replay("rac3r", keys=[key])
            steps = [e for e in run.events if e[0] == "step"]
            self.assertEqual([(e[2], e[3], e[5]) for e in steps],
                             [(1, sign * 12, 25)] + ([(1, 12, 25)] if key == 1 else
                                                     [(1, -12, 37), (1, 12, 12)]))
            self.assertEqual([e[2:6] for e in run.events if e[0] == "sync"], [(6, -24, sign * 16, 160)] * 23)
            for held in (0, 1, 4):
                command = [0, key] + [key] * held + [0]
                events, status, _ = simulate(sq.rac3r(), inputs={4: (33, command)},
                                             counts=encoder_counts(rac3r_travel(key, held)))
                self.assertEqual(status[-1], Result.DONE)
                self.assertEqual(sum(e[0] == "sync" for e in events), held)
                self.assertIn(("stop", 0, 7, 0), events)
        for key, speed in ((5, -24), (8, 24)):
            self.assertEqual(moves(replay("rac3r", keys=[key]).events), [(6, speed, 160)] * 23)
        with self.assertRaises(ValueError):
            Rac3r().steer(-16)
        with self.assertRaises(TypeError):
            Rac3r().drive(0.2, turn=50)
        with self.assertRaises(ValueError):
            robot_for("rac3r")().bend(26)
        events, status, data = simulate(sq.rac3r(), inputs={4: (33, [0, 1])}, counts=lambda i, t: 0)
        self.assertNotEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(1, -12, 25)])
        self.assertIn(("stop", 0, 7, 0), events)
        self.assertFalse(data.complete)
        for key in (1, 3, 5, 8):
            self.assertFalse(moves(simulate(sq.rac3r(), inputs={4: (33, [key])})[0]))

    def test_only_the_truck_has_its_new_direction_and_steering_commands(self):
        other = robot_for("formula-ev3")
        self.assertEqual(other.ratio, 1)
        self.assertFalse({"mark_straight", "steer_to", "road_step"}.intersection(other.api()))

    def test_rac3r_roles_and_angle_limit(self):
        cls = robot_for("rac3r", roles={"steering": "D", "infrared": 1})
        program = snippet(cls, ["r.mission()"])
        events, status, _ = simulate(program, inputs={1: (33, [0, 1, 1, 0])},
                                     counts=encoder_counts(rac3r_travel(1, 1), cls.connections))
        self.assertEqual(status[-1], Result.DONE)
        self.assertEqual(moves(events), [(8, -12, 25), (6, -24, 160), (8, 12, 25)])
        for bad in ({"left": "C"}, {"steering": "4"}, {"infrared": "D"}, {"right": None}):
            with self.assertRaises(ValueError):
                robot_for("rac3r", roles=bad)
        with self.assertRaises(ValueError):
            snippet(cls, ["r.steer_to(10)"])
        with self.assertRaises(ValueError):
            snippet(cls, ["r.mark_straight()", "r.steer_to(26)"])

    def test_truck_polarity_and_linkage(self):
        # In this model +X is the truck's left, +Y down and -Z toward the sensor.
        rows = [line.split() for line in (CAD / "rac3r/model.ldr").read_text().splitlines() if line.startswith("1 ")]
        def points(part):
            return [[float(x) for x in r[2:14]] for r in rows if r[14] == part + ".dat"]
        sensor, = points("95654")
        self.assertEqual((sensor[2], -sensor[11]), (-90, -1))
        # Positive large motor rotation is around local -X. At the bottom of
        # a direct wheel the surface then goes toward -Z and the body toward +Z.
        rear = points("95658")
        self.assertEqual([m[:3] for m in rear], [[80, 40, 330], [-80, 40, 330]])
        self.assertTrue(all(m[3::3] == [1, 0, 0] for m in rear))
        shafts = points("55013")
        self.assertEqual([m[:3] for m in shafts], [[-102, 40, 330], [102, 40, 330]])
        self.assertEqual([m[3::3] for m in shafts], [[-1, 0, 0], [1, 0, 0]])
        rims = [m for m in points("56145") if m[2] == 330]
        self.assertEqual([m[:3] for m in rims], [[-170, 40, 330], [170, 40, 330]])
        self.assertEqual([m[5::3] for m in rims], [[-1, 0, 0], [1, 0, 0]])
        tyres = points("44309")
        self.assertEqual([(t[0], t[1], t[2]) for t in tyres],
                         [(x, 40, z) for z in (-90, 330) for x in (-170, 170)])
        self.assertEqual(robot_for("rac3r").ratio, -1)
        # Clockwise A is +Z. Knobs reverse it. The pinion contacts at
        # +Y and the driven bevel at +Z. Both teeth move left, so the
        # output turns about +Y and the front of a tyre moves right.
        self.assertEqual(points("99455")[0][5::3], [0, 0, 1])
        self.assertEqual([p[:3] for p in points("32072")], [[0, 0, -30], [40, 0, -30]])
        self.assertEqual(points("6589")[0][:3], [40, 0, -63])
        self.assertEqual(points("32198a")[0][:3], [40, 17, -90])
        self.assertIn([40, 50, -50], [p[:3] for p in points("43093")])
        self.assertIn([0, 60, -50], [p[:3] for p in points("41239")])

    def test_vehicle_keys(self):
        for name, angle in (("robodoz3r", 15), ("bobb3e", 40)):
            self.assertEqual(moves(replay(name, keys=[9]).events), [(1, 15, angle), (1, -15, angle)])
            # The sensor end is the front, against the motors' positive direction.
            self.assertEqual(moves(replay(name, keys=[5]).events), [(6, -15, 200)])
            self.assertEqual(moves(replay(name, keys=[8]).events), [(6, 15, 200)])
        self.assertEqual(moves(replay("kraz3", keys=[5]).events), [(6, -15, 200)])
        for name in ("robodoz3r", "bobb3e", "rac3r", "kraz3"):
            self.assertFalse(moves(replay(name, keys=[0]).events))
        for hit, shade in ((100, 3), (0, 5)):
            inputs = {1: (16, [hit]), 3: (29, [shade]), 4: (33, [9])}
            self.assertFalse(moves(simulate(sq.kraz3(), inputs=inputs)[0]))

    def test_forward_is_toward_the_infrared_sensor(self):
        """A large motor turns its hub about its own -x axis. LDraw's y points down."""
        # BOBB3E has one pair of gears between motor and track. Its left motor is B when you
        # stand behind the screen, C is the left motor of the others.
        for name, meshes, left in (("bobb3e", 1, "B"), ("robodoz3r", 0, "C"), ("kraz3", 0, "C"), ("ev3d4", 0, "C"),
                                   ("ev3meg", 0, "C")):
            with self.subTest(robot=name):
                rows = [line.split() for line in (CAD / name / "model.ldr").read_text(encoding="utf8").splitlines()]
                def placed(part):
                    return [[float(v) for v in row[2:14]] for row in rows if row[:1] == ["1"] and row[14] == part]
                (sensor,), motors = placed("95654.dat"), placed("95658.dat")
                self.assertEqual(sorted(motor[0] for motor in motors), {"ev3d4": [-140, 140], "ev3meg": [-80, 80]}.get(name, [-60, 60]))
                looks = -sensor[11]  # The lenses are on the -z side of the part.
                for motor in motors:
                    rolls = motor[3] * (-1) ** meshes
                    self.assertLess(rolls * looks, 0)
                cls = robot_for(name)
                self.assertEqual((cls.ratio, cls()._ports[0]), (-1, {"B": 2, "C": 4}[left]))
                events, _, _ = simulate(snippet(cls, ["r.move(0.2, speed=15, turn=50)", "r.go()", "r.drive(0.2)"]))
                # A left bend slows the left motor. The brick slows C at a plus turn and B at a minus turn.
                bend = {"B": -50, "C": 50}[left]
                self.assertEqual([e[3:5] for e in events if e[0] == "sync"], [(-15, bend), (-15, 0), (25, 0)])

    def test_dinor3x_walks_toward_its_head(self):
        """The foot that carries moves with the lower end of its crank, as a wheel would."""
        rows = [line.split() for line in (CAD / "dinor3x/model.ldr").read_text(encoding="utf8").splitlines()]
        sensor = next(row for row in rows if row[:1] == ["1"] and row[14] == "95654.dat")
        motors = [row for row in rows if row[:1] == ["1"] and row[14] == "95658.dat"]
        self.assertEqual(sorted(float(row[2]) for row in motors), [-60, 60])
        for row in motors:
            self.assertLess(float(row[5]) * -float(sensor[13]), 0)
        # One side ahead turns away from it. The brick reverses C at 200 and B at -200.
        for key, expected in ((5, (-20, 0)), (8, (20, 0)), (1, (-20, 200)), (3, (-20, -200))):
            events, _, _ = simulate(robots.dinosaur(), inputs={1: (16, [0]), 4: (33, [key] + [0] * 9)})
            self.assertEqual([e[3:5] for e in events if e[0] == "sync"], [expected])

    def test_dinor3x_opens_its_jaw_downwards(self):
        """A positive turn is clockwise when you look at the hub, which is on the -z side of the medium motor."""
        rows = [line.split() for line in (CAD / "dinor3x/model.ldr").read_text(encoding="utf8").splitlines()]
        def at(name):
            row, = [row for row in rows if row[:1] == ["1"] and row[14] == name]
            return [float(v) for v in row[2:5]], [float(v) for v in row[5:14]]
        (motor, turn), (pinion, _), (gear, _) = at("99455.dat"), at("6589.dat"), at("32198a.dat")
        axis = turn[2], turn[5], turn[8]
        self.assertEqual((axis, pinion[:2], gear[1]), ((0, 0, -1), motor[:2], motor[1]))
        # The pinion meets the bigger gear beside its own shaft, at the rear rim. LDraw's y points down.
        self.assertLess(pinion[2], gear[2])
        front = -axis[2] * (gear[0] - pinion[0])
        # The jaw hangs in front of the shaft, at the same height.
        jaw = [float(row[4]) for row in rows if row[14:] == ["32184.dat"] and abs(float(row[3]) - gear[1]) < 10]
        self.assertEqual([round(z) for z in sorted(jaw)], [280, 280, 360, 360])
        self.assertLess(gear[2], min(jaw))
        events, _, _ = simulate(snippet(robot_for("dinor3x"), ["r.open_jaw()", "r.close_jaw()"]))
        opens, closes = (e[3] for e in events if e[0] == "step" and e[2] == 1)
        self.assertGreater(opens * front, 0)
        self.assertLess(closes * front, 0)

    def test_kraz3_follows_a_line_with_its_rear_sensor_ahead(self):
        rows = [line.split() for line in (CAD / "kraz3/model.ldr").read_text(encoding="utf8").splitlines()]
        spot = {row[14]: float(row[4]) for row in rows if row[:1] == ["1"]}
        # The motors turn at z = 0. The infrared sensor looks to +z, the colour sensor stands at -z.
        self.assertLess(spot["95650.dat"], spot["95658.dat"])
        for name, reading, expected in (("kraz3", 20, (25, 50)), ("kraz3", 45, (25, 0)), ("ev3meg", 45, (-25, 0))):
            events, _, _ = simulate(snippet(robot_for(name), ["r.follow_line(0.2)"]), inputs={3: (29, [reading])})
            self.assertEqual([e[3:5] for e in events if e[0] == "sync"], [expected])

    def test_proximity_overrides_turn_and_bad_reading_stops(self):
        run = replay("ev3meg")
        self.assertEqual([e[4] for e in run.events if e[0] == "sync"], [0, 60, -20, -60])
        self.assertIn(("show", "Obstacle", 0, 25), run.events)
        events, status, data = simulate(sq.ev3meg(), inputs={3: (29, [30]), 4: (30, [500])})
        self.assertFalse(moves(events))
        self.assertEqual(status[2:], [4, Result.WRONG_SENSOR])
        self.assertFalse(data.complete)

    def test_beam_count_and_bounded_feed(self):
        for values, buttons, count, label in (([39], [2], 0, "Feed steps"),
                                               ([40], [0], 0, "Paused"),
                                               ([50, 50, 10], [2, 2], 2, "Feed steps"),
                                               ([60] * 17, [2] * 17, 17, "Check feed")):
            events, _, data = simulate(sq.mr_b3am(), inputs={3: (29, values)}, buttons=buttons)
            self.assertEqual(moves(events), [(1, 15, 106)] * count)
            self.assertEqual([e[1] for e in events if e[0] == "show"], [label])
            self.assertEqual([row[-1] for row in data.rows], list(range(len(values))))

    def test_target_clear_and_individual_paddles(self):
        for near, held in ((25, 0), (60, 100)):
            inputs = {4: (33, [near]), 1: (16, [held])}
            events, _, _ = simulate(sq.wack3m(), inputs=inputs, buttons=[2])
            self.assertFalse(moves(events))
        run = replay("wack3m")
        self.assertIn(("show", "Hit", 0), run.events)
        self.assertEqual(moves(run.events), [(1, 15, 90), (1, -15, 90)])
        for slot, (mask, angle) in enumerate(((4, 25), (1, 90), (2, 25)), 1):
            bank = Wack3m()
            bank.paddle(slot)
            self.assertEqual(bank.motor_mask, mask)
            self.assertIn(f"for {angle} motor deg", bank.steps()[0])
        with self.assertRaises(ValueError):
            Wack3m().paddle(0)

    def test_assembly_interlocks_and_empty_bars(self):
        for lesson in (sq.plott3r, sq.sh3ll_game):
            self.assertFalse(moves(simulate(lesson(), buttons=[0])[0]))
        shell = replay("sh3ll-game")
        self.assertEqual([row[1] for row in shell.data.rows], [1, 2, 3])
        self.assertEqual(moves(shell.events), [(2, 8, 237), (2, -8, 57), (4, 8, 237), (4, -8, 57)])
        self.assertIn(("show", "Predicted", 0, 3), shell.events)
        axes = moves(replay("plott3r").events)
        for i, mask in enumerate((1, 2, 4)):
            start, end = axes[i*2:i*2+2]
            self.assertEqual(start[0], mask)
            self.assertEqual(end, (mask, -start[1], start[2]))
