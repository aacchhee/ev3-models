"""Check the wired base, its ground plane and the service space below the EV3."""
import math
from collections import Counter
from functools import cache
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[4] / p) for p in ('cad', 'cad/variants', 'tools/hole-marks', 'tools')]
import assembly
import keyed_leads
import ribbon
import step_plan

plan, rows, frames = step_plan.load(HERE)
parts = {i: (s.split()[-1][:-4], int(s.split()[1]), assembly.reference(s.split())[1])
         for i, s in rows.items()}


def check(condition, description):
    if not condition:
        raise ValueError(description)


def placed(name, pose):
    return assembly.placed(assembly.lib.triangles(name + '.dat'), pose)


@cache
def mesh(i):
    return placed(parts[i][0], parts[i][2])


@cache
def bounds(i):
    points = mesh(i).reshape(-1, 3)
    return points.min(axis=0), points.max(axis=0)


def support():
    # All measurements are LDU. Down is +Y. The unladen tyre radius is 70.
    right, left, ball = [parts[i][2][:3, 3] for i in (22, 28, 113)]
    axle = (right + left)/2
    span, drop, _ = (axle - ball) * [1, -1, 0]
    theta = math.atan2(drop, span) - math.asin((70 - 22.5)/math.hypot(span, drop))
    down = np.array([math.sin(theta), math.cos(theta), 0])
    forward = np.array([math.cos(theta), -math.sin(theta), 0])
    touches = {22, 28, 113}
    gaps = {i: .4*(70 - (mesh(i) @ down).max()) for i in parts}
    check(max(abs(gaps[i]) for i in touches) < .01, 'Check the three contact heights')
    clearance = min(gaps[i] for i in parts if i not in touches)
    check(clearance > 0, 'Part below the floor')
    print(f'Pitch {math.degrees(theta):.4f} degrees. Nearest other part {clearance:.1f} mm above floor.')

    # Sum the three reactions and both horizontal moments about the axle.
    matrix = np.array([[1, forward @ p, p[2]] for p in (left, right, ball)])
    loads = []

    def point(weight, p):
        loads.append(weight * np.linalg.solve(matrix.T, [1, forward @ p, p[2]]))

    # Approximate masses in grams. Use half an ABS bounding box for small pieces.
    estimates = {'95646': 300, '95658': 78, '99455': 40, '95650': 18, '95648': 17,
                 '99380': 20, '99948': 24, '41897': 18, '56908': 10, '64178': 14,
                 '64179': 10, '92911': 4}
    for i, (name, _, _) in parts.items():
        lo, hi = bounds(i)
        point(estimates.get(name, np.prod(hi-lo)*.4**3/1000*.51), (lo+hi)/2)
    for route in plan['routes'].values():
        centres, _, _ = keyed_leads.lead(route, parts)
        point(4+.22*route['cm'], centres.mean(0))
    loads = np.array(loads)
    worst = np.where(loads < 0, loads*1.35, loads*.65).sum(0)
    check(min(worst) > 0, 'A contact could unload within the mass range')
    print('Estimated weight shares, left, right and caster', (loads.sum(0)/loads.sum()).round(3))
    print('Conservative minima for independent ±35% mass changes', (worst/(1.35*loads.sum())).round(3))


def plugs():
    """Sweep connector vertices through 24 mm in the actual order of the build."""
    import open3d as o3d
    previous = {}
    for frame in frames:
        task = frame.step['id']
        if not task.startswith(('plug-', 'cable-')):
            continue
        port = {'plug-touch': '4', 'plug-gyro': '2'}.get(task, task.split('-')[1].upper())
        route = plan['routes'][port]
        _, rings, poses = keyed_leads.lead(route, parts)
        for j, pose in enumerate(poses):
            if j == 0 and port in '24AD' and task.startswith('cable-'):
                continue
            if j == 1 and task.startswith('plug-'):
                continue
            ignore = (route['from'], 1)[j]
            tip = placed('933c01', pose).reshape(-1, 3)
            axis = pose[:3, 2]
            lo = tip.min(0) + np.minimum(axis, 0)*60
            hi = tip.max(0) + np.maximum(axis, 0)*60

            def nearby(a, b):
                return np.all(lo < b) and np.all(hi > a)

            bodies = [mesh(i) for i in frame.before if i != ignore and nearby(*bounds(i))]
            bodies += [b for b in previous.values() if nearby(b.min((0, 1)), b.max((0, 1)))]
            if bodies:
                view = ribbon.scene(bodies)
                rays = np.concatenate([tip, np.broadcast_to(axis, tip.shape)], axis=1)
                hit = view.cast_rays(o3d.core.Tensor(rays.astype('f')))['t_hit'].numpy()
                check(not (hit < 60).any(), f'Check insertion of plug {port}, end {j}')
        if task.startswith('cable-'):
            previous[port] = np.concatenate(keyed_leads.solids(rings, poses))
    check(set(previous) == set('1234ABCD'), 'Incomplete wiring')


def radius(triangles, axis, centre):
    """Minimum distance from an axis to projected faces, edges and vertices."""
    u = np.delete(triangles-centre, axis, axis=2)
    d = np.roll(u, 1, axis=1) - u
    area = u[..., 0]*d[..., 1] - u[..., 1]*d[..., 0]
    if ((area > 0).all(axis=1) | (area < 0).all(axis=1)).any():
        return 0
    t = np.clip(-(u*d).sum(axis=2) / np.maximum((d*d).sum(axis=2), 1e-15), 0, 1)
    return np.linalg.norm(u+t[..., None]*d, axis=2).min()


def rotation(wires):
    """Check full cylinders enclosing the tyres with rims, and the four wall rollers."""
    def sweep(i, axis, ignore):
        a, b = bounds(i)
        p = parts[i][2][:3, 3]
        outer = np.linalg.norm(np.delete(mesh(i)-p, axis, axis=2), axis=2).max()
        clearance = np.inf
        for j, h in [(j, mesh(j)) for j in parts if j not in ignore] + wires:
            span = h[:, :, axis]
            near = (span.max(1) > a[axis]+.001) & (span.min(1) < b[axis]-.001)
            if near.any():
                gap = radius(h[near], axis, p) - outer
                check(gap > 0, f'Wheel {i} and part {j}')
                clearance = min(clearance, gap)
        print(f'Wheel {i} swept clearance at least {clearance*.4:.2f} mm.')

    for wheel in (22, 28):
        # Inside the tyre cylinder the axle, bushes and rim turn together.
        sweep(wheel, 2, range(wheel-3, wheel+2))
    for roller, axle in [(146, 144), (148, 145), (226, 224), (228, 225)]:
        sweep(roller, 1, [roller, axle])


def service(wires):
    """Extrude the bounding boxes of both battery options through 48 mm."""
    for name in ('95656', '99143'):
        solid = placed(name, parts[1][2] @ assembly.shift(0, 90, 0))
        low, high = solid.min((0, 1)), solid.max((0, 1)) + [0, 120, 0]
        for key, h in wires:
            contact = (h.min(1) < high).all(1) & (h.max(1) > low).all(1)
            check(not contact.any(), f'Cable {key} in exit of {name}')
    print('Both battery exits clear of leads and plugs.')


def bumper(wires):
    """Allow 3.2 mm inward travel of the touch plunger and its external pad."""
    travel = 8
    moving = range(212, 218)
    for i in moving:
        lo, hi = bounds(i)
        for j, h in [(j, mesh(j)) for j in parts if j not in moving] + wires:
            # The 4L shaft engages the switch and slides through the guide eye.
            if i == 212 and j in (186, 197):
                continue
            hit = ((lo - [travel, 0, 0] < h.max(1)).all(1) & (hi > h.min(1)).all(1)).any()
            check(not hit, f'Bumper {i} and part {j}')
    print('External touch pad clear for 3.2 mm. Internal switch travel unspecified.')


def wiring():
    import open3d as o3d
    routes = plan['routes']
    check(Counter(d['cm'] for d in routes.values()) == {25: 5, 35: 2, 50: 1}, 'Cable lengths')
    check(len(set(d['colour'] for d in routes.values())) == 8, 'Cable colours')
    pack = placed('95656', assembly.shift(-160, 10, 0))
    leads = [placed('933c01', t) for route in routes.values() for t in keyed_leads.ends(route, parts)]
    world = ribbon.scene([*(mesh(i) for i in parts), pack, *leads])
    wires = []
    for key, route in routes.items():
        check(route['to'] == [1, key], f'Check EV3 socket {key}')
        rings, poses = keyed_leads.check(key, route, parts, world)
        wires.append((key, np.concatenate(keyed_leads.solids(rings, poses))))
        cable = keyed_leads.surface(rings)
        world.add_triangles(o3d.core.Tensor(cable.reshape(-1, 3).astype('f')),
                            o3d.core.Tensor(np.arange(cable.size//3, dtype='uint32').reshape(-1, 3)))
        p = rings.reshape(-1, 3)
        # The charging plug travels 30 mm along the negative Z axis.
        corridor = p - [-160, 0, 0]
        corridor[:, 2] -= np.clip(p[:, 2], -186, -111)
        check(np.min(np.linalg.norm(corridor, axis=1)) > 10, f'Charging access at cable {key}')
    rotation(wires)
    bumper(wires)
    service(wires)


if __name__ == '__main__':
    support()
    plugs()
    wiring()
