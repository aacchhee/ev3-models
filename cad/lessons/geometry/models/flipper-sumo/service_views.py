"""Draw reversible battery service poses from the completed Flipper SumoBot."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[4] / "cad")]
import buildsteps as drawings
from lesson import add_routes, annotate, routed
import prepare
from step_plan import load
from battery_detail import cells


def moved(row, vector):
    name, colour, point, axes = row
    return [name, colour, np.add(point, vector).tolist(), axes]


def lead_ends(plan, parts):
    """Show the last straight piece of each unplugged cable in the port details."""
    routes, flat = {}, {}
    for port in "ABC3":
        spec = plan["flat"][port]
        for i, side in enumerate(["loose", "out"]):
            ref = spec["plugs"][i]
            _, _, origin, axes = parts[ref]
            matrix = np.reshape(axes, (3, 3))
            axis = matrix[:, 2]
            offset = axis * 76 if i else np.zeros(3)
            exit_point = origin + offset + 14 * axis
            end = exit_point + 54 * axis
            name = port + "-" + side
            if name in plan["flat"]:
                continue
            routes[name] = [exit_point.tolist(), end.tolist()][::1 - 2 * i]
            pose = [(end + 14 * axis).tolist(), (matrix @ np.diag([1, -1, -1])).ravel().tolist()]
            flat[name] = dict(spec, offsets=[[0, 0, 0], offset.tolist()], poses=[None, pose][::1 - 2 * i])
    return routes, flat


def stand(low, high):
    """The box or book under the EV3, as LDraw lines."""
    corner = np.array([[(low, high)[bit][axis] for axis, bit in enumerate(np.unravel_index(i, (2, 2, 2)))] for i in range(8)])
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return ["4 19 " + " ".join(f"{v:g}" for v in corner[list(face)].ravel()) for face in faces]


def mouth(plug):
    matrix = np.reshape(plug[3], (3, 3))
    axis = matrix[:, 2]
    # Beyond the outer face of the casing.
    return [(plug[2] + 1.5 * axis).tolist(), axis.tolist()]


def pose(plan, parts, step):
    """Yield the main illustration, then any reverse view or alternative."""
    service = plan["service"]
    spec = service["poses"][step["id"]]
    mode = spec["action"]
    eye = step["eye"]
    module, pins = service["module"], service["pins"]
    leads = {**service["power"], "3": service["colour"]}
    chassis = [row for k, row in parts.items() if k not in [*module, *leads.values()]]
    unit = [parts[k] for k in module]
    if mode == "unplug" or (mode == "module" and spec["out"]):
        unit[module.index(4)] = ["95646", *parts[4][1:]]
    wire = ["cord-4", 0, [0, 0, 0], np.eye(3, dtype=int).ravel().tolist()]

    def arrow(a, b):
        return [a, b] if spec["out"] else [b, a]

    if mode == "turn":
        yield dict(eye=eye, full=[*routed(list(parts.values()), "ABC34"), ["cord-box", 0]], inverted=True)
    elif mode == "charging":
        # The centre of the barrel in 95656 (11186) is 13 LDU above the pack origin.
        socket = [41, -197, 0]
        rows = routed(list(parts.values()), "ABC34")
        yield dict(eye=eye, full=rows, rings=[[socket, [1, 0, 0]]], focus=[socket])
    elif mode == "unplug":
        key = spec["port"]
        connected = spec["connected"]
        base = routed(chassis + unit + [parts[leads[k]] for k in connected],
                      ["4", *connected, *[k + "-loose" for k in leads if k not in connected and k != key]])
        plug = parts[leads[key]]
        target, normal = mouth(plug)
        axis = np.array(normal)
        full = routed([moved(plug, 76 * axis)], [key + "-out"])
        arrows = [arrow(target, (target + 34 * axis).tolist())]
        label = (target + 123 * axis).tolist()
        yield dict(eye=eye, base=base, full=full, arrows=arrows, tags={key: label},
                   focus=[target, label])
    elif mode in ("module", "battery"):
        # Upside down, the helper moves the chassis. All leads stay in by default.
        lift = service["lift"]
        plug_rows = [parts[k] for k in leads.values()]
        lifted = [moved(row, lift) for row in unit + plug_rows + [wire]]
        cords = routed([], [key + "-lift" for key in leads])
        if mode == "module":
            arrows, rings = [], []
            for pin in pins:
                x, y, z = parts[pin][2]
                arrows.append(arrow([x, y-133, z], [x, y-36, z]))
                rings.append([[x, y-10, z], [0, 1, 0]])
            yield dict(eye=eye, base=lifted, full=chassis + cords, arrows=arrows, inverted=True)
            if not spec["out"]:
                yield dict(eye=[.42, 1, .23], full=unit + [wire] + plug_rows,
                           rings=rings, size=820, inverted=True)
            return
        brick = parts[4]
        lifted[module.index(4)][0] = "99141c01"
        names = ["99143"] if spec["out"] else ["95656", "99143"]
        _, height, side = service["slide"]
        for name in names:
            row = [name, 71, *brick[2:]]
            lid = moved(row, [0, 90 + height + lift[1], 0])
            tags = {"AA": lid[2]} if name == "99143" else {}
            arrows = [arrow([x, -341, 0], [x, -282, 0]) for x in (-110, -21)]
            yield dict(eye=eye, full=lifted + [lid], arrows=arrows, tags=tags, inverted=True,
                       size=1100 if name == names[0] else 720)
        side_view = moved(row if spec["out"] else ["95656", 71, *brick[2:]],
                          [0, 90 + height + lift[1], side])
        yield dict(eye=[1, .13, .27], base=chassis + lifted + cords, full=[side_view],
                   arrows=[arrow([-60, -258, 15], [-60, -258, side-100])], inverted=True, size=1030)
    else:
        raise ValueError(f"Unknown service pose {mode}")


def frame(file, eye, full, base=None, arrows=None, rings=None, focus=None, tags=None, size=1200, inverted=False):
    previous = base or []
    return [str(file), eye, previous + full, len(previous), False, arrows or [], inverted,
            rings or [], focus, size, tags or {}]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True, help="Folder from buildsteps.py")
    cli.add_argument("--draw", type=Path, required=True, help="Prepared drawing library")
    cli.add_argument("--only", nargs="+", type=int)
    args = cli.parse_args()
    plan, lines, _ = load(HERE)
    parts = {k: drawings.piece(row) for k, row in lines.items()}
    prepare.BUILD = args.draw.resolve()
    prepare.geometry({p[0] for p in parts.values()} | {"99141c01", "99143", "95656", "95646"},
                     prefix=HERE.name + "-service-")
    source = prepare.BUILD / (HERE.name + "-service-cad.json")
    routes, flat = lead_ends(plan, parts)
    for key, route in plan["service"]["raised"].items():
        routes[key + "-lift"] = route
        flat[key + "-lift"] = dict(plan["flat"][key], offsets=[[0, 0, 0], plan["service"]["lift"]])
    add_routes(source, plan["routes"] | routes, None, parts, plan["flat"] | flat)
    data = json.loads(source.read_bytes())
    data["cord-box.dat"] = stand(*plan["service"]["box"])
    source.write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")
    with TemporaryDirectory() as tmp:
        jobs, extra, trays = [], {}, {}
        for n, step in enumerate(plan["steps"], 1):
            if args.only and n not in args.only:
                continue
            file = args.output / "steps" / f"{HERE.name}-step-{n:02}.png"
            if step["id"] == "mount-brick":
                if min(drawings.read(file)[0].shape[:2]) > 1201:
                    raise ValueError("Rebuild mount-brick with buildsteps.py first")
                rings = []
                for pin in plan["service"]["pins"]:
                    x, y, z = parts[pin][2]
                    rings.append([[x, y-10, z], [0, 1, 0]])
                extra[file] = Path(tmp) / file.name
                jobs.append(frame(extra[file], [.11, 1, .58], [parts[4]], rings=rings, size=1000))
                continue
            if step["id"] not in plan["service"]["poses"]:
                continue
            if step["id"] in ("release-cover", "seat-cover"):
                trays[file] = step["id"] == "release-cover"
            for j, view in enumerate(pose(plan, parts, step)):
                picture = Path(tmp) / str(j) / file.name if j else file
                picture.parent.mkdir(exist_ok=True)
                if j:
                    extra.setdefault(file, []).append(picture)
                jobs.append(frame(picture, **view))
        for job, info in zip(jobs, drawings.render(jobs, source), strict=True):
            path = Path(job[0])
            if info["labels"]:
                pixels, chunks = drawings.read(path)
                drawings.write(path, annotate(pixels, info["labels"]), chunks)
        for file, other in extra.items():
            panels = other if isinstance(other, list) else [other]
            drawings.beside(file, [drawings.framed(drawings.read(p)[0]) for p in panels])
        for file, remove in trays.items():
            drawings.beside(file, [drawings.framed(np.asarray(cells(remove)))])


if __name__ == "__main__":
    main()
