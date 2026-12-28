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


def sugo_guide():
    """Read the checked-in placements and build the guide from the same plan as the pictures."""
    from steps import GUIDE, PARTS, PLAN, ROWS
    from assembly import lib
    from pull import joints
    import numpy as np

    # Check the actual joints separately from ordering and visible part selection.
    detail = PLAN["flagDrive"]
    motor, beam, axle = (PARTS[detail[name]] for name in ("motor", "beam", "axle"))
    support = PARTS[detail["supportPin"]]
    rows = [[key, colour, m[:3, 3], m[:3, :3]] for key, colour, m in [motor, support, beam, axle]]
    sockets = {(m, h): np.asarray(ends) for m, h, _, _, ends in joints(lib, rows)}
    if not {(1, 0), (3, 0), (3, 2)}.issubset(sockets):
        raise ValueError("Check motor support and the flag axle path through the beam into the hub")
    if not np.isclose(abs(beam[2][0, 3] - sockets[1, 0][:, 0].mean()), 80):
        raise ValueError("The support pin belongs four studs from the long beam")
    endpoints = lib.pin_axis(axle[0] + ".dat") @ axle[2][:3, :3].T + axle[2][:3, 3]
    if abs(endpoints[:, 0].min() - sockets[3, 0][:, 0].min()) > 1.5:
        raise ValueError("Check the insertion depth of the flag axle")
    for option in (None, 1, 2):
        steps = [step for step in PLAN["steps"] if step.get("optional") == option]
        check_counts([row for row in GUIDE["steps"] if row.get("optional") == option],
                     [ROWS[i] for step in steps for i in step["refs"]])
    return GUIDE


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


def select_steps(spec, count, ids=None):
    """Expand 2,5-7 in build order, rejecting invalid steps before rendering."""
    numbers = set()
    for span in spec.split(","):
        if ids and span in ids:
            numbers.add(ids[span])
            continue
        start, dash, stop = span.partition("-")
        if not start.isdecimal() or (dash and not stop.isdecimal()):
            raise ValueError(f"Invalid step selection {span!r}")
        lo, hi = int(start), int(stop or start)
        if not 1 <= lo <= hi <= count:
            raise ValueError(f"Expected steps 1 to {count}, got {span!r}")
        numbers.update(range(lo, hi + 1))
    return sorted(numbers)


def render(model, guide, output, numbers, include_cover, planned):
    from PIL import Image

    options = {"quality": 90, "method": 4}
    cover = output / "cover.webp"
    with TemporaryDirectory(dir=output) as scratch:
        temp = Path(scratch)
        if planned:
            import pictures

            if credit := getattr(pictures, "CREDIT", None):
                exif = Image.Exif()
                exif[0x8298] = credit
                options["exif"] = exif
            if include_cover:
                pictures.cover(temp / "cover.png")
                with Image.open(temp / "cover.png") as picture:
                    picture.save(cover, **options)
            if numbers:
                pictures.frames(temp, numbers)
                for number, result in sorted(pictures.REPORT.items()):
                    print(f"Step {number}:", *result)
        elif include_cover:
            set_cover(model, guide["variantOf"], cover)
        for number in numbers:
            frame = temp / f"{number}.png"
            if not planned:
                from steps import picture

                picture(guide["variantOf"], number, frame)
            with Image.open(frame) as rendered:
                destination = output / f"{number}.webp"
                if planned:
                    rendered.save(destination, **options)
                else:
                    from steps import reader_picture

                    reader_picture(rendered, guide["steps"][number - 1], destination)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "variants")
    parser.add_argument(
        "--check", action="store_true", help="compare generated reader or CAD with the saved files"
    )
    draw = parser.add_mutually_exclusive_group()
    draw.add_argument("--cover", action="store_true", help="also render the cover")
    draw.add_argument("--images", action="store_true", help="also render the cover and all steps")
    draw.add_argument("--only", metavar="STEPS", help="render step numbers or stable IDs, e.g. 3,7-9 or flag-axle")
    args = parser.parse_args()
    model = args.model
    planned = (HERE / model / "plan.json").exists()
    sys.path.insert(0, str(HERE / (model if planned else "sets")))
    saved_guide = GUIDES / model / "guide" / "model.json"
    if planned:
        from steps import GUIDE, PLAN, ROWS
        guide = sugo_guide() if model == SUGO else GUIDE
        for step, page in zip(PLAN["steps"], guide["steps"], strict=True):
            check_counts([page], [ROWS[i] for i in step["refs"]])
    else:
        guide = json.loads(saved_guide.read_text(encoding="utf8"))
    count = len(guide["steps"])
    numbers = range(1, count + 1) if args.images else []
    if args.only is not None:
        try:
            ids = {}
            if planned:
                ids = {step["id"]: i for i, step in enumerate(PLAN["steps"], 1)}
            numbers = select_steps(args.only, count, ids)
        except ValueError as exc:
            parser.error(str(exc))
        if not planned:
            args.check = True
    files = {} if planned else set_files(guide)
    output = args.output / model
    if not args.check or args.cover or numbers:
        output.mkdir(parents=True, exist_ok=True)
    if planned:
        if guide.get("leadSteps"):
            from battery_chapter import append_service
            guide = append_service(guide, saved_guide.parent.parent, None if args.only else output, check=args.check)
        if args.check:
            if guide != json.loads(saved_guide.read_text(encoding="utf8")):
                raise ValueError(f"{model}/guide/model.json differs from plan.json")
        elif not args.only:
            (output / "model.json").write_text(json.dumps(guide, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    for name, lines in files.items():
        text = "\n".join(lines).rstrip() + "\n"
        if args.check:
            if text != (HERE / model / name).read_text(encoding="utf8"):
                raise ValueError(f"{model}/{name} differs from the generated model")
        else:
            (output / name).write_text(text, encoding="utf8")
    if numbers or args.cover:
        render(model, guide, output, numbers, args.images or args.cover, planned)
        if args.only:
            print("Rendered only", ", ".join(map(str, numbers)), "in", output)
    print(f"{model}: {len(guide['steps'])} steps, {sum(tray_counts(guide['steps']).values())} parts")


if __name__ == "__main__":
    main()
