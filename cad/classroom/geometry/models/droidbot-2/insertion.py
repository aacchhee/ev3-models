"""Check pin collars and insertion paths of the large preassembled units."""
import sys
from pathlib import Path

import numpy as np

from generate import FRAMES, PLAN, ROOT, ROWS
import assembly
import pull

sys.path.insert(0, str(ROOT / 'tools/routine-check'))
import geometry
from insert import World, TOL


def part(key, lift=0):
    fields = ROWS[key].split()
    path, matrix = assembly.reference(fields)
    matrix[1, 3] -= lift
    return key, 1, Path(path).stem, int(fields[1]), matrix


def sweep(world, step, moving, fixed, direction, reach=350):
    result = world.path(moving, set(fixed) - set(moving), direction, reach=reach)
    print(step, result, flush=True)
    if result[0] > TOL:
        raise ValueError(f'Blocked insertion in {step}: {result}')


def sonar_path(world, moving, installed, step):
    """The motor leaves room for exactly the last stud of a horizontal slide."""
    approach = PLAN['drawings']['line-up-sonar']
    (group, final), = step['pull']
    if set(group) != moving or group != approach['unit'] or final != [20, 0, 0]:
        raise ValueError('Check the ultrasonic bracket and both sets of pins')
    if approach['offset'] != [20, 125, 0]:
        raise ValueError('The approach must stay one stud in front of the sockets')
    # Sample both legs to their exact endpoints. Extend the lift below the
    # machine to include picking up the loose, wired unit.
    for label, path in [
        ('line-up-sonar', ((20, y, 0) for y in range(300, 0, -1))),
        ('mount-sonar', ((x, 0, 0) for x in range(20, -1, -1))),
    ]:
        worst = (0, None, None, None)
        for delta in path:
            vector = np.asarray(delta)
            for a in moving:
                for b in installed:
                    overlap = world.ov(a, b, vector)
                    if overlap and overlap - world.rest(a, b) > worst[0]:
                        worst = (overlap - world.rest(a, b), a, b, delta)
        print(label, worst, flush=True)
        if worst[0] > TOL:
            raise ValueError(f'Blocked insertion in {label}: {worst}')


def check_collars(frames):
    """A pin collar cannot travel through the beam to reach its final face."""
    checked = 0
    for frame in frames:
        moves = {k: np.asarray(offset) for group, offset in frame.pull for k in group}
        if not moves:
            continue
        keys = list(frame.before) + list(moves)
        rows = []
        for key in keys:
            _, _, design, colour, matrix = part(key)
            rows.append([design, colour, matrix[:3, 3], matrix[:3, :3]])
        for pin, hole, axis, _, ends in pull.joints(assembly.lib, rows):
            # The local origin on these pins is the central stop.
            if rows[pin][0] not in ('6562', '3749', '43093', '6558', '2780'):
                continue
            relative = moves.get(keys[pin], 0) - moves.get(keys[hole], 0)
            if not np.any(relative):
                continue
            offset = relative @ axis
            a, b = sorted((end - rows[pin][2]) @ axis for end in ends)
            if (a > -1 and offset > 0) or (b < 1 and offset < 0):
                raise ValueError(f"{frame.step['id']}: pin {keys[pin]} enters {keys[hole]} from the wrong side")
            checked += 1
    return checked


def check_removal(world):
    """Sweep the service drawings from the complete build, using each actual pull."""
    remaining = set(ROWS)
    for frame in FRAMES:
        step = frame.step
        drawing = PLAN['drawings'].get(step['id'], {})
        if 'off' not in drawing:
            continue
        group, delta = drawing['off']
        if not set(group) <= remaining or set(frame.before) != remaining:
            raise ValueError('Check brace order and visible supports')
        direction = np.sign(delta)
        if np.count_nonzero(direction) != 1:
            raise ValueError('The braces and brick slide straight off their pins')
        sweep(world, step['id'], group, remaining, direction, max(map(abs, delta)))
        remaining.difference_update(group)
    if 73 in remaining:
        raise ValueError('Lift the EV3 clear of its rear pins before opening the lid')


def check():
    print(check_collars(FRAMES), 'moving pin contacts checked', flush=True)
    geometry.init(str(ROOT / 'ldraw/used-parts.zip'))
    world = World([part(k) for k in ROWS])
    installed = set()
    for step in PLAN['steps']:
        name = step['id']
        unit = set(step.get('join', []))
        if name in ('lower-brick', 'clip-brick', 'mount-tail', 'mount-sills', 'mount-front'):
            direction = step['pull'][0][1]
            sweep(world, name, unit, installed, [int(x > 0) - int(x < 0) for x in direction])
        if name in ('lock-sensors', 'slide-sensors', 'rear-axles', 'attach-blocks'):
            delta = step['pull'][0][1]
            direction = [int(x > 0) - int(x < 0) for x in delta]
            sweep(world, name, unit or step['refs'], step['only'], direction)
        if name == 'mount-sonar':
            sonar_path(world, unit, installed, step)
        if name == 'upper-bearings':
            # A level rail moves over the pin tips from outside, then down.
            approach = PLAN['drawings']['lower-bearings']
            lift = -approach['raised'][1]
            for side in (1, -1):
                group = {k for k in unit if (part(k)[4][2, 3]+100)*side > 0}
                if side == 1 and group != set(approach['unit']):
                    raise ValueError('Check the illustrated rail against its subassembly')
                raised = World([part(k, lift if k in group else 0) for k in ROWS])
                sweep(raised, 'lower-bearings', group, installed, [0, 0, side])
                sweep(world, name, group, installed, [0, -1, 0], lift)
                installed.update(group)
        if 'only' not in step:
            installed.update(step['refs'])
            installed.update(unit)
    if installed != set(ROWS):
        raise ValueError('Incomplete assembly')
    check_removal(world)


if __name__ == '__main__':
    check()
