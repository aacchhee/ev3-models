"""Lay the small parts of a step on the table, each pin pulled out of the part it sits in."""
import numpy as np

from pull import joints, pull

REACH = range(40, 240, 10)  # How far a pin may come out, in LDU.
WAY = 15  # Longer than the shortest arrow that pull.py accepts, so that the arrow is easy to see.


def unit(v):
    return np.asarray(v, float)/np.linalg.norm(v)


def groups(library, rows):
    """The parts that hold together, as lists of row numbers."""
    group = list(range(len(rows)))
    for a, b, *_ in joints(library, rows):
        old, new = group[a], group[b]
        group = [new if g == old else g for g in group]
    return [[i for i, g in enumerate(group) if g == name] for name in dict.fromkeys(group)]


def apart(library, rows):
    """How each pin comes out, as moves for pull.py, and the rows that no way frees."""
    found, moves, stiff = {}, [], []
    for male, hole, axis, pin, ends in joints(library, rows):
        found.setdefault(male, []).append((axis, sum(pin)/2-sum(ends)/2, hole))
    holders = [hole for ways in found.values() for hole in {hole for *_, hole in ways}]

    def free(tried):
        try:
            pull(library, rows, [*moves, *tried])
            return True
        except ValueError:
            return False

    for male, ways in found.items():
        axis = ways[0][0]
        side = 1 if sum(middle @ axis for _, middle, _ in ways) >= -.1 else -1  # It sticks out further there.
        threaded = {hole: -middle @ axis*-side for _, middle, hole in ways}
        options = [[([male], sign*reach*axis)] for sign in (side, -side) for reach in REACH]
        if len(threaded) > 1 and all(holders.count(hole) == 1 for hole in threaded):
            # Several parts sit on this axle. They come off one after the other, and the axle stays.
            order = sorted(threaded, key=threaded.get)
            options = [[([hole], -side*(reach+k*gap)*axis) for k, hole in enumerate(order)]
                       for reach in REACH for gap in REACH] + options
        longer = lambda tried: [(ids, way+WAY*(k+1)*unit(way)) for k, (ids, way) in enumerate(tried)]
        if tried := next((tried for tried in options if free(tried) and free(longer(tried))), None):
            moves += [(ids, way.round(3).tolist()) for ids, way in longer(tried)]
        else:
            stiff.append(male)
    return moves, stiff


def sides(view, moves):
    """Cameras to try, the wished one first. None looks along the way of a pin, where the arrow would be a dot."""
    import holes
    up = view[3:]
    fair = [[*side, *up] for side in holes.sight.views()
            if all(abs(unit(side) @ unit(way)) < .85 for _, way in moves)]
    return [view, *sorted(fair, key=lambda side: -(unit(side[:3]) @ unit(view[:3])))[:60]]


def covered(library, drawn, arrows, view):
    """How many arrows run for more than half their length behind a part."""
    import holes
    solids = [library.triangles(row[0]+".dat") @ np.reshape(row[3], (3, 3)).T + row[2] for row in drawn]
    scene = holes.sight.Sight(solids, [], [])
    points = np.array([np.linspace(start, end, 21) for start, end in arrows])
    return int((scene.free(points, unit(view[:3])).mean(1) < .5).sum())


def missed(library, rows, moves, view):
    """How much of the picture is hidden: holes, arrows and, with less weight, parts."""
    import holes
    drawn, arrows = pull(library, rows, moves)
    hidden = holes.look(library, rows, drawn, range(len(rows)), [], view)[2]
    return sum(3 if what[0] != "part" else 1 for what in hidden) + 3*covered(library, drawn, arrows, view)


def layout(library, rows, moves, view):
    """Lay the units next to each other, each with the side towards the camera that shows more.

    Returns the hidden share, the rows and the moves. Nothing leaves its hole any other way than before.
    """
    eye, up = unit(view[:3]), unit(view[3:] or (0, -1, 0))
    across = unit(np.cross(up, eye))
    down = np.cross(across, eye)
    laid, ways = [list(row) for row in rows], dict((ids[0], way) for ids, way in moves)
    half = 2*np.outer(up, up)-np.eye(3)  # Half a turn around the direction that is up.
    boxes, total = [], 0
    for group in groups(library, rows):
        options = []
        for turn in (np.eye(3), half):
            mine = [[*rows[i][:2], (turn @ rows[i][2]).tolist(), (turn @ np.reshape(rows[i][3], (3, 3))).ravel().tolist()]
                    for i in group]
            go = [([k], (turn @ ways[i]).tolist()) for k, i in enumerate(group) if i in ways]
            options.append((missed(library, mine, go, view), len(options), mine, go))
            if not options[-1][0]:
                break
        hidden, _, mine, go = min(options, key=lambda option: option[:2])
        total += hidden
        drawn, _ = pull(library, mine, go)
        points = np.concatenate([library.triangles(row[0]+".dat").reshape(-1, 3)
                                 @ np.reshape(row[3], (3, 3)).T + row[2] for row in drawn])
        spans = [((points @ way).min(), (points @ way).max()) for way in (across, down, eye)]
        boxes.append((group, mine, go, spans))
    size = lambda box, k: box[3][k][1]-box[3][k][0]
    wide, high = (max(size(box, k) for box in boxes)+20 for k in (0, 1))
    columns = min(range(1, len(boxes)+1), key=lambda n: (round(max(n*wide, -(-len(boxes)//n)*high)), n))
    moved = []
    for k, (group, mine, go, spans) in enumerate(boxes):
        place = k % columns*wide, k//columns*high, 0
        shift = sum((goal-(low+high_)/2)*way for goal, (low, high_), way in zip(place, spans, (across, down, eye)))
        for i, row in zip(group, mine):
            laid[i] = [*row[:2], (np.array(row[2])+shift).tolist(), row[3]]
        moved += [([group[j] for j in ids], way) for ids, way in go]
    return total, laid, moved
