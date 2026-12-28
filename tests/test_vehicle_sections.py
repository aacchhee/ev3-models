"""Reader and repository must agree on the build and the battery chapter."""
import json
from pathlib import Path
import unittest

from cad.battery_chapter import append_service


ROOT = Path(__file__).resolve().parents[1]


class VehicleSections(unittest.TestCase):
    def test_service_uses_existing_parts_and_matching_illustrations(self):
        for path in ROOT.glob("robots/*/guide/model.json"):
            guide = json.loads(path.read_text(encoding="utf8"))
            if not guide.get("leadSteps"):
                continue
            folder = path.parent.parent
            with self.subTest(robot=folder.name):
                build = [s for s in guide["steps"] if not s.get("optional")]
                self.assertLess(len(build), len(guide["steps"]))
                self.assertEqual(guide["extra"][0][0], "Change the batteries")
                self.assertEqual(guide, append_service(dict(guide, steps=build), folder, check=True))
                self.assertTrue(all(s["parts"] == "" for s in guide["steps"][len(build):]))
                self.assertEqual(len(guide["power"]), 4)
                self.assertTrue(all(x.strip() for x in guide["power"]))
                card = json.loads((folder / "robot.json").read_text(encoding="utf8"))
                model = ROOT / card["model"]
                plan = json.loads(model.with_name("plan.json").read_text(encoding="utf8"))
                self.assertEqual(len(build), len(plan["steps"]))
                self.assertTrue(model.with_name("CREDITS.md").is_file())
                md = (folder / "BUILD.md").read_text(encoding="utf8")
                chapter = json.loads((folder / "battery.json").read_text(encoding="utf8"))
                service_ids = [step["id"] for step in chapter["steps"]]
                self.assertEqual(len(service_ids), len(set(service_ids)))
                self.assertTrue(all(service_ids))
                self.assertTrue(any(md.count(mark) == 4 for mark in "🔴🟡🟢"))
                for step in guide["steps"][len(build):]:
                    for text in step["text"]:
                        self.assertLessEqual(len(text.splitlines()), 3)
                        for n, line in enumerate(text.splitlines(), 1):
                            self.assertIn(f"{n}. {line}\n", md)
                for title in ("0 · Overview", "1 · Build", "2 · Change the batteries"):
                    self.assertIn("## " + title, md)
