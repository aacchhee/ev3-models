"""Replay Discovery's pulls, cable routes and inventory against the fitted CAD."""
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
        # The knob wheel is held in position before the first part of
        # the axle stroke. Hold the axle flush while placing the bushes.
        stage = plan['shaftStages'].get(step['id'], {})
        offset = stage.get('end', stage.get('held'))
        if 'push' in stage:
            old.remove(51)
            cases.append((number, [51], old, np.array(stage['push']), None))
        for group, shift in frame.pull:
            if np.linalg.norm(shift) and step['id'] not in ('wheels', 'other-wheel', 'caster'):
                delta = np.array(shift) - np.array(stage.get('end', [0, 0, 0]))
                cases.append((number, group, old.copy(), delta, offset))
            old.extend(group)
        if 'only' not in step:
            mounted.extend(step['refs']+step.get('join', []))
    total = 0
    for version in ('95646c01', '95646'):
        world = World([(key, 1, version if key == 75 else name, colour, pose)
                       for key, (name, colour, pose) in parts.items()])
        for n, group, old, shift, offset in cases:
            if version == '95646' and 75 not in group:
                old = [j for j in old if j == 75]
            if not old:
                continue
            travel = np.linalg.norm(shift)
            scene = world
            if offset is not None:
                from vox import shiftm
                scene = World([(key, 1, name, colour, shiftm(pose, np.array(offset)) if key == 51 else pose)
                               for key, (name, colour, pose) in parts.items() if key in old + group])
            volume, part, obstruction, at = scene.path(group, old, shift/travel, reach=travel)
            if volume > TOL:
                raise ValueError(f'Step {n}, placement {part} hits {obstruction} at {at} LDU with {version}')
            total += 1
    print(f'{total} insertion sweeps, including joined units and both battery covers')


def curve(points, np):
    """Same Catmull–Rom spline as draw.tube, sampled four times as often."""
    q = np.array(points)
    e = np.vstack([2*q[0]-q[1],q,2*q[-1]-q[-2]])
    a,b,c,d = (x[:,None,:] for x in (e[:-3],e[1:-2],e[2:-1],e[3:]))
    t = np.linspace(0,1,96,endpoint=False)[None,:,None]
    path = .5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (-a+3*b-3*c+d)*t*t*t)
    return np.vstack([path.reshape(-1,3),q[-1]])


def check_route(name, scene, np):
    route = plan['routes'][name]
    path = curve(route['points'], np)
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    if length[-1]*.04 > route['cm']:
        raise ValueError(f'{name} cable exceeds {route["cm"]} cm')
    radius = np.where((length<24)|(length>length[-1]-24), 8., 3.6)
    distances = scene.compute_distance(path.astype(np.float32),nthreads=1).numpy()-radius
    if distances.min()<0:
        raise ValueError(f'{name} intersects model near {path[distances.argmin()]}')
    print(f'{name} to {route["port"]}: {length[-1]*.04:.1f} of {route["cm"]} cm')
    return path, radius


def test_cables(pictures, np):
    import open3d as o3
    from scipy.spatial.distance import cdist

    def scene_for(placements):
        scene = o3.t.geometry.RaycastingScene()
        for key, offset in placements.items():
            surfaces = [pictures.triangles(key)]
            if key == 75:
                pack, _ = pictures.draw.coloured('95646c01.dat')
                surfaces.append(pictures.g.placed(pack, pictures.parts[key][2]))
            for surface in surfaces:
                v = (surface.reshape((-1,3))+offset).astype(np.float32)
                scene.add_triangles(v,np.arange(len(v),dtype=np.uint32).reshape(-1,3))
        return scene

    paths = {}
    scene = scene_for(dict.fromkeys(pictures.parts, 0))
    for name in sum(plan['trays'].values(), []):
        path, r = check_route(name, scene, np)
        for key, (other,radius) in paths.items():
            if plan['routes'][name]['port'] == plan['routes'][key]['port']:
                continue
            gap = cdist(path, other)-r[:,None]-radius[None,:]
            if gap.min()<0:
                raise ValueError(f'Cables {name} and {key} intersect')
        paths[name] = path,r

    # Check the loose plugs before mounting, including the exact offsets
    # of the motor and sensor units in their insertion drawings.
    staged = set(plan['routes']) - paths.keys()
    for frame in frames:
        for name in frame.step.get('routes', []):
            if name not in staged:
                continue
            offsets = dict.fromkeys(frame.before, 0)
            offsets.update({k:v for group,v in frame.pull for k in group})
            check_route(name, scene_for(offsets), np)
            staged.remove(name)
    if staged:
        raise ValueError(f'Unused leads: {sorted(staged)}')


def test_gears(pictures):
    """One period of the four-knob mesh on perpendicular shafts."""
    from insert import TOL
    from vox import count
    parts = pictures.parts
    worst = 0
    for angle in range(0,91,3):
        rotated = []
        for key, axis in ((39,'z'),(54,'x')):
            name, _, pose = parts[key]
            turn = pictures.g.rotation(angle, axis, pose[:3,3])
            wheel = name, turn@pose
            rotated.append(wheel)
            for other in (31,32,33,34,35,37,40,41,42,43,44,45,46,47,48,49,69,148,149,151,152,153,154):
                part,_,matrix = parts[other]
                if count(*wheel,part,matrix)[0]>TOL:
                    raise ValueError(f'Gear {key} hits placement {other} at {angle} degrees')
        worst = max(worst, count(*rotated[0],*rotated[1])[0])
    if worst > TOL:
        raise ValueError(f'Check knob wheel phasing ({worst} LDU³)')
    print(f'Gear mesh through 90 degrees, maximum sampled overlap {worst} LDU³')


def mechanics():
    sys.path.insert(0, str(ROOT/'tools/routine-check'))
    import numpy as np
    import geometry
    import pictures
    geometry.init(str(pictures.g.lib.zip.filename))
    test_pulls(pictures.parts, np)
    test_gears(pictures)
    test_cables(pictures, np)


def routine(folder):
    """Flatten to manufactured pieces for the one-row-per-piece checker.
    Rotor placement remains separate in the assembly and in the sweep."""
    dest = folder/'models/discovery/model.ldr'
    dest.parent.mkdir(parents=True)
    # The checker reports unused pictures by scanning the entire picture
    # folder. Include every Discovery plate, leaving out unrelated trays.
    plates = folder/'cad'
    plates.mkdir()
    for source in (LESSONS/'cad').glob('discovery-*.png'):
        copyfile(source, plates/source.name)
    order, text, sequence = [], [], []
    details = plate_index()['details']
    for n, frame in enumerate(frames,1):
        step = frame.step
        if n>1:
            text.append('0 STEP')
        tray = Counter()
        for key in step['refs']:
            if key==36:
                continue
            line = lines[key].replace('99535c01.dat','99455.dat')
            text.append(line)
            order.append(key)
            fields = line.split()
            tray[fields[-1][:-4]+'-'+fields[1]] += 1
        pictures = [str(plates/f'discovery-{n}.png')]
        for i in range(1,len(details.get(str(n),()))):
            pictures.append(str(plates/f'discovery-{n}-d{i}.png'))
        sequence.append(dict(text=step['text'],parts=tray,pictures=pictures))
    dest.write_text('\n'.join(text)+'\n')
    reader = folder/'reader.json'
    reader.write_text(json.dumps({**plan['reader'],'steps':sequence}))
    # Translate only the two documented red-pin/blue-axle pairs from the
    # LXF order in model.ldr to the placement order of the student's build.
    specials = json.loads((HERE/'joint-exceptions.json').read_text())
    for record in specials:
        ids = [plan['cover']['refs'][n-1] for n in record['placements']]
        if ids not in ([104,105], [121,122]):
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
