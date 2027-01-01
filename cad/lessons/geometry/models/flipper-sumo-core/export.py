"""Publish the two reader formats from one render. Reuse the Home plates through step 35."""
from argparse import ArgumentParser
from collections import Counter
from io import BytesIO
from pathlib import Path
import json
import sys
from zipfile import ZipFile

import numpy as np
from PIL import Image
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LESSONS = ROOT / "studio/guides/lessons"
ROBOT = ROOT / "robots" / HERE.name
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from rover_parts import describe, used_parts


def pictures(rgb):
    # Undo buildsteps.beside, including nested service panels and centred rows.
    for axis in [0, 1]:
        view = rgb.swapaxes(0, axis)
        grey = (view == 200).all(axis=2)
        white = (view == 255).all(axis=2)
        stripe = np.flatnonzero((grey | white).all(axis=1) & (grey.sum(axis=1) > 40))
        if not len(stripe):
            continue
        start = stripe[-3]
        yield from pictures(view[:start].swapaxes(0, axis))
        panels = view[start+18:]
        ink = np.flatnonzero((panels < 255).any(axis=(0, 2)))
        for run in np.split(ink, np.flatnonzero(np.diff(ink) >= 29)+1):
            yield from pictures(panels[:, run[0]:run[-1]+1].swapaxes(0, axis))
        return
    yield rgb


def webp(rgb):
    y, x = np.nonzero((rgb < 255).any(axis=2))
    crop = rgb[y.min():y.max()+1, x.min():x.max()+1]
    out = BytesIO()
    Image.fromarray(np.pad(crop, ((10, 10), (10, 10), (0, 0)), constant_values=255)).save(
        out, format="WEBP", quality=94, method=4)
    return out.getvalue()


def packing(totals):
    stock = json.loads((ROOT / "tools/routine-check/sets.json").read_bytes())["sets"]["45544"]
    stock.update({"11145": 4, "11146": 2})
    lines = ["# Flipper Sumo · Core Set 45544", "",
             "Count each motor and sensor once. Match shapes and lengths first. Colours may vary.", "",
             "Use the rechargeable pack (95656). Six AA cells under the flat lid (99143) also fit. "
             "Power choices are separate from the build totals.", "",
             "| Design | Part | Build | In one set |", "|---|---|---:|---:|"]
    with ZipFile(used_parts()) as library:
        for key, count in sorted(totals.items()):
            available = stock[key.rstrip("a")]
            assert count <= available, key
            lines.append(f"| {key} | {describe(library, key)} | {count} | {available} |")
    assert sum(totals.values()) == 124 and totals["11145"] == 4 and totals["11146"] == 1
    lines += ["", "**119 pieces and 5 cables.** Use 25 cm for A, B, C and 3 and 35 cm for 4. "
              "One 35 cm cable and the 50 cm cable stay in the box.", "",
              "[Build and credits](../../cad/lessons/geometry/models/flipper-sumo-core/CREDITS.md)", ""]
    return "\n".join(lines).encode()


def export(folder, check, reuse_plates=False):
    def save(path, data):
        if check:
            if path.read_bytes() != data:
                raise SystemExit(f"Stale {path}")
        else:
            path.write_bytes(data)

    dest = ROBOT / "guide"
    dest.mkdir(exist_ok=True)
    for filename in ["BUILD.md", "public.yml"]:
        save(HERE / filename, (folder / filename).read_bytes())
    plan = json.loads((HERE / "plan.json").read_bytes())
    guide = json.loads((folder / "reader.json").read_bytes())
    profile = json.loads((ROBOT / "profile.json").read_bytes())["profiles"][0]
    info = yaml.safe_load((LESSONS / "needs.yml").read_text())[HERE.name]
    model = dict(name=profile["name"], variantOf="flipper-sumo", kit=str(profile["kit"]),
                 lesson=HERE.name, ports=profile["ports"], drive=profile["drive"], optional="",
                 projects=[], replaceProjects=["core-entry", "core-lift", "core-border"], use=info["fit"] + info["code"], boxed=False,
                 credit=plan["reader"]["credit"], license=plan["reader"]["license"],
                 extra=guide["extra"], power=info["fit"][0], steps=[])
    if not reuse_plates:
        save(dest / "cover.webp", webp(np.array(Image.open(folder / (HERE.name + ".png")).convert("RGB"))))
    totals = Counter()
    for n, step in enumerate(guide["steps"], 1):
        src = folder / step["pictures"][0]
        plate = LESSONS / "cad-tracked" / src.name
        if reuse_plates:
            src = plate
        elif n <= 35:
            home = plate.with_name(plate.name.replace("-core", ""))
            if not check:
                if not plate.exists():
                    plate.symlink_to(home.name)
                save(src, home.read_bytes())
            assert plate.read_bytes() == home.read_bytes() == src.read_bytes()
        else:
            save(plate, src.read_bytes())
        row = {"text": ["\n".join(t) for t in step["text"]],
               "parts": " ".join(f"{k}:{v}" for k, v in step["parts"].items())}
        if "optional" in step:
            row["optional"] = step["optional"]
        for key, value in step["parts"].items():
            totals[key.split("-")[0]] += value
        for j, picture in enumerate(pictures(np.array(Image.open(src).convert("RGB")))):
            suffix = "" if not j else "-d" if j == 1 else f"-d{j}"
            if not reuse_plates:
                save(dest / f"{n}{suffix}.webp", webp(picture))
            if j:
                row["detail"] = j
        model["steps"].append(row)
    save(dest / "model.json", (json.dumps(model, ensure_ascii=False, indent=2)+"\n").encode())
    save(ROBOT / "PARTS.md", packing(totals))


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "build/core")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--reuse-plates", action="store_true", help="Text changes only, keep all existing pictures")
    args = parser.parse_args()
    export(args.output, args.check, args.reuse_plates)
