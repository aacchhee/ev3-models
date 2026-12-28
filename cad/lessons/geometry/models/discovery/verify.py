"""Replay Discovery's pulls, cable routes and inventory against the fitted CAD."""
import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

from generate import HERE, ROOT, LESSONS, frames, lines, plan, plate_index


def lesson_tool(name):
    """The lesson guides' own connections.py and pull.py. Those of the shared renderer have the same names."""
    spec = spec_from_file_location('lesson_'+name, ROOT/'cad/lessons/geometry'/(name+'.py'))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_collars(pictures):
    """A collar or stop never passes a hole. Its small overlap can stay below the limit of the sweep."""
    library = lesson_tool('connections').Library(pictures.g.lib.zip.filename)
    stopped = lesson_tool('pull').stopped
    for number, frame in enumerate(pictures.frames, 1):
        ids, shifts, *_ = pictures.stage(frame)
        for pin, hole in stopped(library, [pictures.rows[k] for k in ids], shifts):
            raise ValueError(f'Step {number}, the collar of placement {ids[pin]} cannot pass {ids[hole]}')
    print(f'{len(pictures.frames)} steps, every collar stays on the side its pin comes from')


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
        # The touch sensor goes down behind the front bar, then forward.
        stage = plan['stages'].get(step['id'], {})
        offset = stage.get('end', stage.get('held'))
        waiting = stage.get('parts', [])
        if 'push' in stage:
            old = [k for k in old if k not in waiting]
            cases.append((number, waiting, old, np.array(stage['push']), None, waiting))
        for group, shift in frame.pull:
            if np.linalg.norm(shift) and step['id'] not in ('wheels', 'other-wheel', 'caster'):
                delta = np.array(shift) - np.array(stage.get('end', [0, 0, 0]))
                cases.append((number, group, old.copy(), delta, offset, waiting))
            old.extend(group)
        if 'only' not in step:
            mounted.extend(step['refs']+step.get('join', []))
    # The touch sensor may also be added after the gyro, range and colour sensors.
    late = [k for k in parts if k not in plan['stages']['touch']['parts']]
    cases += [(n, group, late, *way) for n, group, _, *way in cases if 149 in group and len(group) == 6]
    total = 0
    for version in ('95646c01', '95646'):
        world = World([(key, 1, version if key == 75 else name, colour, pose)
                       for key, (name, colour, pose) in parts.items()])
        for n, group, old, shift, offset, waiting in cases:
            if version == '95646' and 75 not in group:
                old = [j for j in old if j == 75]
            if not old:
                continue
            travel = np.linalg.norm(shift)
            scene = world
            if offset is not None:
                from vox import shiftm
                scene = World([(key, 1, name, colour, shiftm(pose, np.array(offset)) if key in waiting else pose)
                               for key, (name, colour, pose) in parts.items() if key in old + group])
            volume, part, obstruction, at = scene.path(group, old, shift/travel, reach=travel)
            if volume > TOL:
                raise ValueError(f'Step {n}, placement {part} hits {obstruction} at {at} LDU with {version}')
            total += 1
    print(f'{total} insertion sweeps, including joined units and both battery covers')


def test_cables(pictures, np):
    """Flat cables with both plugs: length, bends, distance to the parts and to each other."""
    leads, parts, routes = pictures.leads, pictures.parts, plan['routes']

    def scene_for(placements):
        solids = [pictures.triangles(key) + offset for key, offset in placements.items()]
        if 75 in placements:
            pack, _ = pictures.draw.coloured('95646c01.dat')
            solids.append(pictures.g.placed(pack, parts[75][2]) + placements[75])
        return leads.scene(solids)

    fitted = {}
    whole = scene_for(dict.fromkeys(parts, 0))
    for name in sum(plan['trays'].values(), []):
        rings, plugs = leads.check(name, routes[name], parts, whole)
        for other, solids in fitted.items():
            # Two cables for the same port are never in place together.
            if routes[name]['port'] != routes[other]['port'] and leads.gap(leads.scene(solids), rings) <= .5:
                raise ValueError(f'Cables {name} and {other} touch')
        fitted[name] = leads.solids(rings, plugs)

    pictures.discovery_service.check_floor(pictures, fitted)
    pictures.discovery_service.check_wires(pictures, fitted, scene_for)

    # Check the loose plugs before mounting, with the motor and sensor units pulled out as drawn.
    staged = set(routes) - fitted.keys()
    for frame in frames:
        for name in frame.step.get('routes', []):
            if name in staged:
                offsets = dict.fromkeys(frame.before, 0)
                offsets.update({k: np.array(v) for group, v in frame.pull for k in group})
                leads.check(name, routes[name], parts, scene_for(offsets), (offsets[routes[name]['from']], 0))
                staged.remove(name)
    if staged:
        raise ValueError(f'Unused leads: {sorted(staged)}')
    test_touch_path(pictures, np, scene_for, fitted)


def test_touch_path(pictures, np, scene_for, fitted):
    """The plug behind the touch sensor on the way down, then its whole cable on the way forward."""
    leads, parts = pictures.leads, pictures.parts
    frame = next(f for f in frames if f.step['id'] == 'touch')
    unit, rest = plan['stages']['touch']['parts'], np.array(plan['stages']['touch']['end'])
    robot = dict.fromkeys(frame.before, 0)
    samples = lesson_tool('connections').Library(pictures.g.lib.zip.filename).samples(leads.PLUG)
    plug = pictures.g.placed(samples, leads.seated(parts[149])).astype(np.float32)
    body = scene_for(robot)
    height = -frame.pull[0][1][1]
    free = min(body.compute_distance((plug + rest + [0, -h, 0]).astype(np.float32)).numpy().min()
               for h in range(0, height+1, 5)) * .4
    if free <= .5:
        raise ValueError(f'The plug behind the touch sensor comes within {free:.1f} mm of the robot')
    earlier = [leads.scene(fitted[k]) for k in ('B', 'C', 'A')]
    for back in np.linspace(1, 0, 5):
        offset = back * rest
        rings, _ = leads.check(f'touch slide {back:g}', plan['routes']['touchLoose'], parts,
                               scene_for({**robot, **dict.fromkeys(unit, offset)}), (offset, 0))
        if min(leads.gap(view, rings) for view in earlier) <= .5:
            raise ValueError('The touch cable meets an earlier cable')
    print(f'Touch sensor lowered behind the front bar, its plug {free:.1f} mm clear of the robot')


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
    test_collars(pictures)
    test_pulls(pictures.parts, np)
    pictures.discovery_service.check_path(pictures)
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
