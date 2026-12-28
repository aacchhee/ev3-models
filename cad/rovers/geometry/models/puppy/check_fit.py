"""Offline Puppy seat, motion and lead checks in LDraw units.

Run from the repository root after tools/prepare_drawings.py. No device access.
"""
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
import sys

import numpy as np
import open3d as o3d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE), *(str(ROOT / 'cad' / name) for name in
                             ('variants/simple-sugo-standard', 'variants', ''))]
sys.path.append(str(ROOT / 'tools/routine-check'))

import count_guide
import leads
from assembly import lib, placed
from connections import reference
from flat_cable import unit
from pull import joints
from battery_steps import load

PLAN, LINES, FRAMES = load(HERE)
PARTS = {i: reference(line.split()) for i, line in LINES.items()}
STAGE = {frame.step['id']: frame for frame in FRAMES}
BRICK = leads.BRICK
BONE = set(STAGE['finish'].step['join'])


def require(value, message):
    if not value:
        raise ValueError(message)


@cache
def mesh(key):
    name, transform = PARTS[key]
    return placed(lib.triangles(name), transform)


@cache
def vertices(key):
    return np.unique(mesh(key).reshape(-1, 3), axis=0)


def centre(key):
    return PARTS[key][1][:3, 3]


def find(design):
    return [i for i, (name, _) in PARTS.items() if name.startswith(design)]


def scene(triangles):
    raycast = o3d.t.geometry.RaycastingScene(nthreads=1)
    for tri in triangles:
        points = o3d.core.Tensor(tri.reshape(-1, 3).astype('float32'))
        indices = o3d.core.Tensor(np.arange(len(tri) * 3, dtype='uint32').reshape(-1, 3))
        raycast.add_triangles(points, indices)
    return raycast


def distance(target, points):
    return target.compute_distance(o3d.core.Tensor(points.astype('float32')), nthreads=1).numpy()


def seats():
    """Every pin and axle holds at least two parts, and only the bone is separate."""
    ids = list(PARTS)
    rows = [[PARTS[i][0][:-4], int(LINES[i].split()[1]), PARTS[i][1][:3, 3], PARTS[i][1][:3, :3]] for i in ids]
    links = defaultdict(set)
    for a, b, *_ in joints(lib, rows):
        links[ids[a]].add(ids[b])
        links[ids[b]].add(ids[a])
    loose = [i for i in ids if lib.male(PARTS[i][0]) and len(links[i]) < 2]
    require(not loose, f'Loose pins or axles {loose}')
    # Moulded pins, the ball in its cup, tyres, the 24-tooth gear and the battery.
    for i in (i for name in ('55615', '99948', '2815', '3648b', '95656') for i in find(name)):
        low, high = vertices(i).min(axis=0) + 1, vertices(i).max(axis=0) - 1
        for j in ids:
            if j != i and np.all(vertices(j).max(axis=0) > low) and np.all(vertices(j).min(axis=0) < high):
                links[i].add(j)
                links[j].add(i)
    groups = []
    while left := set(ids).difference(*groups):
        stack, seen = [min(left)], set()
        while stack:
            i = stack.pop()
            if i not in seen:
                seen.add(i)
                stack.extend(links[i] - seen)
        groups.append(seen)
    require(BONE in groups and len(groups) == 2, f'Unconnected parts in {[len(g) for g in groups]}')
    counts = Counter(count_guide.norm(PARTS[i][0]) for i in ids)
    short = count_guide.short(counts, [('45544', 1)])
    require(not short, f'More than one 45544 holds {short}')
    print(len(ids) - len(BONE), 'connected parts and the bone. One 45544 holds them all')


@cache
def edges(key):
    corners = mesh(key)
    pairs = np.concatenate([corners[:, [0, 1]], corners[:, [1, 2]], corners[:, [2, 0]]])
    return np.unique(pairs.round(3), axis=0)


def turned(points, pivot, degrees):
    """Turn about the robot's cross axis. A positive angle takes a foot forward."""
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return (points - pivot) @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) + pivot


def crossings(lines, target):
    """Where edges run through another surface. Parts that only lie flush do not count."""
    start, run = lines[:, 0], lines[:, 1] - lines[:, 0]
    rays = o3d.core.Tensor(np.concatenate([start, run], axis=1).astype('float32'))
    hit = target.cast_rays(rays, nthreads=1)['t_hit'].numpy()
    inside = (hit > .01) & (hit < .99)
    return start[inside] + hit[inside, None] * run[inside]


@cache
def single(key):
    return scene([mesh(key)])


def meet(moving, fixed, pivot, degrees):
    """The pairs (moving, fixed) that run into each other after this turn."""
    found = set()
    for i in moving:
        points = turned(vertices(i), pivot, degrees)
        low, high = points.min(axis=0) + .5, points.max(axis=0) - .5
        for j in fixed:
            if np.any(vertices(j).max(axis=0) < low) or np.any(vertices(j).min(axis=0) > high):
                continue
            back = turned(edges(j), pivot, -degrees)
            hits = np.concatenate([crossings(turned(edges(i), pivot, degrees), single(j)),
                                   turned(crossings(back, single(i)), pivot, degrees)])
            # Faces that slide on one another share a plane across the turning axis.
            if len(hits) and np.ptp(hits[:, 0]) > .1:
                found.add((i, j))
    return found


def added(*names):
    """Parts of the steps with these names, or whose names start this way when ending in a dash."""
    return [i for name, frame in STAGE.items() if name in names or name.startswith(tuple(n for n in names if n[-1] == '-'))
            for i in frame.step['refs']]


def turns():
    """The head, the hind legs and the paddle on the back move freely as far as needed.

    The hind feet go forward by about 45 degrees when Puppy sits down and back when it stretches.
    """
    robot = [i for i in PARTS if i not in BONE]
    motor, = find('95648')
    neck, hub, rocker = (centre(find(name)[k]) for name, k in (('3737', 0), ('94925', 0), ('32184', 0)))
    bar = centre(added('rocker')[1])
    head = added('neck-gear', 'neck-gear-join', 'head-', 'colour-', 'strap-', 'battery', 'temple-', 'ear-')
    legs = added('hind-')
    back = added('rocker', 'rocker-join', 'links', 'paddle-')
    back += [i for i in find('6590') if i not in back and np.allclose(centre(i)[1:], bar[1:])]
    for name, moving, pivot, angles in (('Head', head, neck, range(-20, 21, 5)),
                                        ('Hind legs', legs, hub, range(-80, 46, 5)),
                                        ('Back paddle', back, bar, range(-14, 1, 2))):
        fixed = [i for i in robot if i not in moving and not (name == 'Back paddle' and i == motor)]
        rest = meet(moving, fixed, pivot, 0)
        for angle in angles:
            # The small and the large gears stay in mesh while the head turns.
            hits = {(i, j) for i, j in meet(moving, fixed, pivot, angle) - rest
                    if not (i in find('32498') and j in find('32270'))}
            require(not hits, (name, angle, sorted(hits)))
        print(f'{name}: {len(moving)} parts turn freely from {angles[0]} to {angles[-1]} degrees')
    lever = find('32184')
    gap = [float(min(distance(single(motor), turned(vertices(i), bar, a)).min() for i in lever)) for a in (0, -8)]
    require(gap[0] > 1 and gap[1] < .5, ('The paddle must press the touch sensor', gap))
    print(f'The paddle reaches the red button after {gap[0] / 25 * 10:.1f} mm')


def wire_check(name, cable):
    """Check the drawn flat section, direction, bend and both keyed ends."""
    first, last = cable[1]
    centres, rings = leads.profile(cable)
    width = rings[:, 4] - rings[:, 13]
    require(np.allclose(np.linalg.norm(width, axis=1), 16), 'Cable width on ' + name)
    require(np.allclose(np.linalg.norm(rings[:, 8] - rings[:, 0], axis=1), 6), 'Cable thickness on ' + name)
    for index, pose in ((0, first), (-1, last)):
        require(np.allclose(centres[index], leads.wire_end(pose)), 'Cable end on ' + name)
        require(np.allclose(width[index], 16 * pose[:3, 0]), 'Ribbon reversed on ' + name)
    tangent = unit(np.diff(centres, axis=0))
    rate = np.linalg.norm(np.diff(tangent, axis=0), axis=1)
    radius = .5 * np.linalg.norm(centres[2:] - centres[:-2], axis=1) / np.maximum(rate, 1e-9)
    require(radius.min() > 8, 'Bend within the ribbon on ' + name)
    require(np.all((np.diff(rings, axis=0) * tangent[:, None]).sum(axis=2) > 0), 'Cable folded on ' + name)
    return centres, rings, float(radius.min())


def release_pads(pose):
    """Room for a fingertip above the latch lip of a 933c01 plug, or for a fingernail from either side."""
    boxes = {'above': np.mgrid[2:10:1, 20:45:1, 14:19:1],
             'left': np.mgrid[-34:10:1, 20:30:1, 14:19:1],
             'right': np.mgrid[2:46:1, 20:30:1, 14:19:1]}
    return {side: placed(box.reshape(3, -1).T, pose) for side, box in boxes.items()}


def cables():
    """Check every lead in each of its positions, also while one end is still loose."""
    items = {i: (name[:-4], int(LINES[i].split()[1]), m) for i, (name, m) in PARTS.items()}
    ground = max(vertices(i)[:, 1].max() for i in find('2815'))
    body, plugs, points = {}, {}, {}
    seen = defaultdict(list)
    for frame in FRAMES:
        for name in frame.step.get('routes', []):
            seen[name].append(frame)
    require(set(seen) == set(PLAN['routes']), 'A lead is never drawn')
    pairs = {tuple(sorted((a, b))) for frame in FRAMES for a in frame.step.get('routes', [])
             for b in frame.step.get('routes', []) if a != b}
    for name, route in PLAN['routes'].items():
        loose = route.get('loose', False)
        cable = leads.lead(route, items)
        centres, rings, bend = wire_check(name, cable)
        _, shells = leads.cable_mesh(cable)
        span = np.linspace(0, 1, 11)[:, None]
        broad = [rings[:, a, None] * (1 - span) + rings[:, b, None] * span for a, b in ((8, 9), (17, 0))]
        flat = np.concatenate([rings, *broad], axis=1).reshape(-1, 3)
        # Parts are only ever added, so the last step with this lead holds them all.
        present = [i for i in seen[name][-1].assembled if i not in BONE]
        gap = distance(scene(mesh(i) for i in present), flat).min()
        require(gap > .5, (name, 'Lead touches the robot', gap))
        start = STAGE[route['first']]
        ends = [(0, route['device']), (1, BRICK)][:1 if loose else 2]
        for end, own in ends:
            shell, pose = np.unique(shells[end].reshape(-1, 3), axis=0), cable[1][end]
            require(distance(single(own), shell).min() < .1, 'Plug misses its socket on ' + name)
            around = scene(mesh(i) for i in present if i != own)
            require(distance(around, shell).min() > .5, (name, own, 'Plug fouls other parts'))
        latch = []
        for end in route['ends']:
            own, pose = (route['device'], BRICK)[end], cable[1][end]
            shell = np.unique(shells[end].reshape(-1, 3), axis=0)
            # The other leads bend aside. Their plugs do not.
            others = [plugs[k] for k in start.step['routes'] if k != name and k in plugs]
            nearby = [scene(mesh(i) for i in start.assembled if i != own), *others]
            room = [side for side, pad in release_pads(pose).items()
                    if all(distance(target, pad).min() > .5 for target in [single(own), *nearby])]
            require(room, (name, own, 'No room for the latch'))
            latch.append(f"{('device', 'EV3')[end]} latch free {'/'.join(room)}")
            # A seated plug is 28 LDU deep in its socket.
            approach = shell + np.linspace(32 * pose[:3, 2], np.zeros(3), 33)[:, None, :]
            for target in nearby:
                clear = distance(target, approach).min()
                require(clear > .5, (name, own, 'Blocked plug', clear))
        length = np.linalg.norm(np.diff(centres, axis=0), axis=1).sum() + 66
        require(length < 25 * route['cm'], (name, 'Lead too short', length / 25))
        floor = ground - max(rings[..., 1].max(), *(shell[..., 1].max() for shell in shells))
        require(floor > 8, (name, 'Lead near the floor', floor))
        body[name] = scene([leads.surface(rings), *shells])
        plugs[name] = scene(shells[:len(ends)])
        points[name] = np.concatenate([flat, *(np.unique(s.reshape(-1, 3), axis=0) for s in shells)])
        print(f"{name}: {route['cm']} cm lead, {length / 25:.1f} cm used, gap {gap:.1f}, "
              f'bend radius {bend:.1f}, floor {floor:.0f} LDU', *latch)
    for a, b in sorted(pairs):
        gap = distance(body[a], points[b]).min()
        require(gap > .5, (a, b, 'Leads touch', gap))
    print(len(pairs), 'pairs of leads lie clear of each other')
    # Parts fitted later slide past the leads that are plugged in at both ends.
    # A lead with a loose end is held aside, as the steps say.
    moves = 0
    for frame in FRAMES:
        for group, offset in frame.pull:
            for name in frame.step.get('routes', []):
                if not np.any(offset) or PLAN['routes'][name].get('loose') or BONE & set(group):
                    continue
                path = points[name] - np.linspace(offset, np.zeros(3), 21)[:, None, :]
                clear = distance(scene(mesh(i) for i in group), path[:, ::3]).min()
                require(clear > .5, (frame.step['id'], name, 'A part pushes on this lead', clear))
                moves += 1
    print(moves, 'later moves clear the leads')


if __name__ == '__main__':
    seats()
    turns()
    cables()
