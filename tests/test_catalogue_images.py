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
        # Other loop-free images are unchanged.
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
        self.assertEqual(count, 74)
        # Renewed for the handling lessons. All other lesson images are unchanged.
        self.assertEqual(digest.hexdigest(), "07450c0df5067d0c065db0bbb734aa4bba2e80c4ca9d9e17f785253e087974b2")


