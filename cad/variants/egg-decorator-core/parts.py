"""Read the single identified assembly, using the guide release's shared renderers."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = Path(os.environ.get('EV3_GUIDE_TOOLS', ROOT))
sys.path[:0] = [str(d / loc) for loc in ('cad', 'cad/variants', 'tools/hole-marks', 'tools')
                for d in (TOOLS, ROOT)]
import assembly
import numpy as np
import step_plan


def holes(part, known=assembly.lib.holes):
    """Two LDraw files need help before their cross holes can be marked in the pictures."""
    if part in ('3648.dat', '3648b.dat'):  # The hole of the 24-tooth gear is drawn with plain surfaces.
        return known(part) + [(np.array([0., 0, -10]), np.array([0., 0, 10]))]
    if part == '45590.dat':  # The holes of the rubber block come out 1 module too long.
        return [(start, end * [1, 1, 0] + [0, 0, 10]) for start, end in known(part)]
    return known(part)


assembly.lib.holes = holes


def placement(line):
    fields = line.split()
    design, matrix = assembly.reference(fields)
    return design[:-4], int(fields[1]), matrix

plan, rows, frames = step_plan.load(HERE)
parts = {key: placement(line) for key, line in rows.items()}


def tray(ids):
    """A rotating LDraw hub and its case are supplied as one motor."""
    if (10 in ids) != (11 in ids):
        raise ValueError('Insert the complete sweep motor together')
    return [('95658', 15) if i == 10 else parts[i][:2] for i in ids if i != 11]


def reader():
    from collections import Counter
    doc = step_plan.reader(plan, rows)
    for step, record in zip(plan['steps'], doc['steps'], strict=True):
        counts = Counter(tray(step['refs']))
        record['parts'] = ' '.join(f'{p}-{c}:{n}' for (p, c), n in counts.items())
    return doc


def check_assembly():
    """Validate the split motor, the depth views and the units built apart before drawing."""
    case, hub = parts[10], parts[11]
    if case[:2] != ('99550c01', 15) or hub[:2] != ('99617c01', 4):
        raise ValueError('Check the two components of motor C')
    # The red hub rotates about the case's local X axis. Its cross must
    # match the shaft as well as the 12-tooth pinion.
    expected = case[2] @ assembly.rotation(15, 'x', [0, 0, 0])
    if not np.allclose(hub[2], expected, atol=1e-6):
        raise ValueError('Check the sweep hub centre and half-tooth rotation')
    for key in (34, 33, 32):
        pose = np.linalg.inv(hub[2]) @ parts[key][2]
        if not np.allclose(pose[1:3, 3], 0, atol=1e-5) or not np.allclose(
                pose[:3, :3], np.round(pose[:3, :3]), atol=1e-5):
            raise ValueError(f'Check the alignment of sweep part {key}')
    for step in plan['steps']:
        detail = step.get('detail')
        if detail and (detail['axle'] not in detail['parts'] or detail['axle'] not in step['refs']):
            raise ValueError(f"Missing shaft in {step['id']}")
    brick = [f for f in frames if f.step['id'].startswith(('battery', 'brick-'))]
    if any(not set(f.before) <= {i for g in brick for i in g.step['refs']} for f in brick[:-1]):
        raise ValueError('Assemble the EV3 separately before joining it')
