"""Adapt the stable part IDs in plan.json to the bonus renderer's ordered placements."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
import step_plan

plan, pieces, frames = step_plan.load(HERE)
index = {ref: n for n, ref in enumerate((r for f in frames for r in f.step['refs']), 1)}
number = {f.step['id']: n for n, f in enumerate(frames, 1)}
step_of = {ref: number[f.step['id']] for f in frames for ref in f.step['refs']}
SITE = plan['reader']
SHA256 = plan['digest']
EYE = plan['cover']['eye']
MARKS = True
STEPS, PULL, FOCUS, DETAILS, SECTIONS = [], {}, {}, {}, {}
ZOOM, CLOSE, ARROWS, CABLES, PARKED = {}, {}, {}, {}, {}
LID_SWING, TAGS, PROPS, PROP_ANCHOR = {}, {}, {}, {}
OFF, BARE, GONE, LID, LEADS = set(), set(), [], {}, {}
EXTRA = [(number[s], titles) for s, titles in plan.get('extra', {}).items()]


def ids(refs):
    return [index[r] for r in refs]


def moves(groups):
    return [(ids(refs), delta) for refs, delta in groups]


def picture(label, view, pull, arrows):
    if pull:
        PULL[label] = moves(pull)
    if arrows:
        ARROWS[label] = arrows
    if view.get('zoom'):
        ZOOM[label] = view['zoom']
    if view.get('close'):
        CLOSE[label] = view['close']


for f in frames:
    step = f.step
    name, refs = step['id'], step['refs']
    n, spec = number[name], plan['drawings'][name]
    words = [' '.join(t) for t in step['text']]
    lines = [f'0 !BRICKSTUDIO ID {r}\n{pieces[r]}' for r in refs]
    page = spec['page']
    STEPS.append((page, page, words, lines, step['eye']))
    if 'only' in step:
        FOCUS[n] = min((step_of[i] for i in step['only']), default=n)
    if spec.get('cables'):
        CABLES[n] = spec['cables']
    if spec.get('off'):
        OFF.add(n)
        BARE.add(n)
    if spec.get('lid'):
        LID[f'{n:02}'] = (index[spec['lid'][0]], spec['lid'][1])
        if spec.get('swing'):
            LID_SWING[f'{n:02}'] = spec['swing']
    if spec.get('outputLabels'):
        fields = pieces[136].split()
        at, matrix = list(map(float, fields[2:5])), list(map(float, fields[5:14]))
        points = [("PC", 58), ("D", 27), ("C", -1), ("B", -29), ("A", -57)]
        TAGS[f'{n:02}'] = [('face-' + letter, [v + matrix[3*k]*x + matrix[3*k+1]*70 + matrix[3*k+2]*141
                                              for k, v in enumerate(at)], -1) for letter, x in points]
    pull = spec.get('move', step.get('pull', []))
    arrows = step.get('arrows', [])
    picture(f'{n:02}', spec, pull, arrows)
    last = sum(len(s[3]) for s in STEPS)
    first = last - len(refs)
    for letter, view in zip('abcdefghijklmnopqrstuvwxyz', spec.get('details', [])):
        pale = [index[i] - 1 for i in view['show']] if 'show' in view else range(
            sum(len(s[3]) for s in STEPS[:FOCUS.get(n, 1)-1]), first)
        DETAILS.setdefault(n, []).append((view['eye'], pale, first, last))
        picture(f'{n:02}{letter}', view, view.get('move', pull), view.get('arrows', arrows))
    for section in spec.get('sections', []):
        SECTIONS.setdefault(n, []).append(dict(section, axis=index[section['axis']], show=ids(section['show'])))
    for ref, vector in spec.get('parked', []):
        PARKED[index[ref]] = n, vector

for start, end, refs in plan.get('gone', []):
    GONE.append((number[start], number[end], ids(refs)))
for port, lead in plan.get('routes', {}).items():
    LEADS[port] = dict(lead, device=index[lead['device']], brick=index[lead['brick']],
                       ways=[(number[name], way) for name, way in lead['ways']])


POSE = {}


def upright(ref):
    """Hold the closed jaws above the drive axle until the retaining pin is in."""
    pose = plan['upright'][str(ref)]
    return lambda at, matrix: (pose[:3], pose[3:])


for label in ('mount-claw', 'claw-bush', 'centre-elbow', 'lock-elbows'):
    refs = [int(r) for r in plan['upright'] if step_of[int(r)] <= number[label]]
    for suffix in ('', 'a') if label == 'mount-claw' else ('',):
        POSE[f'{number[label]:02}{suffix}'] = [(ids([ref]), upright(ref)) for ref in refs]


# The card handles are classroom materials. Keep them out of the LEGO trays.
for ref in (188, 190, 192):
    x, _, z = map(float, pieces[ref].split()[2:5])
    for i, rings in enumerate(plan['handleProfile']):
        prop = f'handle-{ref}-{i}'
        PROPS[prop] = number['cut-handles'], 25, [x, 0, z], [(y, r, 16) for y, r in rings]
        PROP_ANCHOR[prop] = index[ref]
        PULL.setdefault(f'{number["ball"]:02}', []).append(([prop], [0, 0, 0]))
        for step in ('cut-handles' , 'fit-handles'):
            for suffix in ('', 'a'):
                delta = plan['drawings'][step]['handles'][i]
                PULL.setdefault(f'{number[step]:02}{suffix}', []).append(([prop], [0, delta, 0]))
