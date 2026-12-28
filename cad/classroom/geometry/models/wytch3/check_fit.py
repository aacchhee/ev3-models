"""Offline Wytch3 seat, band, track and lead checks in LDraw units.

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
from step_plan import load

archive = lib.text
BELT = 'belt4544143.dat'
lib.text = lambda name: (HERE / BELT).read_text(encoding='utf8') if name == BELT else archive(name)

PLAN, LINES, FRAMES = load(HERE)
PARTS = {i: reference(line.split()) for i, line in LINES.items()}
BRICK = leads.BRICK
# The set holds 11 half bushes. A red bush can replace one at the eyes.
EXTRA = {'32123': 1}


def require(value, message):
    if not value:
        raise ValueError(message)


@cache
def mesh(key):
    name, transform = PARTS[key]
    return placed(lib.triangles(name), transform)


def centre(key):
    return PARTS[key][1][:3, 3]


def find(design):
    return [i for i, (name, _) in PARTS.items() if name.startswith(design)]


def scene(triangles):
    raycast = o3d.t.geometry.RaycastingScene(nthreads=1)
    for tri in triangles:
        vertices = o3d.core.Tensor(tri.reshape(-1, 3).astype('float32'))
        indices = o3d.core.Tensor(np.arange(len(tri) * 3, dtype='uint32').reshape(-1, 3))
        raycast.add_triangles(vertices, indices)
    return raycast


def distance(target, points):
    return target.compute_distance(o3d.core.Tensor(points.astype('float32')), nthreads=1).numpy()


def seats():
    """Every pin and axle holds at least two parts, and the whole robot hangs together."""
    ids = list(PARTS)
    rows = [[PARTS[i][0][:-4], int(LINES[i].split()[1]), PARTS[i][1][:3, 3], PARTS[i][1][:3, :3]] for i in ids]
    links = defaultdict(set)
    for a, b, *_ in joints(lib, rows):
        links[ids[a]].add(ids[b])
        links[ids[b]].add(ids[a])
    loose = [i for i in ids if lib.male(PARTS[i][0]) and len(links[i]) < 2]
    # The free end of each ball pin sits in the eye of the steering link.
    balls = find('6628')
    for i in balls:
        eye = min(find('32293'), key=lambda n: np.abs(mesh(n).reshape(-1, 3) - centre(i)).sum(axis=1).min())
        links[i].add(eye)
        links[eye].add(i)
    require(not set(loose) - set(balls), f'Loose pins or axles {loose}')
    # The treads and the band lie around their wheels, without a pin.
    for wheels, wraps in ((find('56145'), find('53992')), (find('4185'), find('belt'))):
        for i in wraps:
            near = min(wheels, key=lambda w: np.linalg.norm(centre(w) - mesh(i).reshape(-1, 3).mean(axis=0)))
            links[i].add(near)
            links[near].add(i)
    # Pins moulded onto the frame connectors and the axle roots of the blades.
    for i in find('48989') + find('98568'):
        box = [side(mesh(i).reshape(-1, 3)) for side in (lambda p: p.min(axis=0), lambda p: p.max(axis=0))]
        for j in ids:
            other = mesh(j).reshape(-1, 3)
            if j != i and np.all(other.max(axis=0) > box[0] + 1) and np.all(other.min(axis=0) < box[1] - 1):
                links[i].add(j)
                links[j].add(i)
    stack, seen = [ids[0]], set()
    while stack:
        i = stack.pop()
        if i not in seen:
            seen.add(i)
            stack.extend(links[i] - seen)
    require(set(ids) == seen, f'Unconnected parts {sorted(set(ids) - seen)}')
    counts = Counter(count_guide.norm(PARTS[i][0]) for i in ids if not PARTS[i][0].startswith(('53992', 'belt')))
    require(len(find('53992')) == 72, 'Two treads of 36 ribs')
    short = count_guide.short(counts, [('31313', 1)])
    require(short == EXTRA, f'Update the kit note for {short}')
    print(len(ids), 'connected parts. One half bush more than one 31313 holds')


def band():
    """Both pulleys turn in one plane and the red band stays clear of everything else."""
    belt, = find('belt')
    groove = mesh(belt).reshape(-1, 3)
    plane = groove[:, 0].mean()
    pulleys = [i for i in find('4185') if abs(centre(i)[0] - plane) < 6]
    require(len(pulleys) == 2, 'The band needs two pulleys in its plane')
    others = scene(mesh(i) for i in PARTS if i != belt and i not in pulleys)
    gap = distance(others, groove).min()
    print('Red band clears other parts by', round(float(gap), 1), 'LDU')
    require(gap > .5, 'The red band rubs')
    # The blades turn about the shaft, so compare their swept circle with the fixed parts.
    shaft = next(centre(i) for i in pulleys if centre(i)[1] == min(centre(k)[1] for k in pulleys))
    turning = find('98568') + [i for i in find('4185') if np.allclose(centre(i)[1:], shaft[1:], atol=.1)]
    turning += [i for i in find('32123') if np.linalg.norm(centre(i)[1:] - shaft[1:]) < 25 and abs(centre(i)[0] - shaft[0]) < 40]
    turning += [i for i in find('87083') if np.allclose(centre(i)[1:], shaft[1:], atol=.1)]
    points = np.concatenate([np.unique(mesh(i).reshape(-1, 3), axis=0) for i in turning]) - shaft
    fixed = scene(mesh(i) for i in PARTS if i not in turning and i != belt
                  and not any(PARTS[i][0].startswith(name) for name in ('87082',)))
    smallest = float('inf')
    for angle in np.radians(np.arange(0, 360, 5)):
        c, s = np.cos(angle), np.sin(angle)
        smallest = min(smallest, distance(fixed, points @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) + shaft).min())
    print('Blade wheel clears the fixed parts by', round(float(smallest), 1), 'LDU over a full turn')
    # The driven pulley runs beside the two short beams, face to face.
    require(smallest > .5, 'The blade wheel rubs a fixed part')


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


def release_pad(pose):
    """The exposed latch lip of a 933c01 plug, reached straight from its latch side."""
    return placed(np.mgrid[2:10:1, 20:45:1, 14:19:1].reshape(3, -1).T, pose)


def cables():
    """Check every lead against the robot, the others, its plugs and the parts that follow."""
    items = {i: (name[:-4], int(LINES[i].split()[1]), m) for i, (name, m) in PARTS.items()}
    ground = max(mesh(i)[..., 1].max() for i in find('53992'))
    robot = scene(mesh(i) for i in PARTS)
    stage = {frame.step['id']: frame for frame in FRAMES}
    routed, ends, points = {}, {}, {}
    for name, route in PLAN['routes'].items():
        cable = leads.lead(route, items)
        centres, rings, bend = wire_check(name, cable)
        _, shells = leads.cable_mesh(cable)
        span = np.linspace(0, 1, 11)[:, None]
        broad = [rings[:, a, None] * (1 - span) + rings[:, b, None] * span for a, b in ((8, 9), (17, 0))]
        flat = np.concatenate([rings, *broad], axis=1).reshape(-1, 3)
        gap = distance(robot, flat).min()
        require(gap > .5, (name, 'Lead touches the robot', gap))
        others = min((distance(target, flat).min() for target in routed.values()), default=np.inf)
        require(others > .5, (name, 'Leads touch', others))
        fitted = stage[route['first']].before
        for own, shell, pose in zip((route['device'], BRICK), shells, cable[1], strict=True):
            vertices = np.unique(shell.reshape(-1, 3), axis=0)
            require(distance(scene([mesh(own)]), vertices).min() < .1, 'Plug misses its socket on ' + name)
            around = scene(mesh(i) for i in PARTS if i != own)
            require(distance(around, vertices).min() > .5, (name, 'Plug fouls other parts'))
            # The other leads bend aside. Their plugs do not.
            nearby = [scene(mesh(i) for i in fitted if i != own), *ends.values()]
            for target in [scene([mesh(own)]), *nearby]:
                clear = distance(target, release_pad(pose)).min()
                require(clear > .5, (name, own, 'No room for the latch', clear))
            # A seated plug is 28 LDU deep in its socket. Once it is out it can tip and turn.
            approach = vertices + np.linspace(30 * pose[:3, 2], np.zeros(3), 31)[:, None, :]
            for target in nearby:
                clear = distance(target, approach).min()
                require(clear > .5, (name, own, 'Blocked plug', clear))
        length = np.linalg.norm(np.diff(centres, axis=0), axis=1).sum() + 66
        require(length < 25 * route['cm'], 'Lead too short on ' + name)
        floor = ground - max(rings[..., 1].max(), *(shell[..., 1].max() for shell in shells))
        require(floor > 8, (name, 'Lead near the floor', floor))
        routed[name] = scene([leads.surface(rings), *shells])
        ends[name] = scene(shells)
        points[name] = np.concatenate([flat, *(np.unique(s.reshape(-1, 3), axis=0) for s in shells)])
        print(f"{route['port']} · {route['cm']} cm lead, {length / 25:.1f} cm used, gap {gap:.1f}, "
              f'bend radius {bend:.1f}, floor {floor:.0f} LDU')
    # Parts fitted later slide past the leads that are already in place.
    moves = 0
    for frame in FRAMES:
        for group, offset in frame.pull:
            for name in frame.step.get('routes', []):
                if frame.step.get('only') is not None or not np.any(offset):
                    continue
                if PARTS[group[0]][0].startswith('32293'):
                    # A steering link snaps on over the last 14 LDU. Before that the leads bend aside.
                    offset = 14 * np.array(offset) / np.linalg.norm(offset)
                path = points[name] - np.linspace(offset, np.zeros(3), 21)[:, None, :]
                clear = distance(scene(mesh(i) for i in group), path[:, ::3]).min()
                require(clear > .5, (frame.step['id'], name, 'A part pushes on this lead', clear))
                moves += 1
    print(moves, 'later moves clear the leads')


if __name__ == '__main__':
    seats()
    band()
    cables()
