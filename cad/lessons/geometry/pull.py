"""Pull the new parts of a step back along their insertion line and aim the arrows.

A drawing row is [part id, colour, position, matrix], as in render.stages. A move is
(indices, vector): these rows, counted from 0, are drawn shifted by the vector. The
straight way home is the reverse of it. Each line of pins, axles and holes on which parts
come together gets one arrow for every shift. A vector across such a line is an error.
Pins moulded onto a connector, such as those of 48989, are unknown here. Add their arrows by hand.
"""

import argparse
from pathlib import Path

import numpy as np

from connections import Library, placed

GAP = 12  # Shortest gap in LDU in which an arrow still reads as one.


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
    for i, part in enumerate(parts):
        if hasattr(library, "pin_axes"):
            shafts = library.pin_axes(part)
        else:
            shafts = [library.pin_axis(part)] if library.male(part) else []
        for shaft in shafts:
            a, b = placed(shaft, frames[i])
            length = np.linalg.norm(b-a)
            axis = (b-a)/length
            far = np.linalg.norm(np.cross(start-a, axis), axis=1)
            s, e = (start-a) @ axis, (end-a) @ axis
            along = np.abs(e-s)/np.linalg.norm(end-start, axis=1) > .99985
            inside = np.minimum(np.maximum(s, e), length)-np.maximum(np.minimum(s, e), 0)
            for k in np.flatnonzero((owner != i) & (far < 1) & along & (inside > 3)):
                yield i, int(owner[k]), axis, (a, b), (start[k], end[k])


def stopped(library, rows, shift):
    """Yield (pin or axle, part with the hole) where a collar or stop would have to pass the hole on the drawn way home."""
    for male, hole, axis, pin, socket in joints(library, rows):
        if not library.male(f"{rows[male][0]}.dat"):
            continue  # A moulded peg ends at its own connector.
        way = (np.array(shift[hole], float)-np.array(shift[male], float)) @ axis  # The pin goes this way into the hole.
        if abs(way) < 1:
            continue
        middle = (np.mean(socket, axis=0)-pin[0]) @ axis
        low = library.pin_axis(f"{rows[male][0]}.dat")[0][0]
        for start, end in library.collars(f"{rows[male][0]}.dat"):
            if ((start+end)/2-low-middle)*way > 0:  # The collar comes first.
                yield male, hole


def pull(library, rows, moves):
    """Return the shifted rows and the arrows as pairs of points."""
    shift = np.zeros((len(rows), 3))
    for indices, vector in moves:
        if not np.any(vector):
            raise ValueError("A move needs a direction")
        for i in indices:
            if shift[i].any():
                raise ValueError(f"Row {i} moves twice")
            shift[i] = vector
    for male, hole in stopped(library, rows, shift):
        raise ValueError(f"The collar of row {male} ({rows[male][0]}) cannot pass row {hole} ({rows[hole][0]})")
    lines = []  # (a point, axis, {row: (from, to) along the axis after the shift})
    for male, hole, axis, pin, socket in joints(library, rows):
        apart = shift[male]-shift[hole]
        distance = np.linalg.norm(apart)
        pair = f"rows {male} ({rows[male][0]}) and {hole} ({rows[hole][0]})"
        if abs(apart @ axis) < .9998*distance:
            raise ValueError(f"{pair} cannot slide along {apart.round(1).tolist()}")
        # Joints on one line belong together when a part links them. Pins on the far side of the robot do not count.
        same = [line for line in lines if {male, hole} & set(line[2]) and abs(line[1] @ axis) > .9998
                and np.linalg.norm(np.cross(pin[0]-line[0], line[1])) < 1]
        point, direction, parts = same[0] if same else (pin[0], axis, {})
        if not same:
            lines.append((point, direction, parts))
        for other in same[1:]:
            flip, offset = direction @ other[1], (other[0]-point) @ direction
            for i, ends in other[2].items():
                ends = sorted(offset+flip*end for end in ends)
                known = parts.get(i, ends)
                parts[i] = min(ends[0], known[0]), max(ends[1], known[1])
            lines = [line for line in lines if line is not other]
        spans = [sorted(float((end+shift[i]-point) @ direction) for end in ends)
                 for i, ends in ((male, pin), (hole, socket))]
        if distance > .1 and (short := min(spans[0][1], spans[1][1])-max(spans[0][0], spans[1][0])) > 0:
            raise ValueError(f"{pair} still overlap by {short:.0f} LDU, pull further")
        for i, (low, high) in zip((male, hole), spans):
            known = parts.get(i, (low, high))
            parts[i] = min(low, known[0]), max(high, known[1])
    arrows = []
    for point, axis, parts in lines:
        for vector in sorted({tuple(shift[i]) for i in parts if shift[i].any()}):
            if abs(vector @ axis) < .9998*np.linalg.norm(vector):
                continue
            sign = -np.sign(vector @ axis)
            mine = [i for i in parts if tuple(shift[i]) == vector]
            tip = max(max(sign*end for end in parts[i]) for i in mine)
            ahead = [near for i in parts if i not in mine
                     if (near := min(sign*end for end in parts[i])) > tip-1]
            if not ahead:
                continue
            if min(ahead)-tip < GAP:
                raise ValueError(f"Pull row {mine[0]} ({rows[mine[0]][0]}) {GAP+tip-min(ahead):.0f} LDU further")
            arrows.append([(point+axis*sign*place).tolist() for place in (tip, min(ahead)-2)])
    moved = [[pid, colour, (np.array(position)+shift[i]).tolist(), matrix]
             for i, (pid, colour, position, matrix) in enumerate(rows)]
    return moved, arrows


def main():
    from models.render import stages  # noqa: PLC0415 - only for the listing
    cli = argparse.ArgumentParser(description="List the joints that a step closes.")
    cli.add_argument("archive", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("step", type=int)
    options = cli.parse_args()
    groups = [rows for _, rows in stages(options.model)][:options.step]
    old = sum(map(len, groups[:-1]))
    rows = [row for group in groups for row in group]
    for male, hole, axis, *_ in joints(Library(options.archive), rows):
        if max(male, hole) >= old:
            names = " in ".join(f"#{i+1} {rows[i][0]}{' new' if i >= old else ''}" for i in (male, hole))
            print(names, "along", axis.round(2).tolist())


if __name__ == "__main__":
    main()
