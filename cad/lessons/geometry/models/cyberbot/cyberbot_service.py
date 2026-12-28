"""Render CyberBot battery access with the EV3Lessons connector and visibility rules."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import buildsteps as build
from lesson import LessonLibrary, visibility
import prepare


def show_lid(library, job, shift):
    """Explode the actual AA lid within 53788, without adding a part to the model."""
    n, name, eye, pieces, _, _, arrows, _ = job
    fixed = []
    lids = []
    for part, colour, pos, matrix in pieces:
        if part != "53788":
            fixed.append([part, colour, pos, matrix])
            continue
        turn = np.reshape(matrix, (3, 3))
        for line in library.text("53788.dat").splitlines():
            if not line.startswith("1 "):
                continue
            code, shade, offset, rotation = build.piece(line)
            place = turn @ offset + pos
            if code == "54708":
                place += shift
            group = lids if code == "54708" else fixed
            group.append([code, colour if shade == 16 else shade, place.tolist(),
                          (turn @ np.reshape(rotation, (3, 3))).ravel().tolist()])
    if len(lids) != 1:
        raise ValueError("Expected one NXT lid")
    return n, name, eye, fixed + lids, len(fixed), ["lid"], arrows, None


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--only", type=int, nargs="+", help="displayed service step numbers")
    cli.add_argument("--check", action="store_true", help="check cameras and pin tips without rendering")
    args = cli.parse_args()
    book = json.loads((HERE / "plan.json").read_text(encoding="utf8"))
    steps = book["steps"]
    sights = json.loads((HERE / "sights.json").read_text(encoding="utf8"))
    parts = [build.piece(line) for line in build.rows(HERE / "author.ldr") + [s[1] for s in book["add"]]]
    build.check(steps, len(parts))
    prepare.BUILD = Path("build/lib").resolve()
    library = LessonLibrary(prepare.source("ldraw-library.zip"))
    jobs = []
    first = next(n for n, step in enumerate(steps, 1)
                 if step.get("chapter", [""])[0] == "Change the batteries")
    for job in build.pictures(steps, parts, "cyberbot"):
        n = job[0]
        if n < first or (args.only and n not in args.only):
            continue
        step = steps[n - 1]
        eye, second = build.seen(sights, step, {})
        step.update(id=f"cyberbot-service-{n}", eye=eye)
        if second:
            step["second"] = second
        drawing = build.pulled(library, job, step)
        if n == book["lid"]["step"]:
            drawing = show_lid(library, drawing, book["lid"]["pull"])
        jobs.append(drawing)
    if not jobs or (args.only and set(args.only) != {j[0] for j in jobs}):
        cli.error("Choose steps in the battery section")
    if args.check:
        visibility(library, jobs, steps)
        return
    folder = Path("build/cyberbot")
    folder.mkdir(exist_ok=True)
    prepare.geometry({p[0] for j in jobs for p in j[3]}, prefix="cyberbot-")
    build.draw(jobs, steps, parts, sights, {}, library, folder, prepare.BUILD / "cyberbot-cad.json")


if __name__ == "__main__":
    main()
