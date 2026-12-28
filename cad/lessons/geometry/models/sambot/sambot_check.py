"""Replay the SamBot lead routes, connector approaches, support and battery moves."""
from functools import cache
import itertools
import sys

import numpy as np
import open3d as o3d

from sambot_views import ROOT, HERE, parts, units, poses, routes, g, wires, leads, plan
import ribbon

# The routine check supplies the same overlap allowance for collars and friction pins.
sys.path.insert(0, str(ROOT/'tools/routine-check'))
from insert import World, TOL
from lib import rows, g as geometry


def require(condition, *message):
    if not condition:
        raise ValueError(*message)


def mesh(n, t):
    return g.placed(g.lib.triangles(n+'.dat'), t)


@cache
def part(i):
    n, _, t = parts[i]
    return mesh(n, t)


def support():
    from scipy.optimize import brentq
    tires = (122, 124)
    ev3 = parts[91][2]
    pack = mesh('95656', ev3 @ g.shift(0, 90, 0))
    lip = part(1)
    local_y = (lip - ev3[:3, 3]) @ ev3[:3, 1]
    require(local_y.min() > 108, 'Motor touches pack')
    print(f'Middle motor to battery plane: {(local_y.min()-108)*.4:.2f} mm')
    vertices = {i: part(i).reshape(-1, 3) for i in parts}

    def rest(angle):
        normal = np.array([0, np.cos(angle), np.sin(angle)])
        return {i: np.max(p @ normal) for i, p in vertices.items()}, normal

    def delta(angle):
        depth, _ = rest(angle)
        return depth[122]-max(v for i, v in depth.items() if i not in tires)

    tilt = brentq(delta, 0, .05)
    depth, normal = rest(tilt)
    floor = depth[122]
    free = .4*(floor - np.max(pack @ normal))
    require(abs(depth[124]-floor) < .01 and free > 0, 'Support')
    require({i for i, v in depth.items() if floor-v < .01} == {*tires, *range(98, 106)}, 'Support')
    print(f'Tyres and eight tips at {np.degrees(tilt):.3f} degrees. Pack clears by {free:.2f} mm.')


def mechanics():
    geometry.setup(ROOT/'ldraw/used-parts.zip')
    source = rows(HERE/'model.ldr')
    sensor, arm, brick = (units[k] for k in ('sensor', 'arm', 'ev3'))
    all_ids = set(parts)
    for battery in ('95646c01', '95646'):
        def world(q=None, s=None, lid=False):
            offsets = {**dict.fromkeys(brick, q), **dict.fromkeys(sensor, s)}
            model = []
            for i, st, n, c, t in source:
                if i == 91:
                    n = battery
                if offsets.get(i) is not None:
                    t = g.shift(*offsets[i]) @ t
                model.append((i, st, n, c, t))
            if lid:
                pose = g.shift(*q) @ parts[91][2] @ g.shift(0, 90, 0)
                model.append((141, 1, '99143' if battery == '95646' else '95656', 71, pose))
            return World(model)

        def check(label, w, group, stays, delta):
            travel = np.linalg.norm(delta)
            result = w.path(group, set(stays)-set(group), delta/travel, reach=travel)
            print(battery, label, 'extra overlap (LDU³)', result, flush=True)
            require(result[0] <= TOL, label, result)

        fixed = world()
        check(38, fixed, arm, range(1, 86), np.array([95, 0, 0]))
        check(39, fixed, [91], range(1, 91), np.array([-150, 0, 0]))
        check(41, fixed, list(range(92, 97)), range(1, 92), np.array([-95, 0, 0]))
        check(60, fixed, list(range(127, 131)), range(1, 127), np.array([0, -90, 0]))
        check(63, fixed, sensor, range(1, 133), np.array([0, -90, 0]))
        check(65, fixed, list(range(137, 141)), range(1, 137), np.array([-110, 0, 0]))
        for start, end in zip(('ready','lift','out'), ('lift','out','rest')):
            a, b = (np.array(poses[k]['sensor']) for k in (start, end))
            check('68 '+end, world(s=a), sensor, all_ids, b-a)
        parked = poses['rest']['sensor']
        check(69, world(s=parked), arm, all_ids, np.array(plan['steps'][68]['off'][0][1]))
        for start, end in zip(('rest', 'slide'), ('slide', 'open')):
            a, b = (np.array(poses[k]['ev3']) for k in (start, end))
            check('70 '+end, world(a, parked), brick, all_ids-set(arm), b-a)
        check(71, world(poses['open']['ev3'], parked, True), [141],
              all_ids-set(arm+brick), parts[91][2][:3,1]*120)


def distance(view, vertices):
    tensor = o3d.core.Tensor(np.reshape(vertices, (-1, 3)).astype(np.float32))
    return .4*float(view.compute_distance(tensor).numpy().min())


def connectors(fitted):
    """Sweep the entire plug against neighbouring parts, and probe space beside its clip."""
    tips = {key: leads.solids(line, plugs)[1:] for key, (_, line, plugs) in fitted.items()}
    for key, (_, _, plugs) in fitted.items():
        for end, (owner, pose) in enumerate(zip((routes[key]['from'], 91), plugs)):
            body = tips[key][end]
            others = [t for name, pair in tips.items() for j,t in enumerate(pair) if (name, j) != (key, end)]
            other_leads = [leads.solids(fitted[j][1], fitted[j][2])[0] for j in fitted if j != key]
            near = body.reshape(-1, 3)
            direction = pose[:3, 2]
            dest = near + direction*62
            lo, hi = np.minimum(near.min(0), dest.min(0))-30, np.maximum(near.max(0), dest.max(0))+30
            for i in parts:
                if owner == 1 and i > 90:  # optional plug goes in before the EV3
                    continue
                v = part(i)
                if i != owner and np.all(v.max((0,1)) >= lo) and np.all(v.min((0,1)) <= hi):
                    others.append(v)
            scene = ribbon.scene(others)
            sweep = np.unique(near, axis=0)
            probes = sweep[None] + np.arange(63)[:,None,None]*direction
            clearance = distance(scene, probes)
            clip = g.placed(np.array([[x, y, z] for x in range(-7,8)
                                      for y in range(13,23) for z in range(11,21)]), pose)
            side = distance(ribbon.scene(others+other_leads), clip)
            print(key, owner, f'plug approach {clearance:.2f} mm, clip probe {side:.2f} mm')
            require(clearance > .5 and side > .5, key, owner)


def route_at(start, end, fraction):
    def blend(a, b):
        return np.array(a)*(1-fraction) + np.array(b)*fraction
    return dict(ev3=blend(start['ev3'], end['ev3']), sensor=blend(start['sensor'], end['sensor']),
                points={k: blend(start['points'].get(k, v['points']), end['points'].get(k, v['points']))
                        for k, v in routes.items()})


def cables():
    routes['A'] = plan['optional']
    require({name: (v['from'], v['to'][0], v['to'][1], v['cm']) for name,v in routes.items()} ==
            {key: (owner, 91, key, 25) for key, owner in zip('BC24A', (4,11,130,136,1))}, 'ports')
    fitted = dict(wires(poses['ready']))
    if '--routes' not in sys.argv:
        connectors(fitted)
    stationary = set(parts)-set(sum(units.values(), []))
    banks = {key: ribbon.scene([part(i) for i in ids]) for key, ids in {**units, 'base': stationary}.items()}
    charge = g.placed(np.column_stack((np.zeros(76), np.full(76,80), np.arange(-111,-187,-1))), parts[91][2])
    lid = ribbon.scene([mesh('99143', parts[91][2] @ g.shift(0,90,0))])
    wheels = max(part(i)[:,:,1].max() for i in [122, 124])
    groups = [('ready', poses['ready'])]
    for a,b in itertools.pairwise(poses):
        groups.extend((f'{a}-{b} {f:g}', route_at(poses[a], poses[b], f)) for f in (.25,.5,.75))
        groups.append((b, poses[b]))
    arm_off = False
    worst = np.full(5, np.inf)
    for label, pose in groups:
        active = dict(wires(pose))
        solids = {key: ribbon.scene(leads.solids(rings, plugs)) for key, (_,rings,plugs) in active.items()}
        for key, (c,rings,plugs) in active.items():
            length, flat, edge = ribbon.bends(c,rings)
            gaps = {name: ribbon.gap(bank, rings - pose.get(name, 0)) for name, bank in banks.items()
                    if name != 'arm' or not arm_off}
            gaps['AA'] = ribbon.gap(lid, rings - pose['ev3'])
            gap = min(gaps.values())
            pair = min(ribbon.gap(view, rings) for k,view in solids.items() if k != key)
            worst = np.minimum(worst, [25-length, flat, edge, gap, pair])
            if label in poses:
                print(f'{label} {key} {length:.2f} cm, bends {flat:.2f}/{edge:.2f} mm, '
                      f'parts {gap:.2f} mm, other leads {pair:.2f} mm')
            require(length <= 25 and flat >= 3.5 and edge >= 8 and min(gap,pair) > .5,
                    label, key, length, flat, edge, gaps, pair)
            if not arm_off:
                require(rings[:,:,1].max() < wheels-45, 'Low loop', key)
            if label == 'ready':
                require(distance(solids[key], charge) > 4.5, 'Charging socket', key)
                if key == 'A':
                    # At 39, keep its free end behind the motors and the EV3.
                    # Check the installed plug and first bend as the EV3 comes across.
                    plug = leads.solids(rings, plugs)[1]
                    first = np.concatenate([plug.reshape(-1,3), rings[:55].reshape(-1,3)])
                    approach = np.arange(0, 151, 5)[:, None, None]*np.array([1,0,0])
                    require(distance(banks['ev3'], first[None]+approach) > .5, 'Middle plug')
            if label == 'rest':
                for shift in range(0, 96, 5):
                    require(ribbon.gap(banks['arm'], rings - [shift,0,0]) > .5, 'Arm movement', key)
            if label == 'open':
                for travel in range(0,121,5):
                    delta = pose['ev3'] + travel*parts[91][2][:3,1]
                    require(ribbon.gap(lid, rings-delta) > .5, 'Lid movement', key)
        if label == 'rest':
            arm_off = True
    print(len(groups), 'cable poses. Least slack (cm), bends, part and lead gaps (mm)', worst)


if __name__ == '__main__':
    support()
    if '--mount' in sys.argv:
        mechanics()
    else:
        cables()
