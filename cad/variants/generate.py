"""Rebuild a set variant's LDraw model and its teaching drawings offline."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GUIDES = ROOT / "robots"
SUGO = "simple-sugo-standard"
MODELS = sorted(folder.name for folder in HERE.iterdir() if (folder / "base.ldr").exists())


def tray_counts(steps):
    result = Counter()
    for row in steps:
        for token in row["parts"].split():
            part, count = token.split(":")
            result[part] += int(count)
    return result


def check_counts(steps, lines):
    actual = Counter()
    for row in lines:
        if row.startswith("1 "):
            fields = row.split()
            actual[f"{Path(fields[-1]).stem}-{fields[1]}"] += 1
    expected = tray_counts(steps)
    if actual != expected:
        raise ValueError(f"Box count mismatch. Missing {expected - actual}, extra {actual - expected}")


def sugo_files(guide):
    from design import CW, FAX, FULL, FLAG, SECOND, SPIN2
    from assembly import lib
    from pull import joints
    import numpy as np

    # The support pin goes through the outermost motor hole away from the 13L beam.
    # Check the actual LDraw joint and the final seating of the axle in the drive socket.
    beam, motor = CW[2], CW[-1]
    parts = [motor, *SPIN2, beam, *FAX]
    rows = [[key, colour, m[:3, 3], m[:3, :3]] for key, colour, m in parts]
    sockets = {(m, h): np.asarray(ends) for m, h, _, _, ends in joints(lib, rows)}
    if not {(1, 0), (3, 0), (3, 2)}.issubset(sockets):
        raise ValueError("Check motor support and the flag axle path through the beam into the hub")
    if not np.isclose(abs(beam[2][0, 3] - sockets[1, 0][:, 0].mean()), 80):
        raise ValueError("The support pin belongs four studs from the long beam")
    # The 5L axle seats through the entire drive socket, not just the beam.
    endpoints = lib.pin_axis(FAX[0][0] + ".dat") @ FAX[0][2][:3, :3].T + FAX[0][2][:3, 3]
    if abs(endpoints[:, 0].min() - sockets[3, 0][:, 0].min()) > 1.5:
        raise ValueError("Check the insertion depth of the flag axle")

    def lines(parts):
        for part, color, matrix in parts:
            values = [*matrix[:3, 3], *matrix[:3, :3].ravel()]
            pose = " ".join(f"{value:.5g}" for value in values)
            yield f"1 {color} {pose} {part}.dat"

    base = list(lines(FULL))
    sensor = list(lines(SECOND))
    flag = list(lines(FLAG))
    steps = guide["steps"]
    check_counts(steps[:30], base)
    check_counts(steps[30:33], sensor)
    check_counts(steps[33:], flag)
    credit = [
        "0 Author: Brick Studio, after Phil Malone / GEARS",
        "0 Original Simple SuGo (c) 2020 EV3Lessons.com. Redrawn by Brick Studio.",
        "0 https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf",
        "0 CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "0 +Z front, +Y down",
    ]
    return {
        "model.ldr": [
            "0 Simple SuGO, standard parts (45544)",
            "0 Name: model.ldr",
            *credit,
            *base,
            "0 STEP",
            "0 // optional victory flag",
            *flag,
        ],
        "second-sensor.ldr": [
            "0 Simple SuGO, optional second colour sensor",
            "0 Name: second-sensor.ldr",
            *credit,
            *sensor,
        ],
    }


def set_files(guide):
    from design import line
    from steps import resolve

    stages = resolve(guide["variantOf"])
    rows = [
        f"0 {guide['name']}",
        "0 Name: model.ldr",
        "0 Author: Brick Studio",
        "0 // Model inspired by Fllcasts",
    ]
    for number, (step, (_, new)) in enumerate(zip(guide["steps"], stages, strict=True), 1):
        if number > 1:
            rows.append("0 STEP")
        placements = [line(part) for _, part in new]
        check_counts([step], placements)
        rows.extend(placements or [""])
    return {"model.ldr": rows}


def set_cover(model, name, destination):
    import numpy as np
    from PIL import Image
    from design import ALL
    from steps import mat
    from draw import frame, raster

    eye = json.loads((HERE / model / "cameras.json").read_text(encoding="utf8"))["cover"]
    pieces = [(*mat(part), True) for stage in ALL[name]() for part in stage]
    low, high = frame(pieces, eye)
    scale = min(1440 / (high[0] - low[0]), 1140 / (high[1] - low[1]))
    center = (low + high) / 2
    box = (center[0] - 750 / scale, center[1] - 600 / scale, scale)
    pixels, _ = raster(pieces, eye, 1500, 1200, box, 2)
    Image.fromarray(pixels.astype(np.uint8)).save(destination, quality=90)


def select_steps(spec, count):
    """Expand 2,5-7 in build order, rejecting invalid steps before rendering."""
    numbers = set()
    for span in spec.split(","):
        start, dash, stop = span.partition("-")
        if not start.isdecimal() or (dash and not stop.isdecimal()):
            raise ValueError(f"Invalid step selection {span!r}")
        lo, hi = int(start), int(stop or start)
        if not 1 <= lo <= hi <= count:
            raise ValueError(f"Expected steps 1 to {count}, got {span!r}")
        numbers.update(range(lo, hi + 1))
    return sorted(numbers)


def render(model, guide, output, numbers, include_cover):
    from PIL import Image

    cover = output / "cover.webp"
    with TemporaryDirectory(dir=output) as scratch:
        temp = Path(scratch)
        if model == SUGO:
            import pictures

            if include_cover:
                pictures.cover(temp / "cover.png")
                with Image.open(temp / "cover.png") as picture:
                    picture.save(cover, quality=90)
            if numbers:
                pictures.frames(temp, numbers)
                for number, result in sorted(pictures.REPORT.items()):
                    print(f"Step {number}:", *result)
        elif include_cover:
            set_cover(model, guide["variantOf"], cover)
        for number in numbers:
            frame = temp / f"{number}.png"
            if model != SUGO:
                from steps import picture

                picture(guide["variantOf"], number, frame)
            with Image.open(frame) as rendered:
                destination = output / f"{number}.webp"
                if model == SUGO:
                    rendered.save(destination, quality=90, method=4)
                else:
                    from steps import reader_picture

                    reader_picture(rendered, guide["steps"][number - 1], destination)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "variants")
    parser.add_argument(
        "--check", action="store_true", help="compare generated CAD with the saved files"
    )
    draw = parser.add_mutually_exclusive_group()
    draw.add_argument("--cover", action="store_true", help="also render the cover")
    draw.add_argument("--images", action="store_true", help="also render the cover and all steps")
    draw.add_argument("--only", metavar="STEPS", help="check CAD and render only these steps, e.g. 3,7-9")
    args = parser.parse_args()
    model = args.model
    sys.path.insert(0, str(HERE / (SUGO if model == SUGO else "sets")))
    guide = json.loads((GUIDES / model / "guide" / "model.json").read_text(encoding="utf8"))
    count = len(guide["steps"])
    numbers = range(1, count + 1) if args.images else []
    if args.only is not None:
        try:
            numbers = select_steps(args.only, count)
        except ValueError as exc:
            parser.error(str(exc))
        args.check = True
    files = sugo_files(guide) if model == SUGO else set_files(guide)
    output = args.output / model
    if not args.check or args.cover or numbers:
        output.mkdir(parents=True, exist_ok=True)
    for name, lines in files.items():
        text = "\n".join(lines).rstrip() + "\n"
        if args.check:
            if text != (HERE / model / name).read_text(encoding="utf8"):
                raise ValueError(f"{model}/{name} differs from the generated model")
        else:
            (output / name).write_text(text, encoding="utf8")
    if numbers or args.cover:
        render(model, guide, output, numbers, args.images or args.cover)
        if args.only:
            print("Rendered only", ", ".join(map(str, numbers)), "in", output)
    print(f"{model}: {len(guide['steps'])} steps, {sum(tray_counts(guide['steps']).values())} parts")


if __name__ == "__main__":
    main()
