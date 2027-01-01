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

def lead_views(image, wiring, key):
    # Keep each new lead counted once, after the plug details.
    full = append_wiring(image, wiring, parts, [key])
    box = full.crop((0, 0, 356, 94))
    box = box.resize((534, 141), Image.Resampling.LANCZOS)
    return v.stack(full.crop((0, 94, full.width, full.height)), box)

def removal(ids, moves, eye):
    old = [parts[k] for k in parts if k not in ids and all(k not in group for group, _ in moves)]
    free = [(*parts[k], np.array(delta)) for group, delta in moves for k in group]
    arrows = []
    for group, delta in moves:
        centre = parts[group[0]][2][:3,3]
        # The loose pieces move towards the builder. Keep the removal
        # arrows in front, on the projection of each actual travel line.
        front = v.draw.camera(eye)[2] * 600
        if delta[1]:
            # The braces are already pulled sideways in the first view.
            start = centre + front + [delta[0], 0, 0]
            arrows.append((start + [0, -9, 0], start + [0, delta[1]*.64, 0]))
        else:
            arrows.append((centre + front, centre + front + delta))
    return v.trim(v.draw.step(tmp/'service.png', None, old, free, eye, arrows=arrows,
                              boxparts=[], W=1450, H=1200))

def draw(n, frame):
    step = frame.step
    name = step['id']
    if name in ("rail-ends", "rail-lock"):
        # Join one loose rail, then lock it before turning to the opposite side.
        side = -1 if name == "rail-ends" else 1
        rail = step_plan.Frame(step, frame.before, frame.pull[:1], frame.assembled)
        lock = step_plan.Frame(dict(step, join=[], eye=[side*.6, 1, .5]),
                               frame.before + step["join"], frame.pull[1:], frame.assembled)
        panels = []
        for phase in (rail, lock):
            view = v.view(phase, parts, {})
            if view[-1]:
                missing.append((n, view[-1]))
            panels.append(v.draw_step(tmp/f'{n}.png', plan, parts, phase, {}, view, False))
        return v.stack(*panels)
    if name == 'release':
        sideways = removal([], [([199],[-24,0,0]),([202],[24,0,0])], [.3,-.54,1])
        raised = removal([], [([199],[-24,-170,0]),([202],[24,-170,0])], [.3,-.54,1])
        return v.stack(sideways, raised)
    if name == 'lift':
        view = removal([199,202], [([198,200,203],[0,-197,0])], [-.8,-.45,1])
        return v.beside(view, power_panel(tmp/'battery.png', np.eye(4), opening=True))
    settings = plan['drawing'].get(name, {})
    if name in ("front-posts", "post-caps"):
        # Only the hollow 1L bush, at local x = -20, receives the axle.
        # See check_fit.py. Find its socket with a separate bush, then
        # draw the complete combined part at the identical translation.
        seats = dict(parts)
        ids = frame.before + [i for group, _ in frame.pull for i in group]
        for i in ids:
            part, colour, m = parts[i]
            if part == "32054":
                axis = m.copy()
                axis[:3, 3] -= 20*m[:3, 0]
                axis[:3, :3] = m[:3, [1, 2, 0]]
                seats[i] = ("3713", colour, axis)
        old, new, *data = v.view(frame, seats, settings)
        scene = ([parts[i] for i in ids[:len(old)]],
                 [(*parts[i], row[-1]) for i, row in zip(ids[len(old):], new)], *data)
    else:
        scene = v.view(frame, parts, settings)
    if scene[-1]:
        missing.append((n, scene[-1]))
    if name in ("pinion", "gear-stack", "first-wheel", "second-wheel"):
        settings = dict(settings)
        pair = v.orientation(settings.pop("orientation"), parts)
    if name == "roller":
        # Show the entry face before fitting the short axle below the long one.
        rail = step_plan.Frame(step, frame.before, frame.pull[:3], frame.assembled)
        upper = v.view(rail, parts, settings)
        lower = step_plan.Frame(dict(step, eye=[.75, .35, -.52]),
                                [20, 25, 27], frame.pull[3:], frame.assembled)
        wheel = v.view(lower, parts, {})
        if upper[-1] or wheel[-1]:
            missing.append((n, upper[-1] + wheel[-1]))
        # The split cross block has two outer mouths on the same axis.
        from collections import namedtuple
        Mouth = namedtuple("Mouth", "centre arm")
        entry = np.array([-100.,0.,-280.])
        if not any(np.allclose(p,entry) for p,_,_ in upper[2]):
            upper[2].append((entry, np.array([-1.,0.,0.]),
                             Mouth(tuple(entry), (0.,1.,0.))))
        top = v.draw_step(tmp/'rail.png', plan, parts, rail, {}, upper, False)
        bottom = v.draw_step(tmp/'roller.png', plan, parts, lower, {}, wheel, False)
        detail = v.framed(v.section(settings["section"], parts))
        seated = v.framed(v.section(dict(axle=26, parts=[20,28], eye=[0,0,1],
                                           size=[560,377], scale=6), parts))
        return v.stack(top, detail, v.beside(bottom,seated))
    if name in ("red-rails", "roller-shaft", "tail-lock"):
        # Keep the insertion views large enough to count holes on narrow screens.
        panels = []
        for eye in scene[4]:
            single = (*scene[:4], [eye], scene[-1])
            panels.append(v.draw_step(tmp/f'{n}.png', plan, parts, frame, {}, single, False))
        detail = v.framed(v.section(settings["section"], parts))
        return v.stack(panels[0], *(v.framed(a) for a in panels[1:]), detail)
    wiring = plan
    if name in ('middle-lead', 'brick', 'side-pins', 'braces'):
        route = dict(plan['routes']['A'], loose=True,
                     points=plan['drawing']['middle-lead']['loosePoints'])
        wiring = dict(plan, routes={'A':route})
    im = v.draw_step(tmp/f'{n}.png', wiring, parts, frame, settings, scene, False)
    if name == 'bends':
        checks = [v.section(dict(axle=pin, parts=[beam], eye=[0,0,1],
                                 size=[320,400], scale=5), parts)
                  for pin,beam in ((97,70), (95,47))]
        return v.beside(im, v.framed(v.beside(*checks)))
    if name in ('pinion', 'gear-stack', 'first-wheel', 'second-wheel'):
        if name == 'pinion':
            # Keep the axle and motor nose large enough to see the teeth.
            panels = [pair.crop((x,0,x+510,744)) for x in (0,pair.width//2)]
            pair = Image.new("RGB", (1040,744), "white")
            for i, panel in enumerate(panels):
                pair.paste(panel,(530*i,0))
        im = v.stack(im, pair)
    if name == 'brick':
        im = v.beside(v.stack(power_panel(tmp/'pack.png', np.eye(4)),
                              power_panel(tmp/'aa.png', np.eye(4), aa=True)), im)
    if name == 'middle-lead':
        im = lead_views(im, wiring, 'A')
    elif name == 'lead-a':
        incoming = dict(plan, routes={'A':dict(plan['routes']['A'],ends=[1])})
        im = append_wiring(im, incoming, parts, ['A'], [])
    elif name.startswith('lead-'):
        im = lead_views(im, plan, step['routes'][-1])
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
    lines = ['# HOMI3 · Home Set 31313', '', '228 pieces and four leads. Colours follow the model.',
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
