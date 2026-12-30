"""Offline check of the gears in GRIPP3R's claw."""
from importlib import import_module
from pathlib import Path
import sys
from unittest import SkipTest, TestCase
from unittest.mock import patch

ROOT = Path(__file__).parents[1]
MODEL = ROOT / 'cad/bonus/geometry/models/gripp3r'


class ClawDriveTests(TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import numpy  # noqa: F401
        except ImportError as error:
            raise SkipTest('The sweep requires numpy') from error
        with patch.object(sys, 'path', [str(MODEL), *sys.path]), patch.dict(sys.modules):
            cls.check = import_module('check_claw')
        cls.library = cls.check.Library(ROOT / 'ldraw/used-parts.zip')
        cls.claw = cls.check.Claw(cls.library)

    def test_the_motor_opens_and_closes_the_claw(self):
        for motor in range(-90, 60, 15):
            self.assertEqual(self.claw.clashes(motor), set(), motor)
        for motor, stops in ((-96, self.check.CLOSED), (69, self.check.OPEN)):
            found = self.claw.clashes(motor)
            self.assertTrue(found and found <= stops, found)

    def test_every_pair_of_gears_is_in_mesh(self):
        for pair in self.check.MESHES:
            for motor in (-60, 0, 37):
                self.assertLess(self.claw.play(pair, motor), 2)

    def test_a_reversed_bevel_gear_blocks_the_claw(self):
        parts = self.check.rows()
        name, at = parts[15]
        self.assertEqual(name, '6589.dat')
        self.assertEqual(at[:3, :3].tolist(), [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        back = at.copy()
        back[1:3, 1:3] *= -1
        back[2, 3] = 27
        claw = self.check.Claw(self.library, {**parts, 15: (name, back)})
        self.assertIsNone(claw.play((15, 23)))
        self.assertIn((15, 23), claw.clashes(0))
