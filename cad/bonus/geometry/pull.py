"""Pull the new parts of a step back along their insertion line and aim the arrows.

A drawing row is [part id, colour, position, matrix], as in render.stages. A move is
(indices, vector): these rows, counted from 0, are drawn shifted by the vector. The
straight way home is the reverse of it. Vectors add up when a row is in several moves, so
a pin can leave a unit that is itself pulled out. Each line of pins, axles and holes on
which parts come together gets one arrow for every shift. A vector across such a line is
an error, and so is a hole that would have to pass the collar of a pin. Pins and axle ends
moulded onto a connector, such as those of 48989, count too.
"""

import argparse
from functools import cache
from pathlib import Path
import re

import numpy as np

from connections import Library, placed

GAP = 12  # Shortest gap in LDU in which an arrow still reads as one.


@cache
def pegs(library, part):
    """Ends of the pins and axles moulded onto a part that is neither, from its primitives."""
    found, stack = [], [(part, np.eye(4))]
    while stack:
        group, base = stack.pop()
        for child, transform in library.refs(group):
            if re.match(r"(connect|confric)\d*\.dat|axleend20\.dat", Path(child).name):
                # These primitives stand on the origin and point to -Y.
                tip = library.triangles(child)[:, :, 1].min()
                found.append(placed(np.array([[0, 0, 0], [0, tip, 0]]), base @ transform))
            elif "ldraw/p/" + str(child) not in library.names:
                stack.append((child, base @ transform))
    return found


@cache
def stops(library, part):
    """Centres of the collars and stops on a pin or axle, in LDU from its first end."""
    points = library.triangles(part).reshape(-1, 3)
    wide = np.unique(points[np.linalg.norm(points[:, 1:], axis=1) > 6.95][:, 0])
    if not len(wide):
        return []
    return [(group[0]+group[-1])/2 - points[:, 0].min()
            for group in np.split(wide, np.flatnonzero(np.diff(wide) > 8)+1)]


def joints(library, rows):
    """Yield (row in the hole, row with the hole, axis, inside ends, hole ends)."""
    parts = [f"{row[0]}.dat" for row in rows]
    frames = []
    for _, _, position, matrix in rows:
        frame = np.eye(4)
        frame[:3, :3], frame[:3, 3] = np.reshape(matrix, (3, 3)), position
        frames.append(frame)
    holes = [(i, *placed(np.array(ends), frames[i]))
             for i, part in enumerate(parts) for ends in library.holes(part)]
    if not holes:
        return
    owner = np.array([h[0] for h in holes])
    start, end = (np.array([h[k] for h in holes]) for k in (1, 2))
    pins = [(i, *placed(ends, frames[i])) for i, part in enumerate(parts)
            for ends in ([library.pin_axis(part)] if library.male(part) else pegs(library, part))]
    for i, a, b in pins:
        length = np.linalg.norm(b-a)
        axis = (b-a)/length
        far = np.linalg.norm(np.cross(start-a, axis), axis=1)
        s, e = (start-a) @ axis, (end-a) @ axis
        along = np.abs(e-s)/np.linalg.norm(end-start, axis=1) > .99985
        inside = np.minimum(np.maximum(s, e), length)-np.maximum(np.minimum(s, e), 0)
        for k in np.flatnonzero((owner != i) & (far < 1) & along & (inside > 3)):
            yield i, int(owner[k]), axis, (a, b), (start[k], end[k])


def pull(library, rows, moves, names=None):
    """Return the shifted rows and the arrows as pairs of points. names label the rows in errors."""
    names = [f"{name} ({row[0]})" for name, row in zip(names or [f"row {i}" for i in range(len(rows))], rows)]
    shift = np.zeros((len(rows), 3))
    for indices, vector in moves:
        shift[list(indices)] += vector
    lines = []  # (a point, axis, {row: (from, to) along the axis}, pairs of rows)
    for male, hole, axis, pin, socket in joints(library, rows):
        apart = shift[male]-shift[hole]
        distance = np.linalg.norm(apart)
        pair = f"{names[male]} and {names[hole]}"
        if abs(apart @ axis) < .9998*distance:
            raise ValueError(f"{pair} cannot slide along {apart.round(1).tolist()}")
        # An axle that goes into the hollow stop end of a red pin counts as the hole here. It meets no collar.
        if distance > .1 and library.male(part := f"{rows[male][0]}.dat") and not library.male(f"{rows[hole][0]}.dat"):
            # The hole passes this stretch of the pin on its way to the seat.
            way = [(end-pin[0]) @ axis - far for end in socket for far in (0, apart @ axis)]
            if any(min(way)+4 < stop < max(way)-4 for stop in stops(library, part)):
                raise ValueError(f"{pair} meet at the collar. The other end goes in first")
        for point, direction, parts, pairs in lines:
            if abs(direction @ axis) > .9998 and np.linalg.norm(np.cross(pin[0]-point, direction)) < 1:
                break
        else:
            point, direction, parts, pairs = pin[0], axis, {}, []
            lines.append((point, direction, parts, pairs))
        spans = [sorted(float((end-point) @ direction) for end in ends) for ends in (pin, socket)]
        slide = apart @ direction
        if distance > .1 and (short := min(spans[0][1]+slide, spans[1][1])-max(spans[0][0]+slide, spans[1][0])) > 0:
            raise ValueError(f"{pair} still overlap by {short:.0f} LDU, pull further")
        pairs.append((male, hole))
        for i, (low, high) in zip((male, hole), spans):
            known = parts.get(i, (low, high))
            parts[i] = min(low, known[0]), max(high, known[1])
    arrows = []
    for point, axis, parts, pairs in lines:
        ways = set()
        for pair in pairs:
            # The part that is pulled further goes to the other one. Pulled apart, both move.
            seat, part = sorted(pair, key=lambda i: np.linalg.norm(shift[i]))
            if abs(way := (shift[seat]-shift[part]) @ axis) > .1:
                ways.add((tuple(shift[part]), np.sign(way)))
                if (shift[seat] @ axis)*(shift[part] @ axis) < -.1:
                    ways.add((tuple(shift[seat]), -np.sign(way)))
        for vector, sign in sorted(ways):
            slide = {i: shift[i] @ axis for i in parts}
            aside = vector-(vector @ axis)*axis
            level = [i for i in parts if np.allclose(shift[i]-slide[i]*axis, aside, atol=.5)]
            mine = [i for i in level if tuple(shift[i]) == vector]
            tip = max(max(sign*(end+slide[i]) for end in parts[i]) for i in mine)
            ahead = [near for i in level if i not in mine
                     if (near := min(sign*(end+slide[i]) for end in parts[i])) > tip-1]
            if min(ahead)-tip < GAP:
                raise ValueError(f"Pull {names[mine[0]]} {GAP+tip-min(ahead):.0f} LDU further")
            arrows.append([(point+aside+axis*sign*place).tolist() for place in (tip, min(ahead)-2)])
    moved = [[pid, colour, (np.array(position)+shift[i]).tolist(), matrix]
             for i, (pid, colour, position, matrix) in enumerate(rows)]
    return moved, arrows


def outwards(library, rows, arrows):
    """For parts that come off: each arrow as a line from its hole and an arrow away from the far side of these rows."""
    corners = np.concatenate([library.triangles(f"{pid}.dat").reshape(-1, 3) @ np.reshape(matrix, (3, 3)).T + position
                              for pid, _, position, matrix in rows])
    lines = []
    for end, hole in np.array(arrows):
        way = (end-hole) / np.linalg.norm(end-hole)
        near = corners[np.linalg.norm(np.cross(corners-end, way), axis=1) < 20]
        start = end + way*(((near-end) @ way).max()+6)
        lines += [[hole.tolist(), end.tolist()], [start.tolist(), (start+44*way).tolist()]]
    return lines


def main():
    from models.render import stages  # noqa: PLC0415 - only for the listing
    cli = argparse.ArgumentParser(description="List the joints that a step closes.")
    cli.add_argument("archive", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("step", type=int)
    options = cli.parse_args()
    groups = [rows for _, rows in stages(options.model, empty=True)][:options.step]
    old = sum(map(len, groups[:-1]))
    rows = [row for group in groups for row in group]
    for male, hole, axis, *_ in joints(Library(options.archive), rows):
        if max(male, hole) >= old:
            names = " in ".join(f"#{i+1} {rows[i][0]}{' new' if i >= old else ''}" for i in (male, hole))
            print(names, "along", axis.round(2).tolist())


if __name__ == "__main__":
    main()
