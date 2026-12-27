"""A visual correction can be rendered without replacing the rest of a build."""
from pathlib import Path
from runpy import run_path
from unittest import TestCase


generate = run_path(str(Path(__file__).resolve().parents[1] / "cad/variants/generate.py"))


class StepSelection(TestCase):
    def test_numbered_steps_in_build_order(self):
        self.assertEqual(generate["select_steps"]("37,28-30,29,5,7", 39), [5, 7, 28, 29, 30, 37])
        self.assertEqual(generate["select_steps"]("1-39", 39), list(range(1, 40)))

    def test_select_by_stable_id(self):
        self.assertEqual(generate["select_steps"]("flag-axle,5,37", 39, {"flag-axle": 37}), [5, 37])
        with self.assertRaises(ValueError):
            generate["select_steps"]("missing", 39, {"flag-axle": 37})

    def test_reject_invalid_input_before_rendering(self):
        for spec in ("0", "40", "5-2", "2-40", "27-", "-1", "1-2-3", "3,,7", "", "test"):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                generate["select_steps"](spec, 39)
