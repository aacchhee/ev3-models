"""Replay Enterprise's pulls, cable routes and inventory against the fitted CAD."""
import argparse
from collections import Counter
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

from generate import HERE, ROOT, LESSONS, frames, lines, plan, plate_index


def test_pulls(parts, np):
    """Sweep along the actual directions in the plan. Keep optional equipment
    fitted even where a teaching view hides it to show the attachment."""
    from insert import World, TOL
    cases = []
    mounted = []
    for number, frame in enumerate(frames, 1):
        step = frame.step
        old = step.get('only', mounted).copy()
        for group, shift in frame.pull:
            if np.linalg.norm(shift) and step['id'] not in ('tyre-right', 'tyre-left'):
                delta = np.array(shift)
                cases.append((number, group, old.copy(), delta))
            old.extend(group)
        if 'only' not in step:
            mounted.extend(step['refs']+step.get('join', []))
    total = 0
    for version in ('95646c01', '95646'):
        world = World([(key, 1, version if key == 23 else name, colour, pose)
                       for key, (name, colour, pose) in parts.items()])
        for n, group, old, shift in cases:
            if version == '95646' and 23 not in group:
                old = [j for j in old if j == 23]
            if not old:
                continue
            travel = np.linalg.norm(shift)
            volume, part, obstruction, at = world.path(group, old, shift/travel, reach=travel)
            if volume > TOL:
                raise ValueError(f'Step {n}, placement {part} hits {obstruction} at {at} LDU with {version}')
            total += 1
    print(f'{total} insertion sweeps, including joined units and both battery covers')


def supports(pictures, np):
    """A hard floor tangent to both rolling radii. Positive gaps are above it."""
    def radius(key, x):
        xy = pictures.triangles(key).reshape(-1, 3)[:, :2]
        return np.linalg.norm(xy-[x, -54], axis=1).max()

    front, rear = radius(6, 150), radius(45, -110)
    sine = (front-rear)/260
    cosine = np.sqrt(1-sine**2)

    def gap(xyz):
        pts = xyz.reshape(-1, 3)
        return np.min(front + sine*(pts[:, 0]-150) - cosine*(pts[:, 1]+54))

    for key in pictures.parts.keys()-{6, 65, 45, 86}:
        height = gap(pictures.triangles(key))
        if height < 0:
            raise ValueError(f'Placement {key} reaches the floor ({height:.1f} LDU)')
    for key in (12, 72, 118):
        print(f'Placement {key} estimated floor clearance {gap(pictures.triangles(key))*.4:.1f} mm')
    return gap


def test_motion(pictures, np):
    """Spin wheels about their axle centres. Check the prewired gyro's approach."""
    from insert import World, TOL
    from vox import shiftm
    from wiring import plug
    parts = pictures.parts
    wheels = ((range(43, 48), -110), (range(84, 89), -110),
              (range(2, 7), 150), (range(62, 67), 150))
    worst = 0
    for group, x in wheels:
        for angle in range(0, 360, 15):
            rot = pictures.g.rotation(angle, 'z', np.array([x, -54, 0.]))
            world = World([(k, 1, n, c, rot@m if k in group else m)
                           for k, (n,c,m) in parts.items()])
            for a in group:
                for b in parts.keys()-set(group):
                    if (a,b) in ((2,1),(62,59)):  # Turn together with the integral hub.
                        continue
                    volume = world.ov(a,b)
                    if volume > TOL:
                        raise ValueError(f'Wheel piece {a} hits {b} at {angle}°')
                    worst = max(worst,volume)
    print(f'Four wheel rotations at 15° intervals, peak sampled overlap {worst} LDU³')

    for name, host in (('gyro', 113), ('tool', 12)):
        frame = next(f for f in frames if f.step['id'] == name)
        (group, shift), = frame.pull
        body = set(frame.assembled)-set(group)
        rows = [(k, 1, *parts[k]) for k in body | set(group)]
        rows.append((121, 1, '933c01', 47, plug(host)))
        distance = np.linalg.norm(shift)
        sweep = World(rows).path(group+[121], body, np.array(shift)/distance, reach=distance)
        if sweep[0] > TOL:
            raise ValueError(f'Prewired {name} hits the body {sweep}')
        if name == 'gyro':
            # Leave the studs clear of the frame as in the depth inset.
            offset = plan['details']['gyro-pins']['offset']
            axles = [111, 115]
            rows = [(k,i,n,c,shiftm(m, offset) if k in axles else m)
                    for k,i,n,c,m in rows]
            trial = World(rows).path(group+[121], body, np.array(shift)/distance, reach=distance)
            if trial[0] > TOL:
                raise ValueError(f'Gyro alignment blocked {trial}')
            finish = World([(k,1,*v) for k,v in parts.items()]).path(axles, set(parts)-set(axles), [1,0,0], reach=offset[0])
            if finish[0] > TOL:
                raise ValueError(f'Gyro axle blocked {finish}')
            approach = World([(k, i, n, c, m if k in body else shiftm(m, shift))
                              for k,i,n,c,m in rows])
            sweep = approach.path(group+[121], body, [0,1,0], reach=200)
            if sweep[0] > TOL:
                raise ValueError(f'Gyro entrance blocked {sweep}')


def test_power(pictures, np):
    """Check every removal and refit as one intact group. Keeping all
    optional equipment fitted also covers subsets of these components."""
    from insert import World
    from vox import shiftm
    parts = pictures.parts
    power = plan['power']
    brick = power['brick']
    pose = parts[brick][2]
    up = -pose[:3,1]
    seated = shiftm(pose, -90*up)
    equipment = [(k,1,*row) for k,row in parts.items() if k != brick]
    changed = 0
    for version, shell in [(power['default'],'95656'), (power['alternative'],'99143')]:
        world = World(equipment + [(brick,1,version,15,pose), (121,1,shell,71,seated)])
        body = set(parts)
        for key in body - {brick}:
            if world.ov(121,key) >= 150:
                raise ValueError(f'{version} overlaps placement {key}')
        if world.path([121],body-{brick},-up,reach=120,tol=100)[0] <= 100:
            raise ValueError(f'Review the service chapter, {shell} appears accessible in place')
        for frame in frames:
            spec = plan['service'].get(frame.step['id'], {})
            if 'group' not in spec:
                continue
            key = spec['group']
            group = power['groups'][key] + power['attached'].get(key, [])
            travel = np.array(spec['offset'])
            if spec['kind'] == 'detach':
                body.difference_update(group)
            # The same straight sweep traces the reverse motion at reassembly.
            result = world.path(group, body, travel/np.linalg.norm(travel), reach=245, tol=100)
            if result[0] > 100:
                raise ValueError(f'{version}, {frame.step["id"]} obstructed {result}')
            if key == 'ev3':
                lifted = World(equipment + [(121,1,shell,71,shiftm(seated, travel))])
                if lifted.path([121],body,-up,reach=120,tol=100)[0] > 100:
                    raise ValueError(f'{shell} cannot open after lifting the EV3')
            if spec['kind'] == 'refit':
                body.update(group)
            changed += 1
        if body != set(parts):
            raise ValueError('Service steps do not restore all parts')
    print(f'Both power options fit, {changed} removal and refit sweeps, clear after lifting the EV3')


def charger_clearance(points, pose, np):
    """Keep the 20 LDU wide charging groove open for 75 LDU (30 mm)."""
    local = (points.reshape(-1,3)-pose[:3,3]) @ pose[:3,:3] - plan['power']['approach']
    local[:,2] -= np.clip(local[:,2], -75, 0)
    return np.min(np.linalg.norm(local, axis=1))-10


def test_cables(pictures, np, floor):
    from insert import World, TOL
    import open3d as o3
    from scipy.spatial import cKDTree
    from wiring import cable

    scene = o3.t.geometry.RaycastingScene()
    parts = pictures.parts

    def add(triangles, target=scene):
        v = triangles.reshape(-1,3).astype(np.float32)
        target.add_triangles(v, np.arange(len(v), dtype=np.uint32).reshape(-1,3))

    def clearance(points, target=scene):
        pts = points.reshape(-1,3).astype(np.float32)
        return target.compute_distance(pts, nthreads=1).numpy().min()

    brick_pose = parts[plan['power']['brick']][2]
    # Check the entire charging path against the nearest triangles on
    # every other component, then against all leads and EV3 plugs.
    for key in parts:
        if key != plan['power']['brick']:
            add(pictures.triangles(key))
    approach = np.repeat([plan['power']['approach']], 76, axis=0)
    approach[:,2] -= np.arange(76)
    gap = clearance(approach @ brick_pose[:3,:3].T + brick_pose[:3,3])-10
    # The 64179 surface is tangent to the nominal groove.
    if gap < -1e-4:
        raise ValueError(f'Charger access blocked ({gap:.1f} LDU)')
    print(f'Charging groove has {gap*.4:.1f} mm to nearest external part')
    add(pictures.triangles(plan['power']['brick']))
    pack, _ = pictures.draw.coloured(plan['power']['alternative']+'.dat')
    add(pictures.g.placed(pack, parts[23][2]))
    body = [(k, 1, *parts[k]) for k in parts]
    paths = {}
    for name, route in plan['routes'].items():
        device, brick, path, rings = cable(route)
        plug, _ = pictures.draw.coloured('933c01.dat')
        for mesh in [rings, pictures.g.placed(plug,device), pictures.g.placed(plug,brick)]:
            if charger_clearance(mesh,brick_pose,np) <= 0:
                raise ValueError(f'{name} blocks charging')
        delta = np.diff(path, axis=0)
        lengths = np.linalg.norm(delta, axis=1)
        turns = np.linalg.norm(np.diff(delta/lengths[:,None], axis=0), axis=1)
        radius = (np.linalg.norm(path[2:]-path[:-2], axis=1)/(2*np.maximum(turns,1e-8))).min()
        # Each plug extends from z=-19 at its tip to z=14 at the cable exit.
        cm = (lengths.sum()+66)/25
        gap = min(clearance(rings), floor(rings))
        print(f'{name} uses about {cm:.1f} cm, closest surface {gap*.4:.1f} mm, '
              f'tightest bend radius {radius*.4:.1f} mm')
        if cm > route['cm'] or radius < 16 or gap < .5:
            raise ValueError(f'Check {name} cable length, bend or clearance')
        for other, tree in paths.items():
            if plan['routes'][other]['port'] == route['port']:
                continue  # Touch and left colour use the same lead.
            if tree.query(path)[0].min() < 16:
                raise ValueError(f'Check separation of {name} and {other}')
        paths[name] = cKDTree(path)
        for host, pose in ((route['part'], device), (23, brick)):
            world = World(body+[(121, 1, '933c01', 47, pose)])
            # The gyro and medium motor receive their plugs on the bench.
            release = scene
            if host in (113,12):
                old = next(f.before for f in frames if f.step['id'] in ('gyro-plug','tool-plug')
                           and host in f.before)
                others = set(old)-{host}
                release = o3.t.geometry.RaycastingScene()
                for k in old:
                    add(pictures.triangles(k), release)
            else:
                others = parts.keys()-{host}
            # With infrared fitted, feed the left plug in sideways just above
            # the socket. The inset isolates each host to illustrate the key.
            if host == 72:
                loose = pose.copy()
                loose[:3,3] += 35 * pose[:3,2]
                side = World(body + [(121, 1, '933c01', 47, loose)])
                for z in range(79):
                    if any(side.ov(121, k, np.array([0, 0, z])) > TOL for k in others):
                        raise ValueError(f'Left plug side entry blocked at {z}')
            reach = 38 if host == 72 else plan['cableOffset']
            result = world.path([121], others, pose[:3, 2], reach=reach)
            if result[0] > TOL or any(world.ov(121, k)>TOL for k in others):
                raise ValueError(f'{name} plug approach at {host}: {result}')
            # Probe the space just outside the socket above the offset catch.
            latch = np.array([[5, y, 16, 1] for y in range(16,32)])
            access = clearance((latch @ pose.T)[:,:3], release)
            if access < 1:
                raise ValueError(f'Check latch release at {host} ({access:.1f} LDU)')


def mechanics():
    sys.path.insert(0, str(ROOT/'tools/routine-check'))
    import numpy as np
    import geometry
    import pictures
    geometry.init(str(pictures.g.lib.zip.filename))
    floor = supports(pictures, np)
    test_power(pictures, np)
    test_cables(pictures, np, floor)
    test_pulls(pictures.parts, np)
    test_motion(pictures, np)


def routine(folder):
    """Present the LDraw placements to the checker in student build order."""
    dest = folder/'models/enterprise/model.ldr'
    dest.parent.mkdir(parents=True)
    # The checker reports unused pictures by scanning the entire picture
    # folder. Include every Enterprise plate, leaving out unrelated trays.
    plates = folder/'cad'
    plates.mkdir()
    for source in (LESSONS/'cad').glob('enterprise-*.png'):
        copyfile(source, plates/source.name)
    order, text, sequence = [], [], []
    details = plate_index()['details']
    for n, frame in enumerate(frames,1):
        step = frame.step
        if n>1:
            text.append('0 STEP')
        tray = Counter()
        for key in step['refs']:
            line = lines[key]
            text.append(line)
            order.append(key)
            fields = line.split()
            tray[fields[-1][:-4]+'-'+fields[1]] += 1
        pictures = [str(plates/f'enterprise-{n}.png')]
        for i in range(1,len(details.get(str(n),()))):
            pictures.append(str(plates/f'enterprise-{n}-d{i}.png'))
        entry = dict(text=step['text'],parts=tray,pictures=pictures)
        if 'optional' in step:
            entry['optional'] = step['optional']
        sequence.append(entry)
    dest.write_text('\n'.join(text)+'\n')
    reader = folder/'reader.json'
    reader.write_text(json.dumps({**plan['reader'],'steps':sequence}))
    # Translate only the two documented red-pin/blue-axle pairs from the
    # LXF order in model.ldr to the placement order of the student's build.
    specials = json.loads((HERE/'joint-exceptions.json').read_text())
    for record in specials:
        ids = [plan['cover']['refs'][n-1] for n in record['placements']]
        if ids not in ([55,56], [57,58]):
            raise ValueError('Check the documented stop-bush pair')
        record['placements'] = [order.index(key)+1 for key in ids]
    (folder/'joint-exceptions.json').write_text(json.dumps(specials))
    subprocess.run([sys.executable, *(['-O'] if sys.flags.optimize else []),
                    str(ROOT/'tools/routine-check/routine.py'), str(dest), str(reader),
                    '--library', str(ROOT/'ldraw/used-parts.zip'), '--sets','45544+31313'], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--routine', action='store_true', help='Also run the whole-guide routine checker')
    args = parser.parse_args()
    mechanics()
    if args.routine:
        with TemporaryDirectory() as temp:
            routine(Path(temp))
