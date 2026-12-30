"""Golden bytecode for the published robot lessons without loops."""

from hashlib import sha256
from unittest import TestCase

from classroom_vehicles import VEHICLE_MODELS
from examples.catalog import DEMOS
from logic import Block


class CatalogueImages(TestCase):
    def test_loop_free_images_match_main(self):
        # Digest generated from main 13b481e before changing the compiler. Renewed when the lessons of
        # DroidBot Jr, I'm Possible Too and NXTBot changed, and again for
        # ROBODOZ3R, WACK3M and MR. B3AM, then Robot Educator, Color Sorter and the new SuGO builds.
        # The checked belt return now uses a loop. Renewed for Wytch3, which now drives the way the witch looks,
        # and for Flipper Sumo, which lifts with negative power through its bevel gears.
        # Then for BOBB3E, ROBODOZ3R and KRAZ3, which now drive sensor end first.
        # RAC3R polls for release. Robot Arm H25 checks the switch between homing steps.
        digest = sha256()
        count = 0
        for name, demo in sorted(DEMOS.items()):
            if name in VEHICLE_MODELS:
                continue  # These newer lessons have their own scenario tests.
            lesson = demo.lesson()
            if any(isinstance(a, Block) and a.limit for a in lesson._actions):
                continue
            digest.update(name.encode() + b"\0" + sha256(lesson.compile()).digest())
            count += 1
        self.assertEqual(count, 73)
        self.assertEqual(digest.hexdigest(), "a0f77c539a13fb5df007bbfeb772971178fed9bb5bac6c4ad1a154f7dbca8e09")


