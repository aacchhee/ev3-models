"""Draw lesson steps and covers with flat cables, their open sockets and the marks of every hole.

The README.md of each model that uses it, such as nxtbot, has the commands.

"tools": [["1 71 110 110 53.5 ... 4519.dat", [0, 0, -38.5]]] in a step shows a part that only helps there, such as an
axle that pushes another one out. The line places it with its tip just in the hole, so that the hole gets its mark. The
vector says how far in front of that it is drawn. Its arrow stands in "arrows". It belongs to no parts tray and no model.
"""
import argparse
import json
from pathlib import Path

import numpy as np

import leads
from leads import HERE, ROOT, build
import cutaway
from flat_cable import surface
import lesson
import prepare

INK = {901: "#1662c8", 902: "#d35400", 903: "#7b3fa0", 904: "#00875f", 905: "#b0306a", 907: "#8c6d00"}
cutaway.COLOURS.update({25: (252, 150, 55), 151: (216, 220, 226)})  # NXT motor and its hub
PULL = 84  # LDU between a socket and the plug that is drawn in front of it.


class Drawings(leads.Robot):
    def __init__(self, name):
        super().__init__(name)
        self.library = leads.Library(prepare.source("ldraw-library.zip"))
        self.cords = {}
        for name in ("views", "sights"):
            setattr(self, name, json.loads((self.folder / f"{name}.json").read_text(encoding="utf8")))

    def colour(self, name):
        return self.book["leads"][name.partition("-")[0]]["colour"]

    def cord(self, name, rings, plugs, shift=(0, 0, 0), pale=False):
        """Keep a cable for the renderer and return its row. All pale cables have the same grey."""
        self.cords[f"cord-{name}.dat"] = list(leads.drawn(rings, plugs))
        self.library.cords[f"cord-{name}.dat"] = surface(rings)
        return [f"cord-{name}", 72 if pale else self.colour(name), list(map(float, shift)), [1, 0, 0, 0, 1, 0, 0, 0, 1]]

    def open_sockets(self, sockets, eye, off, folder=None):
        """A close-up of sockets, with each plug in front of its own one."""
        rows, arrows, tags, area, seen = [], [], {}, [], set()
        for where in sockets:
            key = next(k for k, route in self.book["leads"].items() if where in (route["from"], route["to"]))
            owner = int(where.partition(":")[0])
            if owner not in seen:
                rows.insert(0, self.parts[owner-1])
                seen.add(owner)
            plug = self.pose(where)
            at, axis = plug[:3, 3].copy(), plug[:3, 2]
            plug[:3, 3] += axis*PULL
            _, rings, plugs = leads.tip(plug)
            rows.append(self.cord(f"{key}-tip-{where.replace(':', '-')}", rings, plugs))
            way = [(at + axis*62).tolist(), (at + axis*4).tolist()]
            arrows.append([way[1], (at + axis*46).tolist()] if off else way)
            tags[f"{key}:{where}"] = (at + axis*(PULL+58)).tolist()
            area += [at - axis*25, at + axis*(PULL+70)]
        # A frame of three by two round the plugs, seen from this side.
        front = np.array(eye, float)/np.linalg.norm(eye)
        right = np.cross([0, -1, 0], front)
        right /= np.linalg.norm(right)
        up, area = np.cross(front, right), np.array(area)
        across, along = area @ right, area @ up
        width = max(np.ptp(across)+90, 1.4*(np.ptp(along)+30))
        height = max(np.ptp(along)+30, width/1.4)
        middle = (across.min()+across.max())/2*right + (along.min()+along.max())/2*up + area.mean(0) @ front*front
        focus = [(middle + x*width/2*right + y*height/2*up).tolist() for x in (-1, 1) for y in (-1, 1)]
        folder = folder or OUT
        return [str(folder / f"{folder.name}.png"), eye, rows, len(seen), True, arrows, False, [], focus, 560, tags]

    def open_brick(self, job):
        """The EV3 brick for AA batteries with its lid taken off."""
        rows = job[3]
        brick = next(i for i, row in enumerate(rows) if row[0] == "95646c01")
        _, _, at, turn = rows[brick]
        lid = np.add(at, np.reshape(turn, (3, 3)) @ [0, 90 + self.book.get("lid", {}).get("pull", 60), 0])
        rows[brick] = ["99141c01", 71, at, turn]
        job[4], job[5], job[7] = len(rows), ["lid"], None
        rows.append(["99143", 71, lid.tolist(), turn])

    def job(self, plain):
        """Add the cables of a step to the pulled apart parts of buildsteps.py."""
        n = plain[0]
        step = {key: value for key, value in self.steps[n-1].items() if key not in ("plugs", "unplug", "sockets")}
        eye, second = build.seen(self.sights, self.steps[n-1], self.views)
        job = list(build.pulled(self.library, plain, step))
        job[2] = eye
        if step.pop("lid", False) or n == self.book.get("lid", {}).get("step"):
            self.open_brick(job)
        fixed, colour = step.pop("fixedRoutes", []), step.pop("routes", [])
        for line, shift in step.pop("tools", []):
            row, (home, apart, solo) = build.piece(line), job[7]
            job[3] = [*job[3], [*row[:2], np.add(row[2], shift).tolist(), row[3]]]
            job[5] = [*job[5], "tool"]
            job[7] = [*home, row], np.vstack([apart, shift]), [*solo, len(home)]
        if not job[5] and "tags" in step:
            job[4] = len(job[3]) if step.get("pale", True) else 0
        carried, tags = step.pop("carried", {}), step.pop("tags", {})
        rows, names = {}, {}
        for name in [*fixed, *colour]:
            centres, rings, plugs = self.lead(name)
            shift = np.array(carried.get(name, (0, 0, 0)), float)
            rows[name] = self.cord(f"{name}-{n:02}", rings, plugs, shift, name in fixed)
            for i, share in enumerate(tags.get(name.partition("-")[0], []) if name in colour else []):
                names[f"{name.partition('-')[0]}:{i}"] = (centres[round(share*(len(centres)-1))] + shift).tolist()
        for unused in ("away", "pale"):
            step.pop(unused, None)
        step.update(eye=eye, tags=names or None)
        step["id"] = f"{self.name}-{n}"
        if second:
            step["second"] = second
        job[3] = [*job[3][:job[4]], *(rows[name] for name in fixed), *job[3][job[4]:], *(rows[name] for name in colour)]
        job[4] += len(fixed)
        return tuple(job), step


def annotate(pixels, labels):
    """Put the letter of the port on each cable, in the colour of the cable."""
    from PIL import Image, ImageDraw, ImageFont
    image = Image.fromarray(pixels)
    pen, half = ImageDraw.Draw(image), 27 if max(image.size) > 800 else 21
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", round(1.33*half))
    for name, (x, y) in labels.items():
        key = name.partition(":")[0]
        x, y = (min(max(v, half+2), size-half-3) for v, size in zip((x, y), image.size))
        pen.rounded_rectangle([x-half, y-half, x+half, y+half], radius=half//2, fill=INK[annotate.colours[key]], outline="white", width=2)
        pen.text((x, y), key, font=font, anchor="mm", fill="white")
    return np.asarray(image)


def socket_panels(book, parts, source, folder, wanted):
    """Use stable part IDs to draw the same socket details as the legacy plans."""
    class Panels(Drawings):
        def __init__(self):
            self.parts, self.cords = parts, {}
            self.book = {"leads": {
                key: {"from": first, "to": last, "colour": book["routes"][key]["colour"]}
                for key, (first, last) in book["sockets"].items()}}

        def cord(self, name, rings, plugs):
            self.cords[f"cord-{name}.dat"] = list(leads.drawn(rings, plugs))
            return [f"cord-{name}", self.colour(name), [0, 0, 0], np.eye(3).ravel().tolist()]

    show = Panels()
    panels = [(step, show.open_sockets(sockets, eye, bool(step.get("off")), folder))
              for n, step in enumerate(book["steps"], 1) if n in wanted
              for sockets, eye in step.get("sockets", [])]
    if not panels:
        return
    data = json.loads(source.read_bytes())
    source.write_text(json.dumps({**data, **show.cords}), encoding="utf8")
    annotate.colours = {key: route["colour"] for key, route in show.book["leads"].items()}
    for step, task in panels:
        task[0] = str(folder / source.name.replace("-cad.json", ".png"))
        labels = build.render([task], source)[0]["labels"]
        step.setdefault("panels", []).append(annotate(build.read(Path(task[0]))[0], labels))
        Path(task[0]).unlink()


def main():
    global OUT, SOURCE
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", help="model folder name")
    cli.add_argument("--only", nargs="+", help="step numbers or cover")
    cli.add_argument("--check", action="store_true", help="only check that every hole of a step can be seen")
    args = cli.parse_args()
    OUT = ROOT / "build" / args.model
    SOURCE = ROOT / "build/lib" / f"{args.model}-cad.json"
    prepare.BUILD = SOURCE.parent
    show = Drawings(args.model)
    wanted = set(args.only or [*map(str, range(1, len(show.steps)+1)), "cover"])
    plain = [{k: v for k, v in step.items() if k not in ("plugs", "unplug", "routes", "fixedRoutes", "tags", "sockets", "carried", "pale")} for step in show.steps]
    found = [show.job(job) for job in build.pictures(plain, show.parts, args.model) if str(job[0]) in wanted]
    jobs, steps = [job for job, _ in found], {job[0]: step for job, step in found}
    plan = [steps.get(n, step) for n, step in enumerate(plain, 1)]
    if args.check:
        return lesson.visibility(show.library, jobs, plan)
    OUT.mkdir(parents=True, exist_ok=True)
    panels = {n: [show.open_sockets(sockets, eye, "unplug" in show.steps[n-1]) for sockets, eye in show.steps[n-1].get("sockets", [])] for n in steps}
    cover = show.book["cover"]
    rows = [show.parts[ref-1] for step in show.steps[:show.book["finished"]] for ref in step["refs"]]
    for name in cover["routes"] if "cover" in wanted else []:
        _, rings, plugs = show.lead(name)
        rows.append(show.cord(name, rings, plugs))
    prepare.geometry({row[0] for job in jobs for row in job[3] if not row[0].startswith("cord-")} | {part[0] for part in show.parts} | {leads.PLUG, "99141c01", "99143"}, prefix=args.model+"-")
    data = json.loads(SOURCE.read_text(encoding="utf8"))
    SOURCE.write_text(json.dumps({**data, **show.cords}), encoding="utf8")
    annotate.colours = {key: route["colour"] for key, route in show.book["leads"].items()}
    lesson.annotate = annotate
    if "cover" in wanted:
        build.render([[str(OUT / f"{OUT.name}.png"), cover["eye"], rows, 0, False, [], False, [], None, 720]], SOURCE)
        (OUT / f"{OUT.name}.png").rename(OUT / "cover.png")
    for n, tasks in panels.items():
        made = []
        for task in tasks:
            labels = build.render([task], SOURCE)[0]["labels"]
            made.append(annotate(build.read(Path(task[0]))[0], labels))
            Path(task[0]).unlink()
        if made:
            plan[n-1]["panels"] = made
    build.draw(jobs, plan, show.parts, show.sights, show.views, show.library, OUT, SOURCE)


if __name__ == "__main__":
    main()
