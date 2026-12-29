"""Placements and flat cables for lesson robots with NXT motors and an EV3 brick.

plan.json, "leads": {"B": {"cm": 35, "colour": 901, "from": "5", "to": "41:B", "stub": 6, "flat": {}, "points": {"": [...], "loose": [...]}}}
"from" and "to" name a socket by the part that holds it, for the EV3 brick with the port. "points" has the control points of
the centreline between the plugs for each pose of the cable. A step names the first pose "B". The others are "B-loose", where
the last point is the free plug, and any pose in "poses", where the EV3 brick or another unit has moved with its plug.
"poses": {"up": {"to": [0, -130, 0]}} says how far. "stub" is the straight length at each plug in LDraw units.
"flat" gives the direction of the width at a control point, by pose: {"": {"4": [0, 1, 0]}}.
"""
from functools import cache
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE)]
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
    def holes(self, part):
        holes = super().holes(part)
        # The 24-tooth gear uses faces for its central cross. See tools/socket_marks.py.
        if part == "3648b.dat":
            return [*holes, (np.array([0., 0., -9.625]), np.array([0., 0., 9.625]))]
        return holes

    @cache
    def pin_axes(self, part):
        """The block with four pegs has moulded pins too, so that the holes for them are marked."""
        if part in {"48989.dat", "32138.dat"}:
            return [placed(np.array([[0, 0, 0], [0, -20, 0]]), transform)
                    for name, transform in self.refs(part) if name in {"connect.dat", "confric.dat"}]
        return super().pin_axes(part)


class Robot:
    """The plan of one robot with all its placements, by reference number minus one."""

    def __init__(self, name):
        self.name, self.folder = name, HERE / name
        self.book = json.loads((self.folder / "plan.json").read_text(encoding="utf8"))
        lines = build.rows(self.folder / self.book.get("source", "author.ldr"))
        for ref, (_, line) in self.book.get("fix", {}).items():
            lines[int(ref)-1] = line
        self.parts = [build.piece(line) for line in lines + [line for _, line in self.book.get("add", [])]]
        self.steps, self.leads = self.book["steps"], self.book["leads"]
        self.without = set(map(int, self.book.get("without", {})))
        build.check(self.steps, len(self.parts), self.without)

    def pose(self, socket, shift=(0, 0, 0)):
        """The seated plug as a matrix. Its cable leaves along local z and its latch points along y."""
        _, _, at, turn = build.plug(self.parts, socket)
        matrix = np.eye(4)
        matrix[:3] = np.column_stack([np.reshape(turn, (3, 3)), np.add(at, shift)])
        return matrix

    def lead(self, name):
        """Centreline, cross-sections and plugs of a cable."""
        key, _, state = name.partition("-")
        cut = state == "cut"
        if cut:
            state = "out"
        route, moved = self.leads[key], self.book.get("poses", {}).get(state, {})
        if state == "out" and "out" in self.book:
            moved = {"to": self.book["out"], **moved}
        first, inner = self.pose(route["from"], moved.get("from", (0, 0, 0))), np.array(route["points"][state], float)
        points = [ribbon.tail(first), *inner]
        if state == "loose" or state.startswith("loose-"):
            last = ribbon.loose(np.array(points), route.get("level", (0, -1, 0)))
        else:
            last = self.pose(route["to"], moved.get("to", (0, 0, 0)))
            points.append(ribbon.tail(last))
        centres, rings = ribbon.cable(np.array(points), first, last, route.get("flat", {}).get(state, {}), stub=route["stub"])
        if cut:
            return centres[-36:], rings[-36:], [None, last]
        return centres, rings, [first, last]

    def upto(self, step):
        """The parts of the first steps."""
        return {ref for item in self.steps[:step] for ref in item["refs"]}


def tip(plug, length=30):
    """The short end of a cable at a plug that is pulled out."""
    arc, start = np.linspace(-np.pi/2, np.pi/2, 9), ribbon.tail(plug)
    edge = (5 + 3*np.cos(arc))[:, None]*plug[:3, 0] + (3*np.sin(arc))[:, None]*plug[:3, 1]
    steps = np.linspace(0, length, 4)[:, None]*plug[:3, 2]
    return start+steps, (start+np.concatenate((edge, -edge)))+steps[:, None], [plug]


def drawn(rings, plugs):
    """A cable with its plugs as LDraw lines. The cable has the colour of its row, the plugs are black."""
    yield from ribbon.quads(rings)
    for ring in (rings[0], rings[-1]):  # Close the ends of a cable that is cut.
        middle = ring.mean(0)
        for a, b in zip(ring, np.roll(ring, 1, axis=0)):
            yield "3 16 " + " ".join(f"{v:.3f}" for v in np.ravel((middle, a, b)))
    for plug in plugs:
        if plug is not None:
            yield " ".join(["1 0", *(f"{v:.4f}" for v in (*plug[:3, 3], *plug[:3, :3].ravel())), PLUG+".dat"])


def solid(library, part):
    name, _, at, turn = part
    return library.triangles(name + ".dat") @ np.reshape(turn, (3, 3)).T + np.array(at)
