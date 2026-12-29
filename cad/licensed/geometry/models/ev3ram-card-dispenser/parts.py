"""Read the editable placements, single step plan and counted cable assemblies."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / p) for p in ('cad/variants', 'cad', 'tools/hole-marks', 'tools')]
import assembly
import step_plan


def placement(line):
    fields = line.split()
    design, matrix = assembly.reference(fields)
    return design[:-4], int(fields[1]), matrix


plan, rows, frames = step_plan.load(HERE)
parts = {key: placement(line) for key, line in rows.items()}


def tray(ids):
    return [parts[i][:2] for i in ids]


def reader():
    doc = step_plan.reader(plan, rows)
    for number, (s, row) in enumerate(zip(plan['steps'], doc['steps'], strict=True), 1):
        key = s['id']
        # Current mould number of the 2L pin joiner in the Home Set.
        row['parts'] = row['parts'].replace('75535-71:', '62462-71:')
        if key.startswith('plug'):
            route = plan['routes'][s['routes'][0]]
            row['parts'] = {25: '11145-0:1', 35: '11146-0:1', 50: '11147-0:1'}[route['cm']]
        if 'detail' in s or key.startswith(('connect','plug')):
            row['detail'] = 1
    return doc


def check_assembly():
    if len(parts) != 312 or set(parts) != set(range(1,314)) - {270}:
        raise ValueError('Check the physical inventory')
    if parts[269][0] != '4519' or parts[272][0] != '2780':
        raise ValueError('Check the colour sensor mount')
    if any(i != 61 and d == '2780' and abs(t[0,3]+230)<1 and abs(t[2,3]-10)<1
           and -200 < t[1,3] < -70 for i,(d,c,t) in parts.items()):
        raise ValueError('Remove the pin in the centre bore')
    if any(len(s['refs']) > 4 for s in plan['steps']):
        raise ValueError('Split the step')


def routine():
    """Export the rigid step trays and the linked artwork for routine-check."""
    import json
    from collections import Counter
    folder = ROOT / 'robots' / HERE.name / 'guide'
    doc = json.loads((folder / 'model.json').read_text(encoding='utf8'))
    if doc != reader():
        raise ValueError('Regenerate model.json')
    leads = Counter()
    for i, step in enumerate(doc['steps'], 1):
        rigid = {}
        for entry in step['parts'].split():
            code, n = entry.split(':')
            if code in ('11145-0', '11146-0', '11147-0'):
                leads[code] += int(n)
            else:
                rigid[code] = int(n)
        step['parts'] = rigid
        step['pictures'] = [str(folder/f'{i}.webp')]
        if step.get('detail'):
            step['pictures'].append(str(folder/f'{i}-d.webp'))
    if leads != {'11145-0': 2, '11146-0': 1, '11147-0': 1}:
        raise ValueError('Check the cable inventory')
    return doc


if __name__ == '__main__':
    import json
    check_assembly()
    print(json.dumps(routine(), ensure_ascii=False, indent=2))
