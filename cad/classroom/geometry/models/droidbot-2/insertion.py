"""Check the straight insertion paths of the large preassembled units."""
import sys

import numpy as np
from pathlib import Path

from generate import PLAN, ROOT, ROWS
import assembly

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


def check():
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


if __name__ == '__main__':
    check()
