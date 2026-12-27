"""Check the parked pose, rotating wheel and arm envelopes, and proposed cable paths."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import open3d as o3d
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(CAD), str(CAD / 'variants')]
from assembly import lib, reference, placed
from step_plan import load
from pull import joints

# Distances in LDraw units. One stud is 20 LDU, 1 cm is 25 LDU.
RADIUS = 3.6
LENGTHS = {'A': 25, 'D': 25, 'C': 50, '1': 35, '2': 25, '3': 25, '4': 35}


def mesh(row):
    name, pose = reference(row.split())
    return placed(lib.triangles(name), pose)


def check_collars(parts, frames):
    """A 6558 stop lies at local x = -10. It cannot pass through a round socket."""
    rows = {}
    for key, line in parts.items():
        fields = line.split()
        rows[key] = (fields[14][:-4], int(fields[1]), list(map(float, fields[2:5])),
                     list(map(float, fields[5:14])))
    contacts = set()
    for frame in frames:
        ids = frame.before + [key for group, _ in frame.pull for key in group]
        delta = {k: np.array(v) for group, v in frame.pull for k in group}
        for i, j, _, _, socket in joints(lib, [rows[k] for k in ids]):
            pin, hole = ids[i], ids[j]
            name, _, xyz, rotation = rows[pin]
            if name != '6558':
                continue
            axis = np.array(rotation[::3])
            collar = xyz - 10 * axis
            a, b = sorted((p-collar) @ axis for p in socket)
            offset = delta.get(pin, 0) - delta.get(hole, 0)
            if not np.any(offset):
                continue
            travel = offset @ axis
            if (abs(travel) < .9998*np.linalg.norm(offset)
                    or (travel > 0 and b > 1) or (travel < 0 and a < -1)):
                raise ValueError(f"{frame.step['id']}: collar of {pin} blocked by {hole}")
            contacts.add((pin, hole))
    counts = Counter(k for k, _ in contacts)
    if len(counts) != 23 or set(counts.values()) != {3}:
        raise ValueError(f'Expected three seated layers per 6558: {counts}')
    print(f'{len(counts)} long pins, {len(contacts)} sockets, all stop collars clear')


def scene(meshes):
    triangles = np.concatenate(list(meshes)).astype(np.float32)
    view = o3d.t.geometry.RaycastingScene()
    view.add_triangles(o3d.core.Tensor(triangles.reshape(-1, 3)), o3d.core.Tensor(
        np.arange(len(triangles)*3, dtype=np.uint32).reshape(-1, 3)))
    return view


def clearance(view, points):
    distance = view.compute_distance(o3d.core.Tensor(points.astype(np.float32))).numpy()
    return float(distance.min()) - RADIUS


def path(points):
    """Sample the same Catmull-Rom knots as draw.tube, at higher resolution."""
    p = np.asarray(points, float)
    curve = CubicHermiteSpline(np.arange(len(p)), p, np.gradient(p, axis=0))
    t = np.linspace(0, len(p)-1, (len(p)-1)*60+1)
    q, v, a = curve(t), curve(t, 1), curve(t, 2)
    speed = np.linalg.norm(v, axis=1)
    curvature = np.linalg.norm(np.cross(v, a), axis=1)/speed**3
    if not np.all(np.isfinite(curvature)):
        raise ValueError('Degenerate cable centreline')
    arc = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]
    # Only the end plugs are excluded from the free span.
    free = q[(arc >= 24) & (arc <= arc[-1]-24)]
    return q, free, arc[-1]/25, 1/curvature.max()


def check_support(key, line, model):
    """Use the loose brick's own back plane before it moves onto the chassis."""
    rests = {'D-rest': 183, 'A-rest': 184, '2-rest': 147, '3-rest': 147}
    loose = key in ('colour-free', 'range-free')
    if loose:
        # Screen upwards, battery on the table. Local Y points into the desk.
        normal = np.array([0, .8, -.6])
        floor = (model[283] @ normal).max()
        height = floor - line @ normal
    else:
        floor = model[61][:, :, 1].max()
        height = floor - line[:, 1]
    arc = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
    radius = np.where((arc < 24) | (arc > arc[-1]-24), 8, RADIUS)
    if (height < radius).any():
        raise ValueError(f'{key} crosses the tabletop')
    if key in rests:
        gap = clearance(scene([model[rests[key]]]), line)
    elif loose or key in ('1-rest', '4-rest'):
        gap = height[-1] - radius[-1]
    else:
        return
    print(f'{key}: support gap {gap*.4:.3f} mm')
    if not 0 <= gap <= .25:
        raise ValueError(f'Check support for {key}')


def check_sections(model):
    """Measure the exposed ends shown in the stand and carrier sections."""
    def span(key, axis):
        coords = model[key][:, :, axis]
        return np.array([coords.min(), coords.max()])

    # Axle meshes are chamfered by half an LDU at both ends.
    for shaft, overhang in ((44, 20), (45, 40)):
        ends = span(shaft, 0)
        if (not np.allclose(ends - span(46, 0), [-overhang, overhang], atol=.51, rtol=0)
                or abs(ends[1] - span(43, 0)[1] - (overhang-20)) > .51):
            raise ValueError(f'Check centred stand axle {shaft}')
    for black in (107, 115):
        if not np.allclose(span(black, 2), [-70, -30], atol=.01, rtol=0):
            raise ValueError(f'Check black pin {black}')
        for red in (black+1, black+2):
            if not np.allclose(span(red, 2), [-70, -10], atol=.01, rtol=0):
                raise ValueError(f'Check red collar {red}')
    print('Stand 3L and 5L centred, near ends of both black pins flush with red collars')


def check_cables(plan, model, frames):
    routes = plan['routes']
    # The tread guide is forward (+Z) and up is -Y, so the robot's right is +X.
    # Check both ends of each drive lead, including the loose stages.
    for port, motor, side, jack in [('A', 73, 1, 57), ('D', 49, -1, -27)]:
        start = [60 * side, -239, 57]
        end = [jack, -487, -83]
        if (routes[port]['points'][-1] != end
                or any(routes[key]['points'][0] != start for key in routes
                       if key == port or key.startswith(port + '-'))
                or np.sign(model[motor][:, :, 0].mean()) != side):
            raise ValueError(f'Check motor {motor} and port {port}')
    by_name = {frame.step['id']: frame for frame in frames}
    # Before the blue beam goes in, the leads rise through its future position.
    # Check these temporary holds against only the parts in place at each stage.
    temporary = {}
    for step, keys in [('cross-mount', ('gyro', 'touch')),
                       ('tread-hinge', ('2-lift', '3-lift', '2-swing', '3-swing'))]:
        assembled = scene(model[k] for k in by_name[step].assembled)
        temporary.update(dict.fromkeys(keys, assembled))
    view = scene(model.values())
    brick = scene([model[205], model[283]])
    paths = {}
    plugs = {'gyro': '2', 'touch': '3', 'D-free': 'D', '2-lift': '2', '3-lift': '3',
             '2-swing': '2', '3-swing': '3', 'colour-free': '1', 'range-free': '4'}
    staged = [p+'-rest' for p in 'AD2314']
    plugs.update({k: k[0] for k in staged})
    for key, route in routes.items():
        stock = LENGTHS[plugs.get(key, key)]
        paths[key], free, length, bend = path(route['points'])
        check_support(key, paths[key], model)
        loose = key in ('colour-free', 'range-free')
        gap = clearance(brick if loose else temporary.get(key, view), free)
        print(f'{key}: {length:.2f}/{stock} cm, least sampled bend radius {bend*.4:.2f} mm, '
              f'surface gap {gap*.4:.2f} mm')
        if length > stock or gap <= 0 or bend <= RADIUS:
            raise ValueError(f'Check cable {key}')
    # Loose leads are held clear of each other before the final connections.
    for stage in [['gyro', 'touch'], ['2-lift', '3-lift'], ['2-rest', '3-rest', 'D-free'],
                  ['colour-free', 'range-free'],
                  staged, ['A', 'D', *staged[2:]], ['A', 'D', '2', '3', *staged[4:]],
                  ['A', 'D', '2', '3', '1', '4-rest'], list(LENGTHS)]:
        gap, pair = min((cKDTree(paths[i]).query(paths[j])[0].min(), i+' / '+j)
                        for i, j in combinations(stage, 2))
        print(f'Closest centrelines {pair}: {gap*.4:.2f} mm')
        if gap <= 2*RADIUS:
            raise ValueError(f'Check crossing {pair}')
    check_moves(by_name, model, paths)
    check_joins(plan, by_name, model, paths)
    check_arms(routes, model, paths['C'])


def check_moves(by_name, model, paths):
    """Screen the changes of hold with the axle, hinge or bars already in place.

    Interpolate between matching fractions of each span. This checks a
    corridor for each end, without attempting to model the changing slack.
    """
    def sample(key):
        line = paths[key]
        distance = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
        along = np.linspace(0, distance[-1], 701)
        return np.column_stack([np.interp(along, distance, v) for v in line.T])

    for name, moves in [
            ('cross-mount', [('gyro', '2-lift'), ('touch', '3-lift')]),
            ('tread-hinge', [('2-lift', '2-swing'), ('3-lift', '3-swing')]),
            ('tread-hinge', [('2-swing', '2-rest'), ('3-swing', '3-rest')]),
            ('bridge-mount', [('D-free', 'D-rest')])]:
        target = scene(model[k] for k in by_name[name].assembled)
        samples, gaps = [], []
        for start, end in moves:
            old, new = sample(start), sample(end)
            if not np.allclose(old[0], new[0]):
                raise ValueError(f'Detached plug between {start} and {end}')
            positions = np.linspace(old, new, 51)
            samples.append(positions)
            # Skip the seated plug and enlarge the last 5% for the loose plug.
            gaps.append(clearance(target, positions[:, 33:]))
            gaps.append(clearance(target, positions[:, -36:]) - (8 - RADIUS))
        for a, b in combinations(samples, 2):
            gaps.extend(cKDTree(u).query(v)[0].min() - 2*RADIUS for u, v in zip(a, b))
        print(f'{name} to {moves[0][1]}: sampled change of hold gap {min(gaps)*.4:.3f} mm')
        if min(gaps) <= 0:
            raise ValueError(f'Check change of hold after {name}')


def check_joins(plan, by_name, model, paths):
    """Sweep the actual incoming solids against each pictured temporary lead.

    Move fixed leads backwards in the incoming part's frame. Also move any
    lead travelling with a subassembly against the receiving parts and leads.
    """
    sensors = ['2-rest', '3-rest']
    drives = ['D-rest', 'A-rest', *sensors]
    rails = ['A', 'D', '2', '3', '1-rest', '4-rest']
    joins = {
        'mount-motor': ['gyro', 'touch'], 'cross-mount': ['gyro', 'touch'],
        **dict.fromkeys(('guide-mount', 'tread-front', 'tread-hinge'), ['2-lift', '3-lift']),
        **dict.fromkeys(('gear-mount', 'gear-pair', 'rear-mount', 'right-upright'), sensors),
        'right-slope': [*sensors, 'D-free'], 'bridge-mount': [*sensors, 'D-free'],
        'left-upright': [*sensors, 'D-rest'],
        **dict.fromkeys(('left-slope', 'left-grey', 'left-cover'), drives),
        'seat-ev3': [*drives, '1-rest', '4-rest'],
        **dict.fromkeys(('right-rail', 'right-lower', 'right-cover'), rails),
    }
    for name, leads in joins.items():
        frame = by_name[name]
        (group, offset), = frame.pull
        anchors = plan['mutedRoutes'][name]
        if set(anchors) != set(leads):
            raise ValueError(f'Check pictured leads at {name}')
        moving = [k for k in leads if anchors[k] in group]
        fixed = [k for k in leads if not anchors[k]]
        if len(fixed) + len(moving) != len(leads):
            raise ValueError(f'Check lead anchors at {name}')
        steps = int(np.ceil(np.linalg.norm(offset)))
        shifts = np.linspace([0, 0, 0], offset, steps+1)
        gaps = []
        for keys, against, sign in ((fixed, group, -1), (moving, frame.before, 1)):
            if not keys:
                continue
            target = scene(model[k] for k in against)
            for k in keys:
                sweep = (paths[k] + sign*shifts[:, None, :]).reshape(-1, 3)
                gaps.append(clearance(target, sweep))
                if sign == 1:
                    tree = cKDTree(sweep)
                    gaps += [tree.query(paths[j])[0].min()-2*RADIUS for j in fixed]
        print(f'{name}: minimum sampled moving cable gap {min(gaps)*.4:.2f} mm')
        if min(gaps) <= 0:
            raise ValueError(f'Check lead routing during {name}')


def check_arms(routes, model, rear):
    """Screen modest opposite shoulder motion, with one flexible control point per lead."""
    pivot = np.array([0, -240, -40])
    for key, side, start in [('1', 1, 216), ('4', -1, 252)]:
        moving = range(start, start+31)
        arm = scene(model[k] for k in moving)
        frame = scene(m for k, m in model.items() if k not in moving)
        gaps, lengths, rear_gaps = [], [], []
        for degrees in range(-20, 21, 5):
            turn = Rotation.from_euler('x', degrees*side, degrees=True)
            knots = np.array(routes[key]['points'], float)
            knots[:3] = turn.apply(knots[:3]-pivot)+pivot
            knots[3] = (knots[3]+turn.apply(knots[3]-pivot)+pivot)/2
            _, free, length, bend = path(knots)
            lengths.append(length)
            gaps.extend([clearance(arm, turn.inv().apply(free-pivot)+pivot),
                         clearance(frame, free), bend-RADIUS])
            rear_gaps.append(clearance(arm, turn.inv().apply(rear-pivot)+pivot))
        print(f'Arm {key}: maximum lead length {max(lengths):.2f} cm, '
              f'minimum gap to C {min(rear_gaps)*.4:.2f} mm')
        if max(lengths) > LENGTHS[key] or min(gaps+rear_gaps) <= 0:
            raise ValueError(f'Check arm lead {key}')


def check_stance(model):
    def points(indices):
        return np.concatenate([model[i] for i in indices]).reshape(-1, 3)

    # A full turn about each shoulder stays inside this cylinder. Compare its
    # bounding radius with the axle separation less the wheel swept radius.
    floor = points(range(1, 49))[:, 1].max()
    for side, tyre, start in [('left', 61, 252), ('right', 85, 216)]:
        wheel = points(range(tyre-3, tyre+5))
        rim = points([tyre])
        radius = np.linalg.norm(wheel[:, 1:], axis=1).max()
        arm = points(range(start, start+31))
        pivot = np.array([-240, -40])
        sweep = np.linalg.norm(arm[:, 1:]-pivot, axis=1).max()
        margin = np.linalg.norm(pivot)-sweep-radius
        print(f'{side}: diameter {radius*.8:.1f} mm, wheel/arm gap at least {margin*.4:.1f} mm, '
              f'floor offset {(rim[:, 1].max()-floor)*.4:+.2f} mm')
        if margin <= 0 or abs(rim[:, 1].max()-floor) > 3:
            raise ValueError(f'Check {side} wheel')
    for k in (47, 48):
        tooth = points([k])[:, 2]
        if tooth.min() > -227 or tooth.max() > -168:
            raise ValueError(f'Tooth {k} must point to the green pad')
    bottom = points([136])[:, 1].max()
    gaps = [points([key])[:, 1].min()-bottom for key in (46, 42, 43)]
    print('Housing to block and white beams (mm):', *(round(g*.4, 2) for g in gaps))
    if not np.allclose(gaps, [1, 2, 2], rtol=0, atol=.01):
        raise ValueError('Check the support under the rear touch sensor')


def main():
    plan, rows, frames = load(HERE)
    check_collars(rows, frames)
    model = {key: mesh(line) for key, line in rows.items()}
    right_edge = model[161][:, :, 0].max()
    left_edge = model[166][:, :, 0].min()
    if not np.allclose([right_edge, left_edge], [10, 10], atol=.001, rtol=0):
        raise ValueError('Check the flexible bumper against the right elbow')
    check_stance(model)
    check_sections(model)
    check_cables(plan, model, frames)


if __name__ == '__main__':
    main()
