"""Draw the Seesaw guide with its two flat cables and refresh its texts. README.md lists the commands."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GUIDE = ROOT / "studio/guides/lessons"
sys.path[:0] = [str(HERE.parent), str(ROOT / "cad")]
import buildsteps as sheets  # noqa: E402
import guides  # noqa: E402
import lesson  # noqa: E402
import ribbon  # noqa: E402
from connections import placed  # noqa: E402

EV3 = 174
CREDIT = [
    "Design by Young-jun Yi, JUNA Studio, Funers · © 2020 EV3Lessons.com · Redrawn by Brick Studio with parts from LDraw.org (CC BY 2.0 and 4.0) · CC BY-NC-SA 4.0",
    "Design av Young-jun Yi, JUNA Studio, Funers · © 2020 EV3Lessons.com · Tegnet på nytt av Brick Studio med deler fra LDraw.org (CC BY 2.0 og 4.0) · CC BY-NC-SA 4.0",
    "Модель — Young-jun Yi, JUNA Studio, Funers · © 2020 EV3Lessons.com · Перерисовано Brick Studio с деталями LDraw.org (CC BY 2.0 и 4.0) · CC BY-NC-SA 4.0",
    "Entwurf von Young-jun Yi, JUNA Studio, Funers · © 2020 EV3Lessons.com · Neu gezeichnet von Brick Studio mit Teilen von LDraw.org (CC BY 2.0 und 4.0) · CC BY-NC-SA 4.0",
]

book = json.loads((HERE / "plan.json").read_text(encoding="utf8"))
routes, poses = book["routes"], {k: np.array(v, float) for k, v in book["poses"].items()}
parts = {n-1: sheets.piece(line) for n, line in enumerate(sheets.rows(HERE / "model.ldr"), 1)}


class Library(lesson.LessonLibrary):
    def pin_axes(self, part):
        """The connector 48989 has four moulded pins."""
        if part != "48989.dat":
            return super().pin_axes(part)
        return [placed(np.array([[0, 0, 0], [0, -20, 0]]), at)
                for name, at in self.refs(part) if str(name).startswith("connect")]


def move(row, pose):
    """A part of the EV3 unit while the EV3 is lifted or turned."""
    part, colour, at, turn = row
    pose = poses[pose]
    return [part, colour, (pose[:3, :3] @ at + pose[:3, 3]).tolist(), (pose[:3, :3] @ np.reshape(turn, (3, 3))).ravel().tolist()]


def matrix(row):
    out = np.eye(4)
    out[:3, :3], out[:3, 3] = np.reshape(row[3], (3, 3)), row[2]
    return out


def cable(name):
    """Centreline, sections and both plugs of a cable. The second plug sits in the EV3 and moves with it."""
    route = routes[name]
    ends = [sheets.plug(parts, where) for where in route["plugs"]]
    if "pose" in route:
        ends[1] = move(ends[1], route["pose"])
    plugs = [matrix(row) for row in ends]
    return *ribbon.cable(route["points"], *plugs, route["flat"]), plugs, ends


def cords(source, names):
    """Put the cables into the scratch file of the renderer."""
    data = json.loads(source.read_bytes())
    for name in names:
        data[f"cord-{name}.dat"] = list(ribbon.quads(cable(name)[1]))
    source.write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")


def annotate(pixels, labels):
    """Write the port letter beside each end of a cable, in a frame of its colour."""
    image = Image.fromarray(pixels)
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    for label, (x, y) in labels.items():
        ink = {"B": "#d9720c", "C": "#1662c8"}[label[0]]
        x, y = min(max(x, 27), image.width-28), min(max(y, 27), image.height-28)
        draw.rounded_rectangle([x-24, y-24, x+24, y+24], radius=7, fill="white", outline=ink, width=5)
        draw.text((x, y), label[0], font=font, anchor="mm", fill="#253541")
    return np.asarray(image)


def legacy_steps(views=False):
    """Resolve named views before sending the old renderer its positional steps."""
    steps = [dict(step) for step in book["steps"]]
    ids = [step.pop("id") for step in steps]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"[a-z][a-z0-9-]*", i) for i in ids):
        raise ValueError("Invalid or duplicate step ID")
    by_id = dict(zip(ids, steps))
    for key, extra in book["drawing"].items():
        step = by_id[key]
        if views:
            step.update(extra)
    return steps


def socket(where, name, distance):
    """A plug pulled out of its socket, with a short end of its cable."""
    row = sheets.plug(parts, where)
    axis = matrix(row)[:3, 2]
    seat = np.array(row[2])
    row = [row[0], 0, (seat + axis*distance).tolist(), row[3]]
    pose = matrix(row)
    tail = np.linspace(ribbon.tail(pose), ribbon.tail(pose) + axis*34, 3)
    after = np.eye(4)
    after[:3] = np.column_stack([pose[:3, 0], -pose[:3, 1], -pose[:3, 2], tail[-1] + axis*14])
    rings = ribbon.sweep(tail, pose, after)
    lines = list(ribbon.quads(rings))
    for ring in (rings[0], rings[-1]):  # Close the cut end.
        lines += ["3 16 " + " ".join(f"{v:.3f}" for v in np.ravel([ring[0], ring[i], ring[i+1]])) for i in range(1, len(ring)-1)]
    arrow = [(seat + axis*distance + axis*-2).tolist(), (seat + axis*4).tolist()]
    return row, lines, arrow


def details(step, file, source):
    """Close-ups with the plugs in front of their sockets, or of the catches of the battery lid."""
    data = json.loads(source.read_bytes())
    tasks = []
    for k, detail in enumerate(step["closeups"], 1):
        rows = [parts[r-1] for r in detail["show"]]
        for where, name in detail.get("seated", {}).items():  # Plugs that stay in, with a short end of their cable.
            row, lines, _ = socket(where, name, 0)
            key = f"seated-{k}-{name}"
            data[key+".dat"] = lines
            rows += [row, [key, routes[name]["colour"]]]
        fresh, arrows, focus = [], [*detail.get("arrows", [])], list(detail.get("focus", []))
        for where, name in detail.get("plugs", {}).items():
            row, lines, arrow = socket(where, name, detail.get("distance", 60))
            key = f"tail-{k}-{name}"
            data[key+".dat"] = lines
            fresh += [row, [key, routes[name]["colour"]]]
            arrows.append(arrow)
            seat, axis = np.array(sheets.plug(parts, where)[2]), matrix(row)[:3, 2]
            focus += [(seat + axis*far + side).tolist() for far in (-14, 116) for side in (-24, 24)]
        rows, before = rows + fresh, len(rows) if fresh else 0
        tasks.append([str(file.with_name(f"{file.stem}-{k}.png")), detail["eye"], rows, before, bool(fresh), arrows, bool(detail.get("flip")), [],
                      focus or None, step.get("size", 620), detail.get("tags")])
    source.write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")
    found = sheets.render(tasks, source)
    panels = []
    for task, seen in zip(tasks, found, strict=True):
        path = Path(task[0])
        pixels = sheets.read(path)[0]
        panels.append(sheets.framed(annotate(pixels, seen["labels"]) if seen.get("labels") else pixels))
        path.unlink()
    return panels


def open_battery(job):
    """The EV3 in the hand with its lid taken off. Both cables stay in."""
    n, file, eye, rows, before, new, *_ = job
    spec = book["drawing"][book["steps"][n-1]["id"]]
    pose, brick = spec["pose"], parts[EV3-1]
    turn = np.reshape(brick[3], (3, 3))
    lid = move(["99143", 71, (np.array(brick[2]) + turn @ [0, 90, 0]).tolist(), brick[3]], pose)
    out = poses[pose][:3, :3] @ turn @ [0, 1, 0]
    side = poses[pose][:3, :3] @ turn @ [1, 0, 0]
    along = poses[pose][:3, :3] @ turn @ [0, 0, 1]
    seat = np.array(lid[2])
    # From each catch of the EV3 to the tab of the lid that leaves it.
    arrows = [[(seat + side*94 + along*z + out*4).tolist(), (seat + side*94 + along*z + out*(spec["lid"]-40)).tolist()] for z in (-50, 50)]
    lid[2] = (seat + out*spec["lid"]).tolist()
    old = [parts[i-1] for i in range(1, len(parts)+1) if i != EV3] + [sheets.plug(parts, where) for where in ("1", "75")]
    body = move(["99141c01", *brick[1:]], pose)
    ends = [move(sheets.plug(parts, f"{EV3}:{port}"), pose) for port in "BC"]
    near = [seat + out*o + side*s + along*z for o in (-120, spec["lid"]+30) for s in (-110, 110) for z in (-150, 150)]
    return n, file, eye, [*old, *([p, 0, at, m] if p == "933c01" else [p, c, at, m] for p, c, at, m in [body, *ends]), lid], len(old), new, arrows, near


def arm_options(source, file):
    """Rotate the two links to the other intersection of the elbow circles."""
    right = [parts[i-1] for i in (15, 16, 65, 66, 67, 68, 69)]
    shoulder, hand, elbow = [np.array(right[i][2]) for i in (1, 3, 5)]
    span = hand[1:] - shoulder[1:]
    arm = elbow[1:] - shoulder[1:]
    low = shoulder[1:] + 2 * span * (arm @ span) / (span @ span) - arm
    wrong = right[:4]
    for row, joint in zip(right[4:], (shoulder, hand, hand)):
        part, colour, point, turn = row
        dy, dz = elbow[1:] - joint[1:]
        ly, lz = low - joint[1:]
        angle = np.arctan2(lz, ly) - np.arctan2(dz, dy)
        c, s = np.cos(angle), np.sin(angle)
        rot = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        wrong.append([part, colour, (joint+rot@(point-joint)).tolist(),
                      (rot @ np.reshape(turn, (3, 3))).ravel().tolist()])
    files = [file.with_name(f"seesaw-step-22-{i}.png") for i in range(2)]
    sheets.render([[str(path), [-1, -.075, .15], rows, 0, True, [], False, [], None, 510]
                   for path, rows in zip(files, (right, wrong))], source)
    return sheets.compare(*files)


def draw(folder, output, only):
    import prepare
    plan = legacy_steps(views=True)
    wanted = set(range(1, len(plan)+1)) | {0}
    if only:
        wanted = set()
        for token in only.split(","):
            if token == "cover":
                wanted.add(0)
                continue
            first, last = int(token.split("-")[0]), int(token.split("-")[-1])
            if not 1 <= first <= last <= len(plan):
                raise SystemExit(f"Unknown step {token}")
            wanted |= set(range(first, last+1))
    known = json.loads((HERE / "views.json").read_text(encoding="utf8"))
    sights = json.loads((HERE / "sights.json").read_text(encoding="utf8"))
    library = Library(folder / "ldraw-library.zip")
    prepare.BUILD = folder.resolve()
    (output / "steps").mkdir(parents=True, exist_ok=True)
    jobs = [job for job in sheets.pictures(plan, parts, "seesaw") if job[0] in wanted]
    prepare.geometry({p[0] for p in parts.values()} | {"933c01", "99141c01", "99143"}, prefix="seesaw-")
    source = prepare.BUILD / "seesaw-cad.json"
    cords(source, routes)
    special = [job for job in jobs if "pose" in plan[job[0]-1]]
    plain = [sheets.pulled(library, job, plan[job[0]-1]) for job in jobs if job not in special]
    # The main picture of the cable step shows the plugs in their sockets. Its close-ups show the way in.
    plain = [(*job[:3], job[7][0], *job[4:6], [], None) if plan[job[0]-1].get("seated") else job for job in plain]
    with patch.object(lesson, "annotate", annotate):
        if plain:
            sheets.draw(plain, plan, parts, sights, known, library, output / "steps", source, routes)
    for job in special:
        n, file, eye, rows, before, _, arrows, near = open_battery(job)
        file, names = output / "steps" / file, plan[n-1]["routes"]
        rows = lesson.routed(rows, names, routes)
        whole = file.with_name(f"{file.stem}-whole.png")
        found, _ = sheets.render([[str(file), eye, rows, before, True, arrows, False, [], [p.tolist() for p in near], 1200, plan[n-1]["tags"]],
                                  [str(whole), eye, rows, before, True, [], False, [], None, 300, None]], source)
        pixels, chunks = sheets.read(file)
        sheets.write(file, annotate(pixels, found["labels"]), chunks)
        fits = sheets.corner(file, sheets.read(whole)[0], found["grid"])
        whole.unlink()
        print(f"step {n}: battery lid" + ("" if fits else " without room for the whole robot"))
    for job in jobs:
        step, file = plan[job[0]-1], output / "steps" / job[1]
        panels = details(step, file, source) if "closeups" in step else []
        if job[0] == 22:
            panels.extend(arm_options(source, file))
        if step.get("cells"):
            from battery_detail import cells
            wide = step.get("size", 620)
            panels.append(sheets.framed(np.asarray(cells().resize((wide, wide*429//620), Image.Resampling.LANCZOS))))
        if panels:
            sheets.beside(file, panels)
    if 0 in wanted:
        cover = book["cover"]
        rows = [*parts.values(), *(sheets.plug(parts, where) for name in "BC" for where in routes[name]["plugs"])]
        rows = lesson.routed([[p, 0 if p == "933c01" else c, at, m] for p, c, at, m in rows], "BC", routes)
        sheets.render([[str(output / "seesaw.png"), cover["eye"], rows, 0, False, [], False, [], None, 1200],
                       [str(output / "seesaw-reference.png"), cover["eye"], rows, 0, False, [], False, [], None, 1100]], source)


def texts():
    """All generated texts by their place in the repository."""
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / "seesaw"
        folder.mkdir()
        (folder / "plan.json").write_text(json.dumps(dict(book, steps=legacy_steps())), encoding="utf8")
        for name in ("model.ldr", "sights.json", "views.json"):
            shutil.copyfile(HERE / name, folder / name)
        with patch.object(sheets, "HERE", folder.parent), patch.object(sys, "argv", ["buildsteps.py", "seesaw"]), redirect_stdout(StringIO()):
            sheets.main()
        out = {HERE / name: (folder / name).read_text(encoding="utf8") for name in ("order.ldr", "STEPS.md", "public.yml")}
        # The grouped reference guide still expects the pages in the old folder.
        old = Path(tmp) / "cad/geometry/models/seesaw"
        old.mkdir(parents=True)
        for name in ("model.ldr", "steps.json"):
            shutil.copyfile(HERE / name, old / name)
        shutil.copytree(GUIDE / "ev3lessons/seesaw", Path(tmp) / "lessons/ev3lessons/seesaw")
        with patch.object(guides, "HERE", old.parent), redirect_stdout(StringIO()):
            doc, _ = guides.document("seesaw")
    out[HERE / "BUILD.md"] = doc.replace("../../../../lessons/ev3lessons/", "../../../../../studio/guides/lessons/ev3lessons/")
    out[HERE / "STEPS.md"] = out[HERE / "STEPS.md"].replace("](steps/seesaw-step-", "](../../../../../studio/guides/lessons/cad-tracked/seesaw-step-")
    path = GUIDE / "ev3lessons.yml"
    source = path.read_text(encoding="utf8")
    start = source.index("\nseesaw:\n") + len("\nseesaw:\n")
    end = start + re.search(r"(?m)^\S", source[start:]).start()
    head = (f"  credit: {json.dumps(CREDIT, ensure_ascii=False)}\n  license: https://creativecommons.org/licenses/by-nc-sa/4.0/\n  pages: 16\n")
    out[path] = source[:start] + head + out[HERE / "public.yml"].rstrip() + "\n\n" + source[end:]
    return out


def check(files):
    for path, text in files.items():
        if path.read_text(encoding="utf8") != text:
            raise SystemExit(f"Stale {path.relative_to(ROOT)}. Run generate.py.")
    steps = [s for c in yaml.safe_load(files[HERE / "public.yml"])["chapters"] for s in c["steps"]]
    pictures = [GUIDE / "cad-tracked" / f"{s['plate']}.png" for s in steps if "plate" in s] + [GUIDE / "cad-covers/seesaw.png"]
    for path in pictures:
        with Image.open(path) as image:
            if not image.info["Source"].endswith("/Seesaw.pdf") or image.info["License"] != guides.LICENCE:
                raise SystemExit(f"Credit of {path.name}")
            image.verify()
    print(f"Seesaw: {len(steps)} steps in four languages, {len(pictures)} pictures")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="only compare the saved texts and pictures with the plan")
    cli.add_argument("--draw", type=Path, metavar="FOLDER", help="folder with ldraw-library.zip")
    cli.add_argument("--output", type=Path, default=ROOT / "build/seesaw", help="folder for the drawings")
    cli.add_argument("--only", help="steps to draw, such as 7,41-46,cover")
    args = cli.parse_args()
    if args.draw:
        return draw(args.draw, args.output.resolve(), args.only)
    files = texts()
    if not args.check:
        for path, text in files.items():
            path.write_text(text, encoding="utf8", newline="\n")
    check(files)


if __name__ == "__main__":
    main()
