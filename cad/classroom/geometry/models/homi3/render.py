"""Rebuild the HOMI3 drawings and parts trays from the LDraw model and plan."""
from collections import Counter
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / 'cad'))
from vehicles import generate as v
import step_plan
sys.path.insert(0, str(ROOT / 'cad/vehicles'))
from vehicles.connectors import append_wiring
from battery_views import power_panel

plan, rows, frames = step_plan.load(HERE)
parts = {key: v.placement(row) for key, row in rows.items()}
parts[198] = ('95646c01', *parts[198][1:])
out = ROOT / 'robots/homi3/guide'
out.mkdir(exist_ok=True)
tmp = ROOT / 'build/homi3'
tmp.mkdir(parents=True, exist_ok=True)
reader = step_plan.reader(plan, rows)
meta = Image.Exif()
meta[0x8298] = ('Markus Boege, Team SAPfinity. EV3Lessons.com. Redrawn by Brick Studio, '
                'Andrey Chesnokov. CC BY-NC-SA 4.0. LDraw.org CC BY 2.0 and 4.0.')
def save(im, key):
    im.save(out / (str(key)+'.webp'), quality=92, exif=meta)

def removal(ids, moves, eye):
    old = [parts[k] for k in parts if k not in ids and all(k not in group for group, _ in moves)]
    free = [(*parts[k], np.array(delta)) for group, delta in moves for k in group]
    arrows = []
    for group, delta in moves:
        centre = parts[group[0]][2][:3,3]
        arrows.append((centre + np.multiply(delta,.23), centre + np.multiply(delta,.75)))
    return v.trim(v.draw.step(tmp/'service.png', None, old, free, eye, arrows=arrows,
                              boxparts=[], W=1450, H=1200))

def draw(n, frame):
    step = frame.step
    name = step['id']
    if name == 'release':
        return removal([], [([199],[-154,0,0]),([202],[154,0,0])], [.3,-.54,1])
    if name == 'lift':
        view = removal([199,202], [([198,200,203],[0,-197,0])], [-.8,-.45,1])
        return v.beside(view, power_panel(tmp/'battery.png', np.eye(4), opening=True))
    settings = plan['drawing'].get(name, {})
    scene = v.view(frame, parts, settings)
    if scene[-1]:
        missing.append((n, scene[-1]))
    im = v.draw_step(tmp/f'{n}.png', plan, parts, frame, settings, scene, False)
    if name == 'brick':
        im = v.beside(v.stack(power_panel(tmp/'pack.png', np.eye(4)),
                              power_panel(tmp/'aa.png', np.eye(4), aa=True)), im)
    if name.startswith('lead-'):
        im = append_wiring(im, plan, parts, [step['routes'][-1]])
    if name == 'disconnect':
        local = {**plan, 'routes': {k:dict(r, ends=[1]) for k,r in plan['routes'].items()}}
        im = append_wiring(im, local, parts, step['routes'], [], unplug=True)
    return im

selected = sys.argv[1:]
if not selected or 'meta' in selected:
    (out/'model.json').write_text(json.dumps(reader, ensure_ascii=False, indent=2)+'\n')
    counts = Counter()
    for step in reader['steps']:
        for pair in step['parts'].split():
            item, count = pair.split(':')
            counts[item] += int(count)
            if not (ROOT/'studio/guides/own/parts'/f'{item}.webp').is_file():
                raise ValueError(item)
    lines = ['# HOMI3 · Home Set 31313', '', '226 pieces and four leads. Colours follow the model.',
             '', '| Design | LDraw colour | Count |', '|---|---|---:|']
    lines.extend(f'| {k.split("-")[0]} | {k.split("-")[1]} | {v} |' for k,v in sorted(counts.items()))
    for cm, count in sorted(Counter(r['cm'] for r in plan['routes'].values()).items()):
        lines.append(f'| EV3 lead {cm} cm | black | {count} |')
    (out.parent/'PARTS.md').write_text('\n'.join(lines)+'\n')
missing = []
for n, frame in enumerate(frames, 1):
    if selected and str(n) not in selected and frame.step['id'] not in selected:
        continue
    image = draw(n, frame)
    save(image, n)
    if frame.step['id'] == 'ready':
        save(image, 'cover')
if missing:
    raise ValueError(missing)
