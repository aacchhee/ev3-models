"""Moves after Discovery's build. Keep the drawing and sweep in the same coordinates."""
import numpy as np


def stages(plan, ids):
    """Offsets accumulate. An upright leaves completely, but is pictured midway out."""
    offsets = {i: np.zeros(3) for i in ids}
    for step in plan['steps']:
        name = step['id']
        if name not in plan['batteryMoves']:
            continue
        spec = plan['batteryMoves'][name]
        moving = {i: np.array(v) for group, v in spec.get('move', []) for i in group}
        if not moving.keys() <= offsets.keys() or step['refs']:
            raise ValueError(f'Invalid battery move at {name}')
        yield name, offsets.copy(), moving
        for key, shift in moving.items():
            if spec.get('off'):
                del offsets[key]
            else:
                offsets[key] = offsets[key] + shift


def view(plan, step, before, moving):
    name = step['id']
    # Use the drive base for clarity. Keep any fitted extras on during service.
    base = next(s['draw'] for s in plan['steps'] if s['id'] == 'final')
    showing = [i for i in step.get('draw', base) if i in before]
    ids = [i for i in showing if i not in moving] + [i for i in showing if i in moving]
    fraction = plan['batteryMoves'][name].get('fraction', 1)
    offsets = [before[i] + fraction * moving.get(i, 0) for i in ids]
    return ids, np.array(offsets), sum(i not in moving for i in showing)


def check_path(pictures):
    """Sweep both wheels, all posts, the equipped brick and both battery options."""
    from insert import World, TOL
    from vox import shiftm
    parts, plan = pictures.parts, pictures.plan
    for brick, lid in [('95646', '99143'), ('95646c01', '95656')]:
        for step, offsets, moving in stages(plan, parts):
            if step == 'ease-cables':
                continue
            bodies = [(i, 1, brick if i == 75 else part, col, shiftm(at, offsets[i]))
                      for i, (part, col, at) in parts.items() if i in offsets]
            if step == 'replace-cells':
                # Once released, both battery options must have 48 mm of space.
                bodies = [row for row in bodies if row[0] != 75]
                m = shiftm(parts[75][2], offsets[75] + [0, 90, 0])
                bodies.append((75, 1, lid, 71, m))
                moving = {75: np.array([0, 120, 0])}
            world = World(bodies)
            for vector in set(map(tuple, moving.values())):
                group = [i for i in moving if tuple(moving[i]) == vector]
                length = np.linalg.norm(vector)
                volume, i, j, d = world.path(group, offsets.keys() - set(group), vector / length, reach=length)
                if volume > TOL:
                    raise ValueError(f'{brick} {step}: {i} hits {j} at {d} LDU')
    print('Discovery battery changes: wheel slides, post release and lift, EV3 and both covers clear')


def check_floor(pictures, cables):
    """Find the supporting plane through the actual tyre treads and caster ball."""
    from scipy.optimize import brentq
    parts = pictures.parts
    def bottom(mesh, slope):
        xyz = mesh.reshape(-1, 3)
        return np.max(xyz[:, 1] + slope * xyz[:, 2])

    def foot(i, slope):
        return bottom(pictures.triangles(i), slope)

    slope = brentq(lambda a: foot(4, a) - foot(155, a), -.1, .1)
    floor = foot(4, slope)
    factor = .4 / np.hypot(1, slope)
    pack = pictures.g.placed(pictures.draw.coloured('95656.dat')[0], parts[75][2]) + [0, 90, 0]
    gap = factor * (floor - bottom(pack, slope))
    if abs(foot(22, slope) - floor) > .01 or gap <= 0:
        raise ValueError('Check wheel seating and pack clearance')
    hard = min((factor * (floor - foot(i, slope)), i) for i in parts if i not in (4, 22, 155))
    wire = min((factor * (floor - bottom(tri, slope)), name) for name, solids in cables.items() for tri in solids)
    if min(hard[0], wire[0]) <= .5:
        raise ValueError(f'Ground clearance: part {hard}, lead {wire}')
    print(f'Floor at {np.degrees(np.arctan(slope)):.2f} degrees: pack {gap:.1f} mm, '
          f'part {hard[1]} {hard[0]:.1f} mm, cable {wire[1]} {wire[0]:.1f} mm')


def check_wires(pictures, fitted, scene_for):
    """Check the moved loops, keeping the keyed ends seated on each version."""
    parts, plan, leads = pictures.parts, pictures.plan, pictures.leads
    stages_by_id = {name: (before, moving) for name, before, moving in stages(plan, parts)}
    lower, lift = stages_by_id['lift-ev3']
    pull = stages_by_id['free-uprights'][1]
    out = stages_by_id['lift-uprights'][1]
    poses = plan['batteryPoses']
    routes = plan['routes']

    # Extend the standard 8 x 30 mm charging clearance check to the fitted leads.
    for name, solids in fitted.items():
        xyz = np.vstack([mesh.reshape(-1, 3) for mesh in solids])
        radius = np.linalg.norm(xyz[:, :2] - [-60, -190], axis=1)
        along = np.maximum(21 - xyz[:, 2], xyz[:, 2] - 96)
        if np.hypot(np.maximum(0, radius - 10), np.maximum(0, along)).min() <= 1.25:
            raise ValueError(f'{name} blocks the charging socket')

    # The posts slide out and then straight up through the eased loops.
    swept = []
    for key, shift in pull.items():
        xyz = pictures.triangles(key).reshape(-1, 3)
        # The gyro lead lies above the seated post, inboard of the lifted post.
        for start, delta in ((xyz, shift), (xyz + shift, out[key])):
            stroke = np.vstack((start, start + delta))
            swept.append((stroke.min(0), stroke.max(0)))
    # Both released covers must clear the leads throughout their travel.
    covers = [pictures.g.placed(pictures.draw.coloured(lid + '.dat')[0], parts[75][2])
              + lift[75] + [0, 90 + d, 0]
              for lid in ('99143', '95656') for d in range(0, 121, 6)]
    access = leads.scene(covers)
    for alpha in np.linspace(0, 1, 11):
        offsets = {key: offset + alpha * lift.get(key, 0) for key, offset in lower.items()}
        scene = scene_for(offsets)
        placed = {}
        for name in fitted:
            route = routes[name]
            start, finish = (np.array(poses[k][name]) for k in ('eased', 'raised'))
            points = start + alpha * (finish - start)
            # The right colour lead bows towards the numbered ports while the
            # EV3 clears the frame. Both seated endpoints remain unchanged.
            if name == 'right':
                points[5, 2] += 8 * (4 * alpha * (1 - alpha))
            current = dict(route, points=points)
            plugs = (offsets[route['from']], offsets[75])
            rings, ends = leads.check(f'lift {alpha:g} {name}', current, parts, scene, plugs)
            if alpha == 0:
                for low, high in swept:
                    dist = np.linalg.norm(np.maximum(0, np.maximum(low - rings, rings - high)), axis=-1)
                    if dist.min() <= 1.25:
                        raise ValueError(f'Upright cannot clear {name}')
            for other, view in placed.items():
                if routes[other]['port'] != route['port'] and leads.gap(view, rings) <= .5:
                    raise ValueError(f'{name} touches {other} during the lift')
            placed[name] = leads.scene(leads.solids(rings, ends))
            if alpha == 1 and leads.gap(access, rings) <= .5:
                raise ValueError(f'{name} obstructs the lid')
