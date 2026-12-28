"""Local instructions and the simulated upload must never require a brick or network."""

import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from models import PROFILES
from studio.guides.catalogue import HERE, all_profiles, catalogue, snapshot
from studio.guides.collect import collect, input_path, publications, sequences
from studio.guides.publish import main, publish


class Guides(unittest.TestCase):
    def test_every_supported_profile_has_an_entry_and_current_ports(self):
        self.assertEqual((HERE / "catalogue.json").read_text(encoding="utf-8"), snapshot())
        rows = all_profiles()
        profiles = [p for guide in rows for p in guide["profiles"]]
        self.assertCountEqual([p["id"] for p in profiles], PROFILES.keys())
        for p in profiles:
            self.assertEqual(p["ports"], PROFILES[p["id"]].wiring)
        for row in rows:
            self.assertEqual(row["profiles"][0]["id"], row["id"])
            self.assertEqual(urlsplit(row["url"]).scheme, "https")
        self.assertEqual(sum(row["group"] == "FLLCasts" for row in rows), 138)
        self.assertEqual(sum(url is not None for _, url in publications()), 48)
        self.assertNotIn("fll-554", dict(publications()))
        self.assertNotIn("mindcub3r", dict(publications()))
        public = {r["id"] for r in catalogue()}
        external = json.loads((HERE.parents[1] / "proprietary/links.json").read_text())
        self.assertEqual(len(external), 143)
        self.assertTrue(public.isdisjoint(r["id"] for r in external))
        self.assertEqual(public | {r["id"] for r in external}, {r["id"] for r in rows})
        originals = {r["id"] for r in rows if r["kind"] == "ownModel"}
        self.assertEqual(originals, {r["id"] for r in catalogue() if r["group"] == "Brick Studio"})
        self.assertEqual(len({r["id"] for r in rows} - originals), 196)

    def test_partial_public_picture_sequence_cannot_replace_local_work(self):
        self.assertEqual(sum(map(len, sequences().values())), 54)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "balanc3r"
            with patch("studio.guides.collect.fetch", side_effect=[None, TimeoutError()]):
                self.assertIsNone(input_path(path, "balanc3r", None, True))
            self.assertFalse(path.exists())
            path.mkdir()
            (path / "01.jpg").write_bytes(b"local")
            with patch("studio.guides.collect.fetch", side_effect=AssertionError("network")):
                self.assertEqual(input_path(path, "balanc3r", None, True), path)
                self.assertIsNone(input_path(path.parent / "fll-554", "fll-554", None, True))
            self.assertEqual((path / "01.jpg").read_bytes(), b"local")

    @patch("studio.guides.collect.urlopen", side_effect=AssertionError("network"))
    def test_local_book_round_trip_and_truncation(self, _):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "enterprise").mkdir()
            book = folder / "private.ev3book"
            reader = folder / "reader.html"
            reader.write_text("<script></script>", encoding="utf8")
            class Page:
                def thumbnail(self, size):
                    pass

                def save(self, dest, **kwargs):
                    dest.write(b"RIFF\x00\x00\x00\x00WEBP")

            (folder / "enterprise/01.jpg").touch()
            with patch("studio.guides.collect.pictures", return_value=[Page(), Page()]):
                collect(book, folder, False, ["enterprise"])
            main([str(book), str(folder / "site"), "--reader", str(reader)])
            self.assertIn('"enterprise": 2', (folder / "site/build.html").read_text())
            self.assertTrue((folder / "site/pictures/enterprise/2.webp").exists())
            book.write_bytes(book.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                publish(book, folder / "broken", reader)


    def test_drawn_guides_have_pictures_parts_and_four_translations(self):
        folders = sorted((HERE.parents[1] / "robots").glob("*/guide"))
        self.assertGreaterEqual(len(folders), 4)
        for folder in folders:
            model = json.loads((folder / "model.json").read_text(encoding="utf-8"))
            self.assertTrue(model["steps"], folder.parent.name)
            self.assertGreater((folder / "cover.webp").stat().st_size, 0, folder.parent.name)
            for number, step in enumerate(model["steps"], 1):
                with self.subTest(guide=folder.parent.name, step=number):
                    self.assertEqual(len(step["text"]), 4)
                    self.assertTrue(all(isinstance(text, str) and text.strip() for text in step["text"]))
                    self.assertGreater((folder / f"{number}.webp").stat().st_size, 0)
                    for detail in range(int(step.get("detail", 0))):
                        suffix = detail + 1 if detail else ""
                        self.assertGreater((folder / f"{number}-d{suffix}.webp").stat().st_size, 0)
                    for part in step["parts"].split():
                        self.assertRegex(part, r"^[0-9a-z]+-[0-9]+:[1-9][0-9]*$")
                        self.assertGreater((HERE / "own" / "parts" / (part.split(":")[0] + ".webp")).stat().st_size, 0)

    def test_each_part_of_a_guide_lists_the_ports_its_captions_plug_in(self):
        for record in sorted((HERE.parents[1] / "robots").glob("*/robot.json")):
            spec = json.loads(record.read_text(encoding="utf-8"))
            if "partPorts" not in spec:
                continue
            model = json.loads((record.parent / "guide" / "model.json").read_text(encoding="utf-8"))
            parts = ["base", *model["modules"]]
            self.assertEqual(set(spec["partPorts"]), set(parts), record.parent.name)
            # A step belongs to the base, or to the part that its "optional" number names. A section after
            # the last part, such as Change the batteries, belongs to the base again.
            named = {part: set() for part in parts}
            for step in model["steps"]:
                optional = step.get("optional", 0)
                named[parts[optional if optional < len(parts) else 0]].update(re.findall(
                    r"(?:\binto input|\bmotor to|\bConnect it to) ([A-D1-4])\b", step["text"][0]))
            self.assertTrue(named["base"], record.parent.name)
            for part in parts:
                with self.subTest(guide=record.parent.name, part=part):
                    used = set(spec["partPorts"][part])
                    optional = set(spec.get("partOptional", {}).get(part, ""))
                    self.assertLessEqual(used, set(model["ports"]))
                    self.assertLessEqual(optional, used)
                    # A part that plugs something in sits on the base and shares its ports.
                    # One with no cable stands apart and has none.
                    self.assertEqual(used - optional, named["base"] | named[part] if named[part] else set())
