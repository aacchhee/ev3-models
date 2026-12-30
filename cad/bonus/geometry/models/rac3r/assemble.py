"""Resolve stable part IDs and named views for the 31313 drawing tools."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[3])]
from step_plan import part_rows, resolve

plan = json.loads((HERE / 'plan.json').read_text(encoding='utf8'))
placements = list(part_rows((HERE / plan['source']).read_text(encoding='utf8').splitlines()))
parts = dict(placements)
if len(parts) != len(placements):
    raise ValueError('Repeated part ID')
resolve(plan, set(parts))
order = [i for step in plan['steps'] for i in step['refs']]
index = {i: n for n, i in enumerate(order, 1)}


def row(i):
    return index[i] if isinstance(i, int) else i


def transform(shift, rotation):
    def move(pos, axes):
        def turn(v, stride):
            return [sum(rotation[3*i+k]*v[k*stride+j] for k in range(3))
                    for i in range(3) for j in range(stride)]
        return [a+b for a, b in zip(shift, turn(pos, 1))], turn(axes, 3)
    return move


SITE, EYE, SHA256 = plan['reader'], plan['eye'], plan['sha256']
settings = plan['settings']
MARKS = settings.get('MARKS', True)
OFF, BARE, ASIDE, EXTRA = (settings.get(key, []) for key in ('OFF', 'BARE', 'ASIDE', 'EXTRA'))
COVER = settings.get('COVER', EYE)
GONE = [(a, b, list(map(row, ids))) for a, b, ids in settings.get('GONE', [])]
PARKED = {row(int(i)): v for i, v in settings.get('PARKED', {}).items()}
PROPS = settings.get('PROPS', {})
LEADS = {key: {k: row(v) if k in ('device', 'brick', 'by') else v for k, v in data.items()}
         for key, data in plan['routes'].items()}
STEPS, FOCUS, DETAILS, SECTIONS, CABLES = [], {}, {}, {}, {}
TURNS, UNSEEN, DETAIL_PARTS, PULL, POSE = {}, {}, {}, {}, {}
ARROWS, CLOSE, ZOOM, LID = {}, {}, {}, {}

for n, step in enumerate(plan['steps'], 1):
    view = plan['views'][step['id']]
    label = f'{n:02}'
    rows = [f'0 !BRICKSTUDIO ID {i}\n{parts[i]}' for i in step['refs']]
    STEPS.append((*view['pages'], [' '.join(t) for t in step['text']], rows,
                  step['eye'] + view.get('up', [])))
    FOCUS[n] = view['focus']
    for key, mapping in [('CABLES', CABLES), ('TURNS', TURNS), ('UNSEEN', UNSEEN),
                         ('DETAIL_PARTS', DETAIL_PARTS), ('DETAILS', DETAILS)]:
        if key in view:
            mapping[n] = view[key]
    if 'SECTIONS' in view:
        SECTIONS[n] = [dict(s, axis=row(s['axis']), show=list(map(row, s['show'])))
                       for s in view['SECTIONS']]
    if step.get('pull'):
        PULL[label] = [(list(map(row, ids)), vec) for ids, vec in step['pull']]
    for key, mapping in [('PULL', PULL), ('ARROWS', ARROWS), ('CLOSE', CLOSE),
                         ('ZOOM', ZOOM), ('LID', LID), ('POSE', POSE)]:
        for suffix, value in view.get(key, {}).items():
            picture = label if suffix == 'main' else label + suffix
            if key == 'PULL':
                value = mapping.get(picture, []) + [(list(map(row, ids)), vec) for ids, vec in value]
            elif key == 'POSE':
                value = [(list(map(row, ids)), transform(shift, matrix)) for ids, shift, matrix in value]
            elif key == 'LID':
                value = [row(value[0]), value[1]]
            mapping[picture] = value


from math import cos, radians, sin

def turned(v, angle, axis):
    # Rotate a position or the rows of a matrix about a world axis.
    v, n = list(v), len(v)//3
    i = ('xyz'.index(axis)+1)%3
    j = (i+1)%3
    c,s = cos(radians(angle)), sin(radians(angle))
    for a,b in zip(range(i*n,i*n+n),range(j*n,j*n+n)):
        v[a],v[b] = c*v[a]-s*v[b], s*v[a]+c*v[b]
    return v


def SWEEP(step):
    """The front wheels steered to both sides, for the check of the cables."""
    if step < 35:
        return []
    moves = []
    for i in map(row, range(102, 112)):
        x = 120 if float(parts[order[i-1]].split()[2]) > 0 else -120
        for angle in (-30, -15, 15, 30):
            moves.append((i, lambda at, m, x=x, angle=angle: (
                [a+b for a, b in zip((x, 0, -70), turned([a-b for a, b in zip(at, (x, 0, -70))], angle, 'y'))],
                turned(m, angle, 'y'))))
    return moves
