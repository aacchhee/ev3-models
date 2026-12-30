"""Verify routine joint exception selection without the geometry libraries."""

import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch


class RoutineJointExceptions(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        path = Path(__file__).resolve().parents[1] / "tools/routine-check/geometry.py"
        spec = importlib.util.spec_from_file_location("routine_geometry", path)
        self.geometry = importlib.util.module_from_spec(spec)
        modules = {"audit_geometry": SimpleNamespace(lib=None), "numpy": SimpleNamespace()}
        with patch.dict(sys.modules, modules), patch.object(sys, "dont_write_bytecode"):
            spec.loader.exec_module(self.geometry)

    def check(self, path):
        fake = SimpleNamespace(issues=lambda *args: [("overlap", (0, 1), "overlap")])
        rows = [(1, 1, "pin", 0, None), (2, 2, "beam", 0, None)]
        with patch.dict(sys.modules, {"connections": fake}), patch.object(
            self.geometry, "flexible", return_value=False
        ):
            return self.geometry.connection_faults(rows, path)

    def write(self, directory, *entries):
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "joint-exceptions.json").write_text(json.dumps(entries), encoding="utf-8")

    def entry(self, model, placements=(1, 2), reason="The two thin beams only touch"):
        return dict(model=model, finding="overlap", placements=placements, reason=reason)

    def test_matches_main_and_controller_independently(self):
        model = self.root / "cad/family/geometry/models/arm"
        self.write(model, self.entry("arm/model.ldr"),
                   self.entry("arm/controller/model.ldr", placements=(2, 1)),
                   self.entry("other/controller/model.ldr"))
        self.assertEqual(self.check(model / "model.ldr"), ([], 1))
        found, known = self.check(model / "controller/model.ldr")
        self.assertEqual(known, 0)
        self.assertEqual([level for level, _, _ in found], ["FAULT", "LOOK"])
        self.write(model, self.entry("arm/controller/model.ldr"))
        self.assertEqual(self.check(model / "controller/model.ldr"), ([], 1))
        self.assertEqual(self.check(model / "model.ldr")[1], 0)

    def test_legacy_shared_file_remains_supported(self):
        model = self.root / "legacy/prototypes/model.ldr"
        self.write(self.root, self.entry("prototypes/model.ldr"))
        self.assertEqual(self.check(model), ([], 1))

    def test_duplicate_or_unexplained_matching_entries_fail(self):
        model = self.root / "cad/family/geometry/models/arm"
        entry = self.entry("arm/model.ldr")
        for entries in ((entry, entry), (self.entry("arm/model.ldr", reason=" "),)):
            with self.subTest(entries=entries):
                self.write(model, *entries)
                with self.assertRaisesRegex(ValueError, "Duplicate or unexplained exception"):
                    self.check(model / "model.ldr")

    def test_loose_parts_follow_stable_ids_and_require_an_intact_group(self):
        model = self.root / "model.ldr"
        model.write_text("".join(f"0 !BRICKSTUDIO ID {k}\n"
                                "1 0 0 0 0 1 0 0 0 1 0 0 0 1 2780.dat\n"
                                for k in (2, 4, 1, 3)))
        plan = self.root / "plan.json"
        for loose in ([[1, 2]], [[1, 2, 1]], [[1]], [[1, 3], [3, 2]], [[4, 5]]):
            plan.write_text(json.dumps({"source": "model.ldr", "loose": loose}))
            if loose != [[1, 2]]:
                with self.assertRaisesRegex(ValueError, "Invalid loose"):
                    self.geometry.loose_assemblies(model)
                continue
            self.assertEqual(self.geometry.loose_assemblies(model), {(0, 2)})
            self.assertEqual(self.geometry.loose_assemblies(self.root / "other.ldr"), set())

    def test_spare_ball_is_a_separate_object_only_when_declared(self):
        model = self.root / "model.ldr"
        model.write_text("0 !BRICKSTUDIO ID 77\n1 4 0 0 0 1 0 0 0 1 0 0 0 1 54821.dat\n")
        plan = self.root / "plan.json"
        for loose, expected in (([], set()), ([[77]], {(0,)})):
            plan.write_text(json.dumps({"source": "model.ldr", "loose": loose}))
            self.assertEqual(self.geometry.loose_assemblies(model), expected)
        plan.write_text(json.dumps({"source": "model.ldr", "loose": [[77], [77]]}))
        with self.assertRaisesRegex(ValueError, "Invalid loose"):
            self.geometry.loose_assemblies(model)

    def test_battery_sits_at_the_brick_local_offset(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("The geometry check requires numpy")
        self.geometry.np = np
        brick = np.array([[0, -1, 0, 4], [1, 0, 0, 1], [0, 0, 1, 2], [0, 0, 0, 1]])
        pack = brick.copy()
        pack[0, 3] -= 90
        self.assertTrue(self.geometry.battery_seat(brick, pack))
        pack[1, 3] += 1
        self.assertFalse(self.geometry.battery_seat(brick, pack))
        pack[1, 3] -= 1
        pack[:3, :3] = np.eye(3)
        self.assertFalse(self.geometry.battery_seat(brick, pack))
