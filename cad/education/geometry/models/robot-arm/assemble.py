"""Generate the H25 reader entry and routine-check export from the same step plan."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import sys

from PIL import Image, ImageChops
from PIL.PngImagePlugin import PngInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LESSONS = ROOT / "studio/guides/lessons"
PLATES = LESSONS / "cad-tracked"
KITS = LESSONS / "kits.yml"
sys.path.insert(0, str(ROOT / "cad"))
import step_plan
import booklet


def encoded(value):
    return json.dumps(value, ensure_ascii=False)


def chapter_lines(plan):
    starts = dict(zip(plan["chapters"].values(), plan["titles"], strict=True))
    yield "robot-arm:"
    # The reader appends the localized redraw credit to the source line.
    yield "  credit: " + encoded(['LEGO Education · 45544 · © LEGO Group · LDraw CC BY 2.0 / 4.0'] * 4)
    yield "  cover: robot-arm-reference"
    yield "  actionLines: true"
    yield "  chapters:"
    for n, step in enumerate(plan["steps"], 1):
        key = step["id"]
        if key in starts:
            yield "    - title: " + encoded(starts[key])
            yield "      steps:"
        words = ["\n".join(actions) for actions in step["text"]]
        if n >= 179:
            # Added reflector and unloaded test. No matching LEGO tray.
            yield f"        - plate: robot-arm-{n:02}"
        else:
            yield f'        - page: {plan["pages"][key]}'
            yield f"          plate: robot-arm-{n:02}"
        if "optional" in step:
            # The beam comes off, the lid is free, the beam goes back on.
            yield "          hint: " + {"battery-beam": "takeOff", "battery-back": "added"}.get(key, '""')
        elif n >= 183:
            hint = "armTrace" if n < 186 else "armHalt"
            # The panels of the lift and jaw moves leave out the leads.
            close = "armViews " if key == "watch-lift" else ""
            yield f"          hint: armReady {close}{hint} benchGuide"
        elif n >= 179:
            # The last two close-ups show the arm without its five leads.
            yield "          hint: armTarget added" + (" armViews" if n > 180 else "")
        elif key in ("base-leads", "join-base", "stage-29", "lead-a", "lead-3"):
            yield "          hint: armPorts"
        elif not any(any(offset) for _, offset in step.get("pull", [])):
            yield '          hint: ' + ("armViews" if step.get("away") else '""')
        elif step.get("draw") or step.get("away"):
            yield "          hint: added armViews"
        yield "          text: " + encoded(words)


def export(plan, rows, target):
    """Keep step boundaries, even for joins and wiring with no new LDraw parts."""
    target.mkdir(exist_ok=True, parents=True)
    order = []
    lines = ["0 Robot Arm H25 in reader order", "0 Author: Brick Studio",
             "0 // Original design by LEGO. " + plan["manual"]]
    reader = step_plan.reader(plan, rows)
    picks = Counter()
    for n, (item, step) in enumerate(zip(reader["steps"], plan["steps"], strict=True), 1):
        if n > 1:
            lines.append("0 STEP")
        for key in step["refs"]:
            lines.extend([f"0 !BRICKSTUDIO ID {key}", rows[key]])
            order.append(key)
        # The generic routine compares serialized rows. The physical picking
        # list below combines captive motor hubs with their housings.
        item["parts"] = dict(Counter(
            f"{rows[k].split()[-1][:-4]}-{rows[k].split()[1]}" for k in step["refs"]))
        picture = f"robot-arm-{n:02}.png"
        item["pictures"] = [picture]
        picks.update(booklet.tray(step, rows))
        source = PLATES / picture
        if source.exists():
            shutil.copyfile(source, target / picture)
    if len(order) != len(rows) or sum(picks.values()) != 282:
        raise ValueError("Unexpected H25 inventory")
    list(booklet.inventory(picks, plan["routes"]))
    (target / "reader.json").write_text(encoded(reader) + "\n", encoding="utf8")
    (target / "model.ldr").write_text("\n".join(lines) + "\n", encoding="utf8")
    shutil.copyfile(HERE / "plan.json", target / "plan.json")
    exceptions = json.loads((HERE / "joint-exceptions.json").read_text(encoding="utf8"))
    source_order = list(rows)
    for record in exceptions:
        record["placements"] = [order.index(source_order[i-1]) + 1 for i in record["placements"]]
    (target / "joint-exceptions.json").write_text(encoded(exceptions) + "\n", encoding="utf8")


def reader_plate(source, destination):
    """Keep a narrow white edge around the tray and all visible ink."""
    with Image.open(source) as image:
        ink = ImageChops.difference(image, Image.new("RGB", image.size, "white"))
        x, y, right, bottom = ink.getbbox()
        box = max(x-20, 0), max(y-20, 0), min(right+20, image.width), min(bottom+20, image.height)
        meta = PngInfo()
        for key, value in image.text.items():
            meta.add_text(key, value)
        image.crop(box).save(destination, pnginfo=meta)


def install(plan, source, check):
    names = {f"robot-arm-{n:02}": step["id"] for n, step in enumerate(plan["steps"], 1)}
    names["robot-arm-reference"] = "robot-arm-reference"
    for base, key in names.items():
        destination = PLATES / (base + ".png")
        if not check:
            reader_plate(source / destination.name, destination)
        with Image.open(destination) as image:
            if image.info.get("Step") != key or image.info.get("Source") != plan["manual"]:
                raise ValueError(f"Stale plate {destination.name}")
            image.verify()
    for base in ("front", "back", "side", "overview"):
        destination = HERE / f"{base}.png"
        origin = "robot-arm-reference.png" if base == "overview" else destination.name
        if not check:
            reader_plate(source / origin, destination)
        if base == "overview" and destination.read_bytes() != (PLATES / origin).read_bytes():
            raise ValueError("Cover and overview differ")
    actual = {path.stem for path in PLATES.glob("robot-arm-*.png")}
    if actual != names.keys():
        raise ValueError(f"Check H25 reader plates: {actual ^ set(names)}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check installed reader and refresh scratch export")
    parser.add_argument("--captions", action="store_true", help="refresh reader text using checked installed plates")
    parser.add_argument("--source", type=Path, default=ROOT / "build/h25")
    parser.add_argument("--export-only", action="store_true", help="write just the routine-check export")
    args = parser.parse_args()
    plan, rows, _ = step_plan.load(HERE)
    if not args.export_only:
        install(plan, args.source, args.check or args.captions)
        text = KITS.read_text(encoding="utf8")
        section = re.search(r"(?ms)^robot-arm:\n.*?(?=^[a-z0-9][^\n]*:\n|\Z)", text)
        if not section:
            raise ValueError("No H25 section in kits.yml")
        replacement = "\n".join(chapter_lines(plan)) + "\n\n"
        if args.check:
            if section.group(0) != replacement:
                raise ValueError("Refresh the H25 reader")
        else:
            KITS.write_text(text[:section.start()] + replacement + text[section.end():], encoding="utf8")
    export(plan, rows, ROOT / "build/verification/models/robot-arm")
    built = booklet.build_steps(plan)
    print(f"{built} steps, {len(rows)} CAD placements, 282 kit pieces + 5 leads, "
          f"{len(plan['steps'])-built} steps to change the batteries")


if __name__ == "__main__":
    main()
