"""Check the parked pose, moving envelopes, proposed cable paths and the way to the battery lid."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import re
import sys

import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(HERE), str(CAD), str(CAD / 'variants'), str(CAD.parent / 'tools/routine-check')]
from assembly import lib, reference, placed, shift
import audit_geometry
import batteries
import leads
import vox
from flat_cable import surface
from step_plan import load
from pull import joints

# Distances in LDraw units. One stud is 20 LDU, 1 cm is 25 LDU.
# A lead is measured from tip to tip. The housing is 31 LDU up to its cable exit.
HOUSING = 31
LENGTHS = {'A': 25, 'D': 25, 'C': 50, '1': 35, '2': 25, '3': 25, '4': 35}


def mesh(row):
    name, pose = reference(row.split())
    return placed(lib.triangles(name), pose)


def placement(row):
    """Design, colour and pose, as the illustrator uses them."""
    fields = row.split()
    name, pose = reference(fields)
    return Path(name).stem, int(fields[1]), pose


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
    points = np.asarray(points, np.float32).reshape(-1, 3)
    return float(view.compute_distance(o3d.core.Tensor(points)).numpy().min())


def crosses(view, rings):
    """True if any line along the cable passes through a surface. Distance alone is unsigned."""
    start, travel = rings[:-1].reshape(-1, 3), np.diff(rings, axis=0).reshape(-1, 3)
    rays = np.concatenate([start, travel], axis=1).astype(np.float32)
    return bool((view.cast_rays(o3d.core.Tensor(rays))['t_hit'].numpy() < 1).any())


def sample(triangles, step):
    """Points no more than about one step apart over a mesh."""
    out = []
    for a, b, c in triangles:
        n = max(1, int(np.ceil(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/step)))
        out.extend(a + (b-a)*i/n + (c-a)*j/n for i in range(n+1) for j in range(n+1-i))
    return np.unique(np.round(out, 1), axis=0)


SHELL = sample(lib.triangles(leads.PLUG), 4)


def housing(pose, points=SHELL):
    return points @ pose[:3, :3].T + pose[:3, 3]


def outline(rings):
    """Close each 18-point section with points across its two flat faces."""
    t = np.linspace(0, 1, 6)[1:-1, None]
    faces = [rings[:, i, None] * (1-t) + rings[:, j, None] * t for i, j in ((8, 9), (17, 0))]
    return np.concatenate([rings, *faces], axis=1)


class Lead:
    """A flat cable with its two housings, and the bends in and across its flat faces."""

    def __init__(self, key, route, parts):
        self.key = key
        line, rings, self.plugs = leads.lead(key, route, parts)
        arc = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
        self.rings = outline(rings)
        self.mesh = surface(rings)
        # The first and last 8 LDU stay in the moulded relief or its opening.
        self.free = self.rings[4:-4]
        self.length = (arc[-1] + 2*HOUSING) / 25
        along = np.gradient(line, arc, axis=0)
        along /= np.linalg.norm(along, axis=1)[:, None]
        bend = np.gradient(along, arc, axis=0)
        width = rings[:, 4] - rings[:, 13]
        width /= np.linalg.norm(width, axis=1)[:, None]
        edge = (bend * width).sum(1)
        flat = np.linalg.norm(bend - edge[:, None] * width, axis=1)
        self.flat, self.edge = 1/flat.max(), 1/abs(edge).max()

    def points(self):
        """Cable and both housings. The seated housing is left out by the caller."""
        return np.concatenate([self.free.reshape(-1, 3), *map(housing, self.plugs)])

    def gap(self, other):
        mesh = scene([other.mesh])
        return 0 if crosses(mesh, self.rings) else clearance(mesh, self.rings)


def check_path(name, lead, view):
    """Check the stock length, both bend radii and the gap to the parts around a lead."""
    stock = LENGTHS[leads.port(lead.key)]
    gap = 0 if crosses(view, lead.free) else clearance(view, lead.free)
    print(f'{name}: {lead.length:.2f}/{stock} cm tip to tip, least bend radius {lead.flat*.4:.1f} mm '
          f'over the flat and {lead.edge*.4:.1f} mm on edge, surface gap {gap*.4:.2f} mm')
    if lead.length > stock or gap <= 0 or lead.flat*.4 < 3.5 or lead.edge*.4 < 8:
        raise ValueError(f'Check cable {name}')


def check_crossings(paths):
    gap, pair = min((paths[i].gap(paths[j]), i+' / '+j) for i, j in combinations(paths, 2))
    print(f'Closest flat faces {pair}: {gap*.4:.2f} mm')
    if gap <= 0:
        raise ValueError(f'Check crossing {pair}')


def check_support(lead, model):
    """Use the loose brick's own back plane before it moves onto the chassis."""
    key = lead.key
    rests = {'D-rest': (183, 186), 'A-rest': (184, 187), '2-rest': (146, 147), '3-rest': (146, 147)}
    loose = key in ('colour-free', 'range-free')
    if loose:
        # Screen upwards, battery on the table. Local Y points into the desk.
        normal = np.array([0, .8, -.6])
        floor = (model[283] @ normal).max()
    else:
        normal = np.array([0, 1, 0])
        floor = model[61][:, :, 1].max()
    height = floor - lead.points() @ normal
    if height.min() < 0:
        raise ValueError(f'{key} crosses the tabletop by {-height.min()*.4:.2f} mm')
    if key in rests:
        gap = clearance(scene(model[k] for k in rests[key]), lead.free)
    elif loose or key in ('1-rest', '4-rest'):
        gap = height.min()
    else:
        return
    print(f'{key}: support gap {gap*.4:.3f} mm')
    if not 0 < gap <= 1:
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


def check_cables(plan, model, parts, frames):
    routes = plan['routes']
    # The tread guide is forward (+Z) and up is -Y, so the robot's right is +X.
    # Check both ends of each drive lead, including the loose stages.
    for port, motor, side, jack in [('A', 73, 1, 57), ('D', 49, -1, -27)]:
        for key in routes:
            if leads.port(key) == port:
                first, last = leads.ends(key, routes[key], parts)
                if (not np.allclose(first[:3, 3], [60*side, -230, 59], atol=.1)
                        or (key == port and abs(last[0, 3] - jack) > .1)):
                    raise ValueError(f'Check motor {motor} and port {port}')
        if np.sign(model[motor][:, :, 0].mean()) != side:
            raise ValueError(f'Check the side of motor {motor}')
    by_name = {frame.step['id']: frame for frame in frames}
    # Before the blue beam goes in, the leads rise through its future position.
    # Check each hold against only the parts in place at that stage.
    stages = {'gyro': 'cross-mount', 'touch': 'cross-mount'}
    stages.update({f'{p}-{hold}': 'tread-hinge' for p in '23' for hold in ('lift', 'swing')})
    views = {name: scene(model[k] for k in by_name[name].assembled) for name in set(stages.values())}
    view = scene(model.values())
    brick = scene([model[205], model[283]])
    paths = {key: Lead(key, route, parts) for key, route in routes.items()}
    for key, lead in paths.items():
        check_support(lead, model)
        loose = key in ('colour-free', 'range-free')
        around = brick if loose else views[stages[key]] if key in stages else view
        check_path(key, lead, around)
    # Loose leads are held clear of each other before the final connections.
    staged = [p+'-rest' for p in 'AD2314']
    for stage in [['gyro', 'touch'], ['2-lift', '3-lift'], ['2-swing', '3-swing'], ['2-rest', '3-rest', 'D-free'],
                  ['colour-free', 'range-free'],
                  staged, ['A', 'D', *staged[2:]], ['A', 'D', '2', '3', *staged[4:]],
                  ['A', 'D', '2', '3', '1', '4-rest'], list(LENGTHS)]:
        check_crossings({key: paths[key] for key in stage})
    check_plugs(model, parts, by_name)
    check_moves(by_name, model, paths)
    check_joins(plan, by_name, model, paths)
    check_arms(routes, model, parts, paths['C'])


def check_plugs(model, parts, by_name):
    """Slide each keyed housing straight into its socket past the parts in place at that step."""
    fine = sample(lib.triangles(leads.PLUG), 2)
    latch = fine[fine[:, 1] > 9]
    for step, port, own in [
            ('gyro-lead', '2', 118), ('touch-lead', '3', 136), ('right-drive', 'D', 49), ('left-drive', 'A', 73),
            ('sensor-leads', '1', 205), ('sensor-leads', '4', 205), ('drive-ports', 'A', 205),
            ('drive-ports', 'D', 205), ('input-ports', '2', 205), ('input-ports', '3', 205),
            ('colour-wire', '1', 240), ('range-wire', '4', 276), ('arm-lead', 'C', 126), ('arm-lead', 'C', 205)]:
        x = (leads.ENDS[port][1], port) if own == 205 else None
        pose = leads.seated(parts[own], x)
        others = [k for k in by_name[step].before if k != own]
        near = scene(model[k] for k in others)
        gaps = [clearance(near, housing(shift(*(pull*pose[:3, 2])) @ pose, fine)) for pull in range(0, 61, 3)]
        finger = clearance(near, housing(pose, latch))
        print(f'{step}, port {port} at {parts[own][0]}: housing passes with {min(gaps)*.4:.1f} mm, '
              f'{finger*.4:.1f} mm beside the seated latch')
        if min(gaps) <= 0 or finger*.4 < 3:
            raise ValueError(f'Check plug access at {step}')


def check_moves(by_name, model, paths):
    """Screen the changes of hold with the axle, hinge or bars already in place.

    Interpolate between matching fractions of each span. This checks a
    corridor for each end, without attempting to model the changing slack.
    """
    def stations(lead):
        line = lead.rings.mean(1)
        distance = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
        pick = np.linspace(0, distance[-1], 221)
        return lead.rings[np.abs(distance[:, None] - pick).argmin(0)]

    for name, moves in [
            ('cross-mount', [('gyro', '2-lift'), ('touch', '3-lift')]),
            ('tread-hinge', [('2-lift', '2-swing'), ('3-lift', '3-swing')]),
            ('tread-hinge', [('2-swing', '2-rest'), ('3-swing', '3-rest')]),
            ('bridge-mount', [('D-free', 'D-rest')])]:
        target = scene(model[k] for k in by_name[name].assembled)
        samples, gaps = [], []
        for start, end in moves:
            old, new = paths[start], paths[end]
            if not np.allclose(old.plugs[0], new.plugs[0]):
                raise ValueError(f'Detached plug between {start} and {end}')
            positions = np.linspace(stations(old), stations(new), 51)
            samples.append(positions)
            gaps.append(clearance(target, positions[:, 4:]))
            if any(crosses(target, pose[4:]) for pose in positions):
                gaps.append(0)
            gaps.append(clearance(target, np.linspace(housing(old.plugs[1]), housing(new.plugs[1]), 51)))
        for a, b in combinations(samples, 2):
            # Sections lie 4 LDU apart and their points 2.5 LDU, so allow for the spacing.
            gaps.extend(cKDTree(u.reshape(-1, 3)).query(v.reshape(-1, 3))[0].min() - .8 for u, v in zip(a, b))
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
    for name, keys in joins.items():
        frame = by_name[name]
        (group, offset), = frame.pull
        anchors = plan['mutedRoutes'][name]
        if set(anchors) != set(keys):
            raise ValueError(f'Check pictured leads at {name}')
        moving = [k for k in keys if anchors[k] in group]
        fixed = [k for k in keys if not anchors[k]]
        if len(fixed) + len(moving) != len(keys):
            raise ValueError(f'Check lead anchors at {name}')
        steps = int(np.ceil(np.linalg.norm(offset) / 2))
        shifts = np.linspace([0, 0, 0], offset, steps+1)
        gaps = []
        for travel, against, sign in ((fixed, group, -1), (moving, frame.before, 1)):
            if not travel:
                continue
            target = scene(model[k] for k in against)
            for k in travel:
                sweep = paths[k].free[::2].reshape(-1, 3) + sign*shifts[:, None, :]
                gaps.append(clearance(target, sweep))
                if sign == 1:
                    gaps += [clearance(scene([paths[j].mesh]), sweep) for j in fixed]
        print(f'{name}: minimum sampled moving cable gap {min(gaps)*.4:.2f} mm')
        if min(gaps) <= 0:
            raise ValueError(f'Check lead routing during {name}')


def check_arms(routes, model, parts, rear):
    """Screen modest opposite shoulder motion, with one flexible control point per lead."""
    pivot = np.array([0, -240, -40])
    for key, side, start in [('1', 1, 216), ('4', -1, 252)]:
        moving = range(start, start+31)
        arm = scene(model[k] for k in moving)
        frame = scene(m for k, m in model.items() if k not in moving)
        gaps, lengths, rear_gaps = [], [], []
        device = leads.ENDS[key][0]
        for degrees in range(-20, 21, 5):
            turn = Rotation.from_euler('x', degrees*side, degrees=True)
            knots = np.array(routes[key]['points'], float)
            knots[:3] = turn.apply(knots[:3]-pivot)+pivot
            knots[3] = (knots[3]+turn.apply(knots[3]-pivot)+pivot)/2
            about = np.eye(4)
            about[:3, :3] = turn.as_matrix()
            about = shift(*pivot) @ about @ shift(*-pivot)
            name, colour, pose = parts[device]
            lead = Lead(key, {**routes[key], 'points': knots}, {**parts, device: (name, colour, about @ pose)})
            lengths.append(lead.length)
            free = lead.free.reshape(-1, 3)
            gaps.extend([clearance(arm, turn.inv().apply(free-pivot)+pivot),
                         clearance(frame, free), lead.flat-3.5/.4])
            rear_gaps.append(clearance(arm, turn.inv().apply(rear.rings.reshape(-1, 3)-pivot)+pivot))
        print(f'Arm {key}: maximum lead length {max(lengths):.2f} cm, minimum gap {min(gaps)*.4:.2f} mm, '
              f'to C {min(rear_gaps)*.4:.2f} mm')
        if max(lengths) > LENGTHS[key] or min(gaps+rear_gaps) <= 0:
            raise ValueError(f'Check arm lead {key}')


def solid(group):
    return [placed(lib.triangles(name+'.dat'), pose) for name, _, pose in group.values()]


def moved(group, by):
    return {k: (name, colour, by @ pose) for k, (name, colour, pose) in group.items()}


def overlap(group, others):
    """Shared volume of two sets of placed parts, pair by pair, in cubic LDU."""
    shared = {}
    for i, (name, _, pose) in group.items():
        for j, (other, _, at) in others.items():
            if vox.near(vox.aabb(name, pose), vox.aabb(other, at)):
                shared[i, j] = vox.count(name, pose, other, at)[0]
    return shared


def check_batteries(plan, parts):
    """Take the finished robot apart up to the battery lid, in the order and directions pictured.

    The changes of hold between two pictured cable paths are not modelled.
    """
    audit_geometry.setup(str(CAD.parent / 'ldraw/used-parts.zip'))
    floor = placed(lib.triangles(parts[61][0]+'.dat'), parts[61][2])[:, :, 1].max()
    desk = np.array([[[-1, 0, -1], [1, 0, -1], [1, 0, 1]], [[-1, 0, -1], [1, 0, 1], [-1, 0, 1]]])*900. + [0, floor, 0]
    section = plan['batteries']['steps']

    # The five plugs leave the EV3 with everything else in place.
    fine = sample(lib.triangles(leads.PLUG), 2)
    near = scene(solid({k: v for k, v in parts.items() if k != batteries.BRICK}))
    for port in section[0]['unplug']:
        pose = leads.seated(parts[batteries.BRICK], (leads.ENDS[port][1], port))
        gap = min(clearance(near, housing(shift(*(pull*pose[:3, 2])) @ pose, fine)) for pull in range(0, 61, 3))
        print(f'Unplug {port}: housing passes with {gap*.4:.1f} mm')
        if gap <= 0:
            raise ValueError(f'Check the way out of plug {port}')

    for step in section:
        name = step['id']
        fixed, unit = batteries.state(plan, parts, step)
        to = batteries.place(plan, step.get('to'))
        paths = {key: Lead(*batteries.lead(plan, parts, key)) for key in step['cables']}
        # Cables in the EV3 travel with it. All others stay where they are drawn.
        follow = {key for key in step['cables'] if key.endswith(('-out', '-table'))}
        here = [unit] if 'to' not in step else [moved(unit, to)]
        if 'pull' in step:
            offset = np.array(step['pull'], float)
            way = [s*offset for s in np.linspace(0, 1, int(np.linalg.norm(offset)//4) + 1)]
            seat, worst = overlap(unit, fixed), 0
            for by in way:
                for pair, volume in overlap(moved(unit, shift(*by)), fixed).items():
                    worst = max(worst, volume - seat.get(pair, 0))
            print(f'{name}: {len(unit)} parts leave over {np.linalg.norm(offset)*.4:.0f} mm, '
                  f'largest added overlap {worst:.0f} LDU³')
            if worst > 100:
                raise ValueError(f'Check the way out at {name}')
            if 'to' not in step:
                here = [moved(unit, shift(*by)) for by in way]
        elif 'to' in step:
            # The lid opens upwards from the EV3 on the table.
            bottom = np.concatenate(solid(here[0]))[:, :, 1].max()
            lid = {batteries.PACK: here[0][batteries.PACK]}
            opening = [moved(lid, shift(0, -rise, 0)) for rise in range(0, step['lift']+1, 5)]
            worst = max((v for group in [here[0], *opening] for v in overlap(group, fixed).values()), default=0)
            print(f'{name}: EV3 {(bottom-floor)*.4:+.2f} mm from the table, largest overlap with the robot {worst:.0f} LDU³')
            if abs(bottom-floor) > .5 or worst:
                raise ValueError(f'Check the place of the EV3 at {name}')
            here += opening
        view = scene([*solid(fixed), desk, *(m for group in here for m in solid(group))])
        still = scene([*solid(fixed), desk, *solid(here[0])])
        for key, lead in paths.items():
            check_path(f'{name}, {key}', lead, still if key in follow and 'lift' not in step else view)
        check_crossings(paths)

    # The first step names the one that clips on the second tread link. The last one names
    # the build it returns to and the range to undo.
    first, last = (batteries.number(plan, step['id']) for step in (section[0], section[-1]))
    link = 1 + next(i for i, s in enumerate(plan['steps']) if s['id'] == 'tread-hinge')
    named = {section[0]['id']: {link}, section[-1]['id']: {first-1, first, last-1}}
    for step in section:
        expected = named.get(step['id'], set())
        for text in step['text']:
            if {int(n) for n in re.findall(r'\b\d{3}\b', ' '.join(text))} != expected:
                raise ValueError(f"Check the step numbers at {step['id']}: {text}")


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
    parts = {key: placement(line) for key, line in rows.items()}
    check_cables(plan, model, parts, frames)
    check_batteries(plan, parts)


if __name__ == '__main__':
    main()
