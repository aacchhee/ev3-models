"""Golden bytecode for the published robot lessons without loops."""

from hashlib import sha256
from unittest import TestCase

from examples.catalog import DEMOS
from logic import Block


class CatalogueImages(TestCase):
    def test_loop_free_images_match_main(self):
        # Digest generated from main 13b481e before changing the compiler. Renewed when the lessons of
        # DroidBot Jr, I'm Possible Too and NXTBot changed, and again for
        # ROBODOZ3R, WACK3M and MR. B3AM, then Robot Educator, Color Sorter and the new SuGO builds.
        # The checked belt return now uses a loop. Other loop-free images are unchanged.
        digest = sha256()
        count = 0
        for name, demo in sorted(DEMOS.items()):
            lesson = demo.lesson()
            if any(isinstance(a, Block) and a.limit for a in lesson._actions):
                continue
            digest.update(name.encode() + b"\0" + sha256(lesson.compile()).digest())
            count += 1
        self.assertEqual(count, 72)
        self.assertEqual(digest.hexdigest(), "64a4698e0d64c9b29a23f6886d8409486b0fc056028e6e8186370438cea8902a")


