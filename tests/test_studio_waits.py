"""Regression cases for the sensor-loop follow-up to PR #23. Offline only."""

from hashlib import sha256
from unittest import TestCase

from classroom_vehicles import VEHICLE_MODELS
from examples.catalog import DEMOS
from robot import Robot, brick_lesson, brick_method, command


class WaitAdvice(TestCase):
    def test_library_preview_accounts_for_continue(self):
        @brick_lesson
        def alert(r):
            while not r.pressed(1):
                if r.pressed(2):
                    continue
                r.wait(.1)
            while not r.pressed(1):
                r.wait(.1)
        steps = alert().steps()
        self.assertIn("Add a wait", steps[0])
        self.assertEqual(sum("Add a wait" in s for s in steps), 1)


class TimedRobot(Robot):
    @command
    def flick(self):
        self.motor("A", degrees=45)

    @brick_method
    def respond(self):
        if self.pressed(2):
            self.flick()
        else:
            self.beep()


class RoundTiming(TestCase):
    def test_catalogue_advice_and_images(self):
        digest = sha256()
        warned = []
        for name, demo in sorted(DEMOS.items()):
            if name in VEHICLE_MODELS:
                continue  # These newer lessons have their own scenario tests.
            lesson = demo.lesson()
            digest.update(name.encode() + b"\0" + sha256(lesson.compile()).digest())
            warned.extend(name for step in lesson.steps() if "Add a wait" in step)
        # Compare every published model lesson, including motor loops, with the reference compiler.
        # TRACK3R starts the claw open and the hammer level above the motor.
        # BOBB3E, ROBODOZ3R and KRAZ3 drive sensor end first. DINOR3X opens its
        # jaw at minus power. RAC3R recentres on release.
        # SPIK3R checks shaft positions and limits consecutive IR requests.
        # Porter uses encoder corrections and watches SEEK during motion.
        self.assertEqual(digest.hexdigest(), "e13f82103284a0875e4261a4129e9d18447a2723907b7bbaae557ebbec78fe36")
        # key 4 in dinosaur can just display a prompt. A new key 9 in
        # the remaining three can just change the LED. These really can poll.
        # Porter waits 200 ms on every repeat. Only the exit pass skips the wait.
        # The syntax check cannot infer Porter’s 52–68 degree lower and upper bounds.
        self.assertEqual(warned, ["dinosaur", "droid", "porter", "porter", "tracker", "web"])

    def test_recorded_commands_and_continue(self):
        @brick_lesson(robot=TimedRobot, max_iterations=500)
        def lesson(r):
            while not r.pressed():
                r.respond()
            while not r.pressed():
                if r.pressed(2):
                    continue
                r.beep(440)
        robot = lesson()
        self.assertEqual(list(robot._loop_limits().values()), [100, 500])
        self.assertEqual(["Add a wait" in robot.steps()[step-1]
                          for step in robot._loop_limits()], [False, True])
