"""Real motors start late and roll on after braking. The ready programs must allow for both."""

from pathlib import Path
from unittest import TestCase

from ev3libs import Machine, Simulator, from_python
from tests.test_chebyshev_wheelchair import Floor
from tests.test_open_rocker import Tab
from tests.test_play_disks import Disks
from tests.test_three_axis_grabber import Stops
from tests.test_trunk_lifter import Elephant
from tests.test_twin_ball_collector import Floor as Lanes

ROBOTS = Path(__file__).resolve().parents[1] / "robots"


def late(device, delay):
    """The same device with motors that need `delay` seconds before they turn."""
    class Late(device):
        started = None

        def motor(self, ports, speeds, duration, power=False):
            self.started = self.started or {}
            for port in ports:
                if port not in self.running:
                    self.started[port] = self.now
            super().motor(ports, speeds, duration, power)

        def advance(self, seconds):
            before = dict(self.position)
            waiting = [p for p in self.running if self.now - self.started[p] < delay]
            super().advance(seconds)
            for port in waiting:
                self.position[port] = before[port]
    return Late


def run(robot, name, sim, seconds=60):
    text = (ROBOTS / robot / (name + ".py")).read_text(encoding="utf8")
    # Older libraries do not know turned wheels. The test turns the boat instead.
    text = text.replace('RIGHT, "turned")', "RIGHT)")
    result = Machine(from_python(text, wrapper_module="studio"), sim).run(seconds)
    assert result["complete"] and not sim.running, (robot, name)
    return sim.position, [e for e in result["events"] if e[1] == "move"]


class MotorStartTests(TestCase):
    def test_a_late_start_is_not_a_jam(self):
        cases = [("desert-walker", ("walk", "stride", "stop"), Simulator, {"distance4": 500}),
                 ("six-foot-crawler", ("walk", "turn", "phase"), Simulator, {"distance4": 500}),
                 ("trunk-lifter", ("greet",), Elephant, {"distance4": [[0, 350], [2, 200]]}),
                 ("trunk-lifter", ("lift",), Elephant, {}),
                 ("trunk-lifter", ("statue",), Elephant, {"distance4": [[0, 330], [1, 410]]}),
                 ("three-axis-grabber", ("calm", "grab", "warn"), Stops, {"distance4": 100})]
        for robot, names, device, inputs in cases:
            for name in names:
                ideal, moves = run(robot, name, device(dict(inputs)))
                for delay in (0.03, 0.06, 0.1):
                    with self.subTest(robot=robot, program=name, delay=delay):
                        position, seen = run(robot, name, late(device, delay)(dict(inputs)))
                        self.assertEqual([m[2:] for m in seen], [m[2:] for m in moves])
                        for port in "ABCD":
                            self.assertAlmostEqual(position[port], ideal[port], delta=12 if "er" in robot[-2:] else 6)

    def test_short_pulses_grow_until_the_motor_turns(self):
        class Skiff(Simulator):
            """Two paddles 120 mm apart on arms of 50 mm turn the boat, see run()."""
            def read(self, kind, port=0):
                if kind == "angle":
                    return round((self.position["B"] - self.position["C"]) * 50 * .85 / 120)
                return super().read(kind, port)

        class Car(Simulator):
            """Somebody rolls the car back by hand before it starts."""
            rolled = False

            def advance(self, seconds):
                super().advance(seconds)
                if not self.rolled and self.now > 3:
                    self.rolled = True
                    self.position["B"] += 82

        for robot, name, device, done in (("paddle-skiff", "heading", Skiff, "Back at zero"),
                                          ("through-shaft", "bends", Car, "Two bends"),
                                          ("open-rocker", "press", Tab, "Press + reset")):
            for delay in (0, 0.02, 0.04, 0.06, 0.08):
                with self.subTest(robot=robot, delay=delay):
                    sim = late(device, delay)()
                    run(robot, name, sim)
                    self.assertIn(done, [str(v[0]) for v in sim.screen.values()])
            class Jammed(device):
                """The motors never turn."""
                def motor(self, ports, speeds, duration, power=False):
                    super().motor(ports, [0 if p != "B" or robot == "paddle-skiff" else v
                                          for p, v in zip(ports, speeds)], duration, power)
            with self.subTest(robot=robot, jammed=True):
                sim = Jammed()
                run(robot, name, sim)
                self.assertNotIn(done, [str(v[0]) for v in sim.screen.values()])

    def test_the_arm_returns_after_rolling_on(self):
        class Lever(Simulator):
            """The arm frees the switch above 84 degrees and rolls on after the brake."""
            roll = 0
            returns = 0
            pushed = True
            next_push = 0

            def stop(self, ports):
                for p in ports:
                    if p in self.running:
                        self.position[p] += self.roll * (1 if self.running[p][0] > 0 else -1)
                super().stop(ports)

            def advance(self, seconds):
                super().advance(seconds)
                if self.pushed and self.position["A"] > 84:
                    self.pushed, self.returns, self.next_push = False, self.returns + 1, self.now + 3
                elif not self.pushed and self.now >= self.next_push:
                    self.pushed = True

            def read(self, kind, port=0):
                if kind == "touch":
                    return self.pushed and self.now > 1
                if kind == "button":
                    return 2 if 0.1 < self.now < 0.3 else 0
                return super().read(kind, port)

        for robot in ("ev3ram-never-ending-game", "ev3ram-never-ending-game-core"):
            for name in ("plain", "moods"):
                for roll in (0, 3, 6, 8):
                    with self.subTest(robot=robot, program=name, roll=roll):
                        sim = Lever()
                        sim.roll = roll
                        run(robot, name, sim, 80)
                        self.assertEqual(sim.returns, 8)

    def test_the_chair_overcomes_friction_at_the_end(self):
        class Sticky(Floor):
            """A shaft at rest needs 16 percent power, a turning one loses 6."""
            def motor(self, ports, speeds, duration, power=False):
                given = [v if abs(self.turning.get(p, 0)) or abs(v) >= 16 else 0 for p, v in zip(ports, speeds)]
                for p, v in zip(ports, given):
                    self.turning[p] = max(0, abs(v) - 6)
                super().motor(ports, given, duration, power)

            def stop(self, ports):
                for p in ports:
                    self.turning[p] = 0
                super().stop(ports)

        for name, start in (("drive", 700), ("smooth", 700), ("wall", 500)):
            with self.subTest(program=name):
                sim = Sticky(start, losses=(6, 6))
                sim.turning = {}
                run("chebyshev-wheelchair", name, sim)
                shown = [str(v[0]) for v in sim.screen.values()]
                self.assertNotIn("Drive fault", shown)

    def test_healthy_robots_finish_with_late_motors(self):
        for delay in (0.03, 0.06, 0.1):
            with self.subTest(delay=delay):
                for name in ("collect", "carry", "retain"):
                    lanes = late(Lanes, delay)()
                    run("twin-ball-collector", name, lanes, 130)
                    self.assertEqual(lanes.light, "orange", name)
                for name, gap in (("wall", 500), ("smooth", 700)):
                    chair = late(Floor, delay)(gap)
                    run("chebyshev-wheelchair", name, chair)
                    self.assertNotIn("Drive fault", [row[0] for row in chair.screen.values()])
                disks = Disks((.8, .5), lag=delay)
                run("ev3ram-coin-pusher", "push", disks, 110)
                self.assertEqual(disks.received, ["marked"])
