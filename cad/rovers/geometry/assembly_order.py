"""Check the modeled order of Technic pin installation."""

from functools import cache
import re

import numpy as np

from connections import placed


# Local X of the wider collar between the two seating surfaces.
COLLARS = {
    "2780.dat": 0,
    "3673.dat": 0,
    "3749.dat": -1,
    "43093.dat": -1,
    "6558.dat": -10,
    "32556.dat": -10,
    "32556a.dat": -10,
}
PEG = re.compile(r"(?:connect|confric)\d*\.dat")


@cache
def fixed_pegs(library, part):
    """Find built-in pegs, including those in nested part geometry."""
    result = []
    pending = [(part, np.eye(4))]
    while pending:
        item, base = pending.pop()
        for child, transform in library.refs(item):
            world = base @ transform
            if PEG.fullmatch(str(child)):
                longitudinal = library.triangles(child)[:, :, 1]
                endpoints = np.array([[0, longitudinal.min(), 0],
                                      [0, longitudinal.max(), 0]])
                result.append(placed(endpoints, world))
            elif "ldraw/p/" + str(child) not in library.names:
                pending.append((child, world))
    return result


def collar_issues(library, rows):
    """Report a collar between already connected receivers in the modeled sequence."""
    sockets = [(index, *placed(np.array([a, b]), transform))
               for index, (_, part, transform) in enumerate(rows)
               if not library.male(part)
               for a, b in library.holes(part)]
    if not sockets:
        return
    owners = np.array([owner for owner, _, _ in sockets])
    starts = np.array([a for _, a, _ in sockets])
    ends = np.array([b for _, _, b in sockets])
    axes = ends - starts
    axes /= np.linalg.norm(axes, axis=1)[:, None]
    order = sorted(range(len(rows)), key=lambda i: (rows[i][0], i))
    position = {index: rank for rank, index in enumerate(order)}
    links = [[] for _ in rows]
    collar_sides = {}

    def seat(a, b):
        length = np.linalg.norm(b - a)
        axis = (b - a) / length
        start, end = (starts - a) @ axis, (ends - a) @ axis
        lo, hi = np.minimum(start, end), np.maximum(start, end)
        coaxial = (np.abs(axes @ axis) > .99985) & (
            np.linalg.norm(np.cross(starts - a, axis), axis=1) < 1)
        return axis, lo, hi, coaxial & (np.minimum(hi, length) - np.maximum(lo, 0) > 4)

    def join(index, receivers, loose_pin):
        for receiver in set(map(int, receivers)) - {index}:
            first, last = sorted((index, receiver), key=position.__getitem__)
            # Pins added in this stage can be prepared together in one free
            # subassembly. A pin from an earlier stage is already installed.
            deferred = loose_pin and rows[index][0] == rows[last][0]
            links[last].append((first, deferred))

    for index, (_, part, transform) in enumerate(rows):
        if not library.male(part):
            for peg in fixed_pegs(library, part):
                _, _, _, seated = seat(*placed(peg, transform))
                join(index, owners[seated], loose_pin=False)
            continue
        a, b = placed(library.pin_axis(part), transform)
        axis, lo, hi, seated = seat(a, b)
        join(index, owners[seated], loose_pin=True)
        if part in COLLARS:
            collar = (placed(np.array([COLLARS[part], 0, 0]), transform) - a) @ axis
            # A bore shoulder on each side needs to be close to the collar,
            # with shaft engagement beyond it. A more distant hole is not a stop.
            left = seated & (lo < collar - 5) & (np.abs(hi - collar) <= 5)
            right = seated & (hi > collar + 5) & (np.abs(lo - collar) <= 5)
            collar_sides[index] = (sorted(set(map(int, owners[left]))),
                                   sorted(set(map(int, owners[right]))))

    parent = list(range(len(rows)))

    def component(index):
        while index != parent[index]:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    deferred_links = []
    step = None
    for index in order:
        if rows[index][0] != step:
            for first, last in deferred_links:
                parent[component(first)] = component(last)
            deferred_links.clear()
            step = rows[index][0]
        if index in collar_sides:
            left, right = collar_sides[index]
            for a in left:
                for b in right:
                    if (a != b and max(position[a], position[b]) < position[index]
                            and component(a) == component(b)):
                        yield "trapped-collar", (index, a, b), (
                            "Pin collar cannot pass through the previously connected receivers")
        for first, deferred in links[index]:
            if deferred:
                deferred_links.append((first, index))
            else:
                parent[component(first)] = component(index)
