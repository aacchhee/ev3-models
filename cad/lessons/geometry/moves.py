"""Find how the new parts of a step are pulled back, so that the drawing shows where they come from.

pulls(library, rows, old, bodies, given) returns the moves for pull.pull. rows are [part id, colour, position, matrix],
the first `old` of them are in place already. bodies are lists of row numbers that move as one, given are moves a person wrote.
Every other body goes on after the ones it is pinned to, along its pins and axles, from the side where the way is free.
"""

import numpy as np

from pull import joints, pull

CLEAR = 14  # LDU added to the shortest shift that parts the joint, so that the arrow can be seen. Large parts get up to 20 more.


def solid(library, row, most=2000):
    """Sample points of a part's surface in model units."""
    points = np.asarray(library.samples(f"{row[0]}.dat"))
    if len(points) > most:
        points = points[np.random.default_rng(1).choice(len(points), most, replace=False)]
    return points @ np.reshape(row[3], (3, 3)).T + np.array(row[2])


def crowded(moving, fixed, direction, reach=160, step=6):
    """How many of the moving points land in a 6 LDU cell with fixed points on the way out. A rough test of which side is free."""
    if not len(moving) or not len(fixed): return 0
    code = lambda points: (np.floor(points/6).astype(np.int64)+4096) @ np.array([1 << 26, 1 << 13, 1])
    taken = np.unique(code(fixed))
    return sum(int(np.isin(code(moving+direction*d), taken).sum()) for d in range(24, reach, step))


def groups(library, rows, ids, inner=(), whole=()):
    """Split parts that move together into the pieces that hang together by pins and axles.

    A part without a known joint goes with the nearest piece. inner parts, such as the button of a sensor, go with the nearest whole one."""
    ids = list(ids)
    sub = [rows[i] for i in ids]
    root = list(range(len(ids)))
    def top(i):
        while root[i] != i: i = root[i]
        return i
    linked = set()
    for a, b, *_ in joints(library, sub):
        root[top(a)] = top(b)
        linked |= {a, b}
    place = np.array([row[2] for row in sub], float)
    for i in range(len(ids)):
        if i not in linked and len(ids) > 1:
            root[top(i)] = top(min(linked or {j for j in range(len(ids)) if j != i}, key=lambda j: np.linalg.norm(place[i]-place[j])))
    wholes = [i for i, row in enumerate(sub) if row[0] in whole]
    for i, row in enumerate(sub):
        if row[0] in inner and wholes:
            root[top(i)] = top(min(wholes, key=lambda j: np.linalg.norm(place[i]-place[j])))
    found = {}
    for i in range(len(ids)): found.setdefault(top(i), []).append(ids[i])
    return list(found.values())


def slides(library, rows, moves, off=False):
    """Shift parts that no pin guides, with an arrow from the middle of their front face, or from each given seat. Nothing is checked.

    off: the parts come out, so the arrows point away from the seat and end in front of the part."""
    rows, arrows = [list(row) for row in rows], []
    for ids, vector, *seats in moves:
        vector = np.array(vector, float)
        length = np.linalg.norm(vector)
        cloud = np.vstack([solid(library, rows[i]) for i in ids])
        way = -vector/length
        reach = cloud @ way
        face = cloud[reach > reach.max()-2]  # The arrow starts at the middle of the face that leads.
        front = (face.min(0)+face.max(0))/2
        for i in ids: rows[i][2] = (np.array(rows[i][2], float)+vector).tolist()
        for at in np.array(seats[0] if seats else [front], float).reshape(-1, 3):
            if off:
                gap = length-5-(at-front) @ way  # From the seat to just before the face that led the way in.
                arrows.append([(at+vector*(0 if seats else .12)).tolist(), (at-way*gap).tolist()])
            else:
                arrows.append([(at+vector).tolist(), (at+vector*.12).tolist()])
    return rows, arrows


def pulls(library, rows, old, bodies, given=()):
    moves, notes = [(list(i), tuple(v)) for i, v in given], []
    shift = {i: np.zeros(3) for i in range(old)}
    for indices, vector in moves:
        shift.update({i: np.array(vector, float) for i in indices})
    links, shafts, samples = [], {}, {}
    for a, b, axis, pin, _ in joints(library, rows):
        links.append((a, b, axis))
        shafts[a] = pin[0], axis
    def bulk(i):  # A shaft fits through its holes, so only its collar or stop can be in the way.
        points = solid(library, rows[i])
        if i in shafts:
            points = points[np.linalg.norm(np.cross(points-shafts[i][0], shafts[i][1]), axis=1) > 7]
        return points
    collared = {i for i in shafts if library.collars(f"{rows[i][0]}.dat")}
    cloud = lambda ids: np.vstack([samples[i] if i in samples else samples.setdefault(i, bulk(i)) for i in ids])
    todo = [body for body in bodies if not set(body) & set(shift)]
    while todo:
        ready = []
        for body in todo:
            axes = [(b if a in body else a, axis) for a, b, axis in links if (a in body) != (b in body) and (b if a in body else a) in shift]
            if axes: ready.append((body, axes))
        if not ready:
            if not old:  # On the table the first part of every unit stays where it is.
                shift.update({i: np.zeros(3) for i in todo.pop(0)})
                continue
            notes.append(("no known joint", [i for body in todo for i in body]))
            shift.update({i: np.zeros(3) for body in todo for i in body})
            break
        body, axes = min(ready, key=lambda b: not (len(b[0]) == 1 and b[0][0] in collared))  # Pins first: their collar sets the side.
        todo.remove(body)
        axis = axes[0][1]
        parents = [shift[i] for i, _ in axes]
        if any(abs(a @ axis) < .9998 for _, a in axes) or any(np.linalg.norm(p-(p @ axis)*axis) > .1 for p in parents) and len({tuple(p) for p in parents}) > 1:
            notes.append(("joints in two directions", body))
            shift.update({i: parents[0] for i in body})
            continue
        fixed = cloud(list(shift))
        moving = cloud(body)
        size = np.ptp(np.vstack([solid(library, rows[i]) for i in body]), 0).max()
        along = [p @ axis for p in parents]
        signs = [1, -1]
        if not old and max(map(abs, along)) > .1:  # On the table a part follows the one it sits on.
            signs = [1 if max(along) > .1 else -1]
        else:
            whole = [np.vstack([solid(library, rows[i]) for i in ids]) for ids in (body, shift)]
            signs.sort(key=lambda s: (crowded(moving, fixed, axis*s), max(p*s for p in along) < -.1, crowded(*whole, axis*s)))
        side = parents[0]-(parents[0] @ axis)*axis
        for sign in signs:
            start = max(0, max(sign*p for p in along))
            known = [i for i in range(len(rows)) if i in shift] + body
            sub = [rows[i] for i in known]
            for distance in range(10, 400, 5):
                vector = side+axis*sign*(start+distance)
                trial = {}
                for k, i in enumerate(known):
                    v = vector if i in body else shift[i]
                    if np.any(np.abs(v) > .01): trial.setdefault(tuple(v), []).append(k)
                try: pull(library, sub, [(ids, v) for v, ids in trial.items()])
                except ValueError: continue
                break
            else: continue
            vector = side+axis*sign*(start+distance+CLEAR+min(20, size*.1))
            break
        else:
            notes.append(("cannot part", body))
            vector = np.zeros(3)
        shift.update({i: vector for i in body})
        if np.any(vector): moves.append((list(body), tuple(np.round(vector, 2))))
    return moves, notes
