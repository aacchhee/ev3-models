"""Match receiving sockets to their LDraw geometry in the assembled pose."""
from functools import cache
from pathlib import Path
import re
from typing import NamedTuple

import numpy as np


class Socket(NamedTuple):
    row: int
    part: str
    centre: tuple
    arm: tuple | None  # Direction of one arm of the cross, or None for a round hole.


@cache
def axle_sockets(library, part):
    """Follow subfiles so a beam with mixed holes is classified hole by hole."""
    result = []
    # LDraw 3648b models the central cross using faces rather than an
    # axle-hole primitive. Match the local Z span in connections.Library.
    # 3648 is the same gear under its old number.
    if Path(part).stem.lower() in ("3648", "3648b"):
        result.append((np.array([0., 0, -10]), np.array([0., 0, 20]), np.array([1., 0, 0])))
    stack = [(part, np.eye(4))]
    while stack:
        group, parent = stack.pop()
        for child, transform in library.refs(group):
            world = parent @ transform
            key = Path(child).name
            if re.match(r"axl(e|\d)ho", key):
                result.append((world[:3, 3], world[:3, 1], world[:3, 0]))
            elif "ldraw/p/" + str(child) not in library.names or key.startswith("bush"):
                stack.append((child, world))
    return result


def cross_arm(library, row, ends):
    """Return a world-space arm direction only for an overlapping axle-hole primitive."""
    part, _, centre, matrix = row
    rotation = np.reshape(matrix, (3, 3))
    a, b = np.asarray(ends)
    delta = b - a
    span = np.linalg.norm(delta)
    direction = delta / span
    for origin, axis, arm in axle_sockets(library, part + ".dat"):
        start = rotation @ origin + centre - a
        end = start + rotation @ axis
        if max(np.linalg.norm(np.cross(p, direction)) for p in (start, end)) > .3:
            continue
        low, high = sorted((start @ direction, end @ direction))
        if min(high, span) - max(low, 0) < .1:
            continue
        vector = rotation @ arm
        vector -= direction * (vector @ direction)
        if np.linalg.norm(vector) > 1e-6:
            return tuple((vector / np.linalg.norm(vector)).tolist())
    return None


def marks(library, rows, shifts, joints):
    """Include both mouths of every engaged socket, even on a fully used connector."""
    result, seen = [], set()
    for male, hole, _, _, ends in joints:
        if np.linalg.norm(shifts[male] - shifts[hole]) < .1:
            continue
        a, b = np.asarray(ends) + shifts[hole]
        key = Socket(hole, rows[hole][0], tuple(((a + b) / 2).round(3).tolist()),
                     cross_arm(library, rows[hole], ends))
        if key in seen:
            continue
        seen.add(key)
        normal = (b - a) / np.linalg.norm(b - a)
        result.extend(((a, -normal, key), (b, normal, key)))
    return result


def cross_outline(centre, normal, arm):
    """Cross in the plane of the socket, in LDraw units."""
    u = np.asarray(arm)
    v = np.cross(normal, u)
    return np.array([centre + normal * .8 + x * u + y * v for x, y in (
        (-2.6, -8), (2.6, -8), (2.6, -2.6), (8, -2.6), (8, 2.6), (2.6, 2.6),
        (2.6, 8), (-2.6, 8), (-2.6, 2.6), (-8, 2.6), (-8, -2.6), (-2.6, -2.6))])


def cross_samples(centre, normal, arm):
    vertices = cross_outline(centre, normal, arm)
    midpoints = (vertices + np.roll(vertices, 1, axis=0)) / 2
    return np.concatenate([vertices, midpoints])


def draw_cross(draw, points, green, width):
    draw.polygon(points, fill=green + (255,))
    draw.line([*points, points[0]], fill=(255, 255, 255, 255), width=width, joint="curve")


def renderer_mark(centre, normal, arm):
    """The optional third field carries the vertices of a projected cross."""
    result = [np.asarray(centre).tolist(), np.asarray(normal).tolist()]
    if arm is not None:
        result.append(cross_outline(centre, normal, arm).tolist())
    return result
