"""CyberBot's placements and its flat cables.

plan.json, "leads": {"B": {"cm": 35, "colour": 901, "from": "21", "to": "26:B", "stub": 6, "points": {"": [...], "loose": [...]}}}
"from" and "to" name a socket by the part that holds it, for the EV3 brick with the port. "points" has the control points of
the centreline between the plugs for each pose of the cable. A step names the first pose "B". The others are "B-loose", where
the last point is the free plug, and "B-out" for the EV3 brick moved by "out". "B-cut" is the end of "B-out" at the EV3 brick.
"stub" is the straight length at each plug in LDraw units.
"""
from functools import cache
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent)]
import buildsteps as build  # noqa: E402
from connections import placed  # noqa: E402
from lesson import LessonLibrary  # noqa: E402
import ribbon  # noqa: E402

PLUG = "933c01"


class Library(LessonLibrary):
    def __init__(self, archive):
        super().__init__(archive)
        self.cords = {}  # Triangles of the cables in a drawing, by the name of their row.

    def triangles(self, part):
        return self.cords[part] if part in self.cords else super().triangles(part)

    @cache
    def pin_axes(self, part):
        """The block with four pegs has moulded pins too, so that the holes for them are marked."""
        if part == "48989.dat":
            return [placed(np.array([[0, 0, 0], [0, -20, 0]]), transform)
                    for name, transform in self.refs(part) if name == "connect.dat"]
        return super().pin_axes(part)


def load():
    """The plan and all placements, by reference number minus one."""
    book = json.loads((HERE / "plan.json").read_text(encoding="utf8"))
    lines = build.rows(HERE / "author.ldr")
    for ref, (_, line) in book["fix"].items():
        lines[int(ref)-1] = line
    parts = [build.piece(line) for line in lines + [line for _, line in book["add"]]]
    build.check(book["steps"], len(parts), map(int, book["without"]))
    return book, parts


def pose(parts, socket):
    """The seated plug as a matrix. Its cable leaves along local z and its latch points along y."""
    _, _, at, turn = build.plug(parts, socket)
    matrix = np.eye(4)
    matrix[:3] = np.column_stack([np.reshape(turn, (3, 3)), at])
    return matrix


def lead(book, parts, name):
    """Centreline, cross-sections and plugs of a cable. A plug is None where the cable is cut."""
    key, _, state = name.partition("-")
    route, cut = book["leads"][key], state == "cut"
    state = "out" if cut else state
    first, inner = pose(parts, route["from"]), np.array(route["points"][state], float)
    points = [ribbon.tail(first), *inner]
    if state == "loose":
        last = ribbon.loose(np.array(points), (0, -1, 0))
    else:
        last = pose(parts, route["to"])
        if state == "out":
            last[:3, 3] += book["out"]
        points.append(ribbon.tail(last))
    centres, rings = ribbon.cable(np.array(points), first, last, stub=route["stub"])
    if cut:
        return centres[-36:], rings[-36:], [None, last]
    return centres, rings, [first, last]


def tip(plug, length=30):
    """The short end of a cable at a plug that is pulled out."""
    arc, start = np.linspace(-np.pi/2, np.pi/2, 9), ribbon.tail(plug)
    edge = (5 + 3*np.cos(arc))[:, None]*plug[:3, 0] + (3*np.sin(arc))[:, None]*plug[:3, 1]
    steps = np.linspace(0, length, 4)[:, None]*plug[:3, 2]
    return start+steps, (start+np.concatenate((edge, -edge)))+steps[:, None], [plug]


def drawn(rings, plugs):
    """A cable with its plugs as LDraw lines. The cable has the colour of its row, the plugs are black."""
    yield from ribbon.quads(rings)
    for ring in (rings[0], rings[-1]):  # Close the ends for a cable that is cut.
        middle = ring.mean(0)
        for a, b in zip(ring, np.roll(ring, 1, axis=0)):
            yield "3 16 " + " ".join(f"{v:.3f}" for v in np.ravel((middle, a, b)))
    for plug in plugs:
        if plug is not None:
            yield " ".join(["1 0", *(f"{v:.4f}" for v in (*plug[:3, 3], *plug[:3, :3].ravel())), PLUG+".dat"])


def solid(library, part):
    name, _, at, turn = part
    return library.triangles(name + ".dat") @ np.reshape(turn, (3, 3)).T + np.array(at)
