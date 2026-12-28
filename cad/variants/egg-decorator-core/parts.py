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
import step_plan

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
    """Validate the split motor and the two separately built assemblies before drawing."""
    import numpy as np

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
    for frame in frames:
        step = frame.step
        if 'detail' in step:
            shaft, = step['refs']
            if shaft not in step['detail']['parts']:
                raise ValueError(f"Missing shaft in {step['id']}")
        if step['id'] in ('battery', 'brick-pegs', 'brick-brackets', 'brick-link'):
            if not set(frame.before).issubset(range(1, 10)):
                raise ValueError('Assemble the EV3 separately before joining it')
        if step['id'] == 'brick-seat' and set(step['join']) != set(range(1, 10)):
            raise ValueError('Attach the complete EV3 with both brackets')
