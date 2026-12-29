"""Geometry specific to stable EV3Lessons plans."""
from functools import cache
import json
from pathlib import Path
import sys

import numpy as np

from connections import Library, placed, unit

sys.path.append(str(Path(__file__).resolve().parents[3]))
import ribbon  # noqa: E402
from flat_cable import surface, sweep  # noqa: E402


class LessonLibrary(Library):
    @cache
    def holes(self, part):
        """Include the hub's countersunk pin mouths, beyond the narrow bore."""
        holes = super().holes(part)
        if part != "99617c01.dat":
            return holes
        # 54725.dat has a cylindrical bore from 12 to 28 and a 2 LDU
        # recess at each end. The central axle hole already spans the hub.
        return [(a - unit(b-a)*2, b + unit(b-a)*2) if abs(np.linalg.norm(b-a)-16) < .01
                else (a, b) for a, b in holes]

    @cache
    def pin_axes(self, part):
        """A corner connector has four separate, moulded 1L pins."""
        if part == "55615.dat":
            return [placed(np.array([[0, 0, 0], [0, -20, 0]]), transform)
                    for name, transform in self.refs(part) if name == "connect7.dat"]
        return [self.pin_axis(part)] if self.male(part) else []


def lead(route, parts, end=None):
    """Centreline, rings and plug poses of a flat cable.

    A route in plan.json has "points" along the centreline, "flat" as in ribbon.py, the length "cm" and "plugs", the
    placement IDs of its two 933c01 parts. "moves" shifts the two plugs, for a unit that is taken off with its plug.
    end is the row of a second plug that lies loose, when the route names only one.
    """
    rows = [parts[ref] for ref in route["plugs"]] + ([end] if end else [])
    plugs = []
    for (name, _, at, turn), move in zip(rows, route.get("moves", np.zeros((2, 3))), strict=True):
        if name != "933c01":
            raise ValueError(f"A cable ends in {name}, which is no plug")
        pose = np.eye(4)
        pose[:3] = np.column_stack([np.reshape(turn, (3, 3)), np.add(at, move)])
        plugs.append(pose)
    return *ribbon.cable(route["points"], *plugs, route.get("flat", {})), plugs


def loose(line):
    """The row of a loose plug in "routeEnds"."""
    fields = line.split()
    if len(fields) != 15 or fields[0] != "1":
        raise ValueError(f"Expected a type-1 plug reference, not {line}")
    return [Path(fields[14]).stem, int(fields[1]), *(list(map(float, fields[a:b])) for a, b in ((2, 5), (5, 14)))]


def cable_path(points):
    """Round each bend without changing the socket positions or exit tangents."""
    points = np.asarray(points, float)
    path = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        start = b + .45 * (a-b)
        end = b + .45 * (c-b)
        path.extend((1-t)**2*start + 2*t*(1-t)*b + t*t*end for t in np.linspace(0, 1, 9))
    return np.array([*path, points[-1]])


def flat_lead(points, spec, parts):
    """Triangles of a flat cable in a plan that keeps its routes as polylines and the plugs in "flat".

    Straight runs with rounded corners, where lead() draws a spline. Flipper Sumo and TRACK3R use it.
    parts[ref - 1] is the row of a placement. "offsets" and "poses" place the plugs of an exploded or loose cable.
    """
    poses = []
    for key, offset, override in zip(spec["plugs"], spec.get("offsets", [[0, 0, 0]] * 2),
                                     spec.get("poses", [None, None]), strict=True):
        name, _, origin, rotation = parts[key - 1]
        if name != "933c01":
            raise ValueError(f"Expected a cable plug at part {key}")
        if override is not None:
            origin, rotation = override
        matrix = np.eye(4)
        matrix[:3, :3] = np.reshape(rotation, (3, 3))
        matrix[:3, 3] = np.add(origin, offset)
        poses.append(matrix)
    exits = [pose[:3, 3] + pose[:3, 2] * 14 for pose in poses]
    path = cable_path(points)
    if not np.allclose(path[[0, -1]], exits, atol=.1):
        raise ValueError(f"Lead {spec['plugs']} should start and end at {exits}")
    for pose, i, j in zip(poses, [0, -1], [1, -2], strict=True):
        if unit(path[j] - path[i]) @ pose[:3, 2] < .999:
            raise ValueError(f"Lead {spec['plugs']} bends at the plug")
    return surface(sweep(path, *poses))


def add_routes(source, routes, ends, parts, flat=None):
    """Extend the disposable renderer input only. Cables never enter the parts count.

    parts holds the row of each placement ID. flat is the entry of that name in a plan with polylines.
    """
    if not routes:
        return
    data = json.loads(source.read_bytes())
    for key, route in routes.items():
        end = (ends or {}).get(key)
        if flat and key in flat:
            colour = int(flat[key].get("colour", 0))
            lines = [f"3 {colour} " + " ".join(f"{x:.4f}" for x in triangle.ravel())
                     for triangle in flat_lead(route, flat[key], {ref-1: row for ref, row in parts.items()})]
        else:
            _, rings, _ = lead(route, parts, end and loose(end))
            lines = ribbon.quads(rings)
        # Show a loose plug before its numbered part is seated in a socket.
        data[f"cord-{key}.dat"] = [*lines, *([end] if end else [])]
    source.write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")


def check_leads(names, plan, parts, solids, shell):
    """Check these cables, all plugged in at the same time, against the parts and each other.

    solids are the triangles of all parts but the plugs, shell those of one plug.
    """
    fitted, everything = {}, ribbon.scene(solids)
    for key in names:
        route, end = plan["routes"][key], plan.get("routeEnds", {}).get(key)
        centres, rings, plugs = lead(route, parts, end and loose(end))
        length, flat, edge = ribbon.bends(centres, rings)
        gap = ribbon.gap(everything, rings)
        if length > route["cm"] or flat < 3.5 or edge < 8 or gap <= .5:
            raise ValueError(f"Cable {key}: {length:.1f} cm, bends {flat:.1f} and {edge:.1f} mm, gap {gap:.2f} mm")
        body = ribbon.scene([surface(rings), *(placed(shell, pose) for pose in plugs)])
        for other, (view, line) in fitted.items():
            if min(ribbon.gap(view, rings), ribbon.gap(body, line)) <= .5:
                raise ValueError(f"Cables {key} and {other} touch")
        fitted[key] = body, rings
        print(f"  {key} {length:.1f} of {route['cm']} cm from tip to tip, bends {flat:.1f} mm over the flat and "
              f"{edge:.1f} mm on edge, {gap:.1f} mm from the parts")


def routed(rows, names, routes=None):
    def colour(name):
        route = (routes or {}).get(name)
        return route.get("colour", 0) if isinstance(route, dict) else 0

    return rows + [[f"cord-{name}", colour(name)] for name in names]


def annotate(pixels, labels):
    """Put socket letters on the matching pulled-out plugs or their cables."""
    from PIL import Image, ImageDraw, ImageFont
    image = Image.fromarray(pixels)
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    for label, (x, y) in labels.items():
        size = 22
        x = min(max(x, size+2), image.width-size-2)
        y = min(max(y, size+2), image.height-size-2)
        draw.rounded_rectangle([x-size, y-size, x+size, y+size], radius=6,
                               fill="white", outline="#253541", width=2)
        draw.text((x, y), label, font=font, anchor="mm", fill="#253541")
    return np.asarray(image)


def visibility(library, jobs, plan):
    """Test the actual cameras, including exposed pin tips on both halves of a join."""
    from importlib.util import module_from_spec, spec_from_file_location
    from pathlib import Path
    import pull
    import sight
    path = Path(__file__).resolve().parents[4] / "tools/hole-marks/sight.py"
    spec = spec_from_file_location("hole_marks", path)
    checker = module_from_spec(spec)
    spec.loader.exec_module(checker)
    failed = []
    for n, _, eye, _, before, new, arrows, more in jobs:
        if not more:
            continue
        step = plan[n-1]
        rows, shift, solo = more
        joints = list(pull.joints(library, rows))
        tips = checker.tips(joints, shift, [i for i in range(len(rows)) if i not in solo])
        # Downstream mouths in a stack are checked by the side section.
        marked = sight.marks(library, rows, shift)
        rings = [(c, normal, checker.socket_marks.Socket(k[0], rows[k[0]][0], k[1], arm))
                 for c, normal, k, arm in marked if k]
        solids = [library.triangles(p+".dat") @ np.reshape(m, (3, 3)).T + at + s
                  for (p, _, at, m), s in zip(rows, shift, strict=True)]
        check = checker.Sight(solids, solo, rings, tips=tips)
        holes, hidden = check.look(eye)
        if "second" in step:
            h, p = check.look(step["second"])
            holes &= h
            hidden &= p
        if holes or hidden:
            print(n, step["id"], "hidden", sorted(holes), sorted(hidden))
            print("  try", checker.plan(check, eye))
            failed.append(n)
        else:
            print(n, step["id"], len(rings), "mouths,", len(tips), "tips")
    if failed:
        raise SystemExit(f"Check visibility at {failed}")


class WalkerLibrary(LessonLibrary):
    """Additional gear and joint geometry used when drawing I'm Possible Too."""

    @cache
    def holes(self, part):
        holes = super().holes(part)
        if part == "3648b.dat":
            # A cross made of faces, as in tools/socket_marks.py.
            return [*holes, (np.array([0., 0, -10]), np.array([0., 0, 10]))]
        if part == "92906.dat":
            # The inner cross primitives here describe an axle, not a socket.
            return []
        if part == "42610.dat":
            # Include the recess up to each rim of the pulley.
            return [(np.array([0., 0, -10]), np.array([0., 0, 10]))]
        return holes

    @cache
    def pin_axes(self, part):
        if part == "48989.dat":
            return [placed(np.array([[0, 0, 0], [0, -20, 0]]), matrix)
                    for name, matrix in self.refs(part) if name == "connect.dat"]
        if part == "92906.dat":
            return [np.array([[0., 0, -10], [0., 0, -50]])]
        return super().pin_axes(part)
