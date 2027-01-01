"""SamBot's fitted leads, socket details and battery access. See README.md."""
import argparse
from functools import cache
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAD = ROOT / 'cad'
LESSONS = ROOT / 'studio/guides/lessons'
sys.path[:0] = [str(CAD/'variants'), str(CAD/'variants/simple-sugo-standard'), str(CAD),
                str(HERE.parent/'discovery')]
import assembly as g
import draw
import keyed_leads as leads
from native import raster
from labels import save
from ribbon import tail

plan = json.loads((HERE / 'plan.json').read_text(encoding='utf8'))
steps, poses, routes = (plan[key] for key in ('steps', 'poses', 'routes'))
units = plan['units']
draw.raster = raster
draw.PAL.update({25: 'f68719'})
parts = {}
for line in (HERE / 'model.ldr').read_text().splitlines():
    if line.startswith('1 '):
        fields = line.split()
        name, transform = g.reference(fields)
        parts[len(parts)+1] = name[:-4], int(fields[1]), transform


def wires(pose):
    """Each wire is refitted to the moving sockets, including the latch direction."""
    for key, route in routes.items():
        device = pose['sensor'] if route['from'] in units['sensor'] else [0, 0, 0]
        yield key, leads.lead({**route, 'points': pose['points'].get(key, route['points'])},
                              parts, (device, pose['ev3']))


def trim(image):
    return image.crop(ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox())


def render(old, new, eye, size, **kw):
    output = BytesIO()
    output.name = 'sambot.png'
    return trim(draw.step(output, None, old, new, eye, W=size[0], H=size[1], boxparts=[], **kw))


@cache
def cable_pieces(pose):
    return {key: (leads.solid(draw, f'sambot-{pose}-{key}', *lead), routes[key]['colour'], np.eye(4))
            for key, lead in wires(poses[pose])}


def detail(keys, end, eye):
    """Pull a real 933c01 out along its own socket. Cap the short flat tail at its cut."""
    old, new, arrows, labels, area = [], [], [], [], []
    for key in keys:
        route = plan['optional'] if key == 'A' else routes[key]
        body = parts[91 if end else route['from']]
        if not old or not end:
            old.append(body)
        plug = leads.ends(route, parts)[end]
        pos, axis = plug[:3, 3], plug[:3, 2]
        pulled = g.shift(*(axis*62)) @ plug
        start = tail(pulled)
        x, y = pulled[:3, 0], pulled[:3, 1]
        arc = np.linspace(-np.pi/2, np.pi/2, 9)
        edge = (5 + 3*np.cos(arc))[:, None]*x + (3*np.sin(arc))[:, None]*y
        ring = start + np.concatenate((edge, -edge))
        centres = np.stack([start, start + axis*24])
        rings = np.stack([ring, ring + axis*24])
        name = leads.solid(draw, f'sambot-tip-{key}-{end}', centres, rings, [pulled])
        shell, ink = draw.TUBE[name+'.dat']
        cap = np.stack((rings[1], np.roll(rings[1], 1, axis=0), np.repeat(centres[1:], len(ring), axis=0)), axis=1)
        draw.TUBE[name+'.dat'] = np.concatenate((shell, cap)), np.r_[ink, np.full(len(cap), 16)]
        new.append((name, route['colour'], np.eye(4), 0))
        arrows.append((pos + axis*43, pos + axis*10))
        labels.append((key, pos + axis*92, 0, -56, route['colour']))
        area.extend([pos - axis*15, pos + axis*105])
    seen = np.array(area) @ draw.camera(eye).T[:, :2]
    box = (seen.min(0)-26, seen.max(0)+26)
    return render(old, new, eye, (780, 550), arrows=arrows, tags=labels, focus=box)


def plate(n, second=False):
    spec, step = plan['plates'][str(n)], steps[n-1]
    pose = spec['next'] if second else spec['pose']
    eye = spec['second'] if second else step['eye']
    moves = poses[pose]
    old, new, labels = [], [], []
    arrows = list(spec.get('liftArrow' if second else 'arrows', []))
    moving = spec.get('moving')
    for i, (name, colour, base) in parts.items():
        if n >= 70 and i in units['arm']:
            continue
        if i == 91 and n >= 68:
            name = '99141c01' if moving == 'lid' else '95646'
        offset = next((moves[unit] for unit in ('ev3', 'sensor') if i in units[unit]), [0, 0, 0])
        if n == 69 and i in units['arm']:
            offset = step['off'][0][1]
        piece = name, colour, g.shift(*offset) @ base
        if i in units.get(moving, []):
            new.append((*piece, 0))
        else:
            old.append(piece)
    if moving == 'lid':
        base = g.shift(*moves['ev3']) @ parts[91][2] @ g.shift(0, 90, 0)
        new.append(('99143', 71, base @ g.shift(0, spec['lid'], 0), 0))
        for z in (-58, 58):
            arrows.append(g.placed(np.array([[0, 0, z], [0, spec['lid']-46, z]]), base))
    for key, piece in cable_pieces(pose).items():
        if n == 66 and key not in 'BC':
            continue
        if key in spec.get('new', ''):
            new.append((*piece, 0))
            points = routes[key]['points']
            if n == 66:
                labels.append((key, points[2], 0, 0, piece[1]))
                labels.append((key, points[-2], 18 if key == 'B' else -18, 0, piece[1]))
            else:
                labels.append((key, points[4], 0, 0, piece[1]))
                labels.append((key, points[-2], 0, 0, piece[1]))
        else:
            old.append(piece)
    return render(old, new, eye, (1270, 1300), arrows=arrows, tags=labels)


def composite(main, others, numbered=False):
    if not others:
        return main
    height = (main.height - 12*(len(others)-1)) // len(others)
    for item in others:
        item.thumbnail((700, height-22), Image.Resampling.LANCZOS)
    gutter = 56 if numbered else 0
    width = max(item.width for item in others)+22+gutter
    panel = Image.new('RGB', (main.width+18+width, main.height), 'white')
    panel.paste(main)
    for i, item in enumerate(others):
        x, y = main.width+18, i*(height+12)
        panel.paste(item, (x+(width+gutter-item.width)//2, y+(height-item.height)//2))
        ImageDraw.Draw(panel).rounded_rectangle((x, y, x+width-1, y+height-1), 16,
                                                outline=(120, 200, 165), width=4)
        if numbered:
            pen = ImageDraw.Draw(panel)
            pen.ellipse((x+8, y+9, x+60, y+61), fill=(20, 103, 89))
            pen.text((x+34, y+34), str(i+1), anchor="mm", fill="white",
                     font=ImageFont.truetype("DejaVuSans-Bold.ttf", 35))
    return panel


def optional(base):
    """Step 38 is the last opportunity to wire the middle motor."""
    with Image.open(base) as src:
        main = src.convert('RGB')
    route = plan['optional']
    wire = leads.solid(draw, 'sambot-extra-A', *leads.lead(route, parts))
    old = [parts[i] for i in (1, 4, 11, 91)]
    old.extend(cable_pieces('ready')[k] for k in 'BC')
    plate = render(old, [(wire, route['colour'], np.eye(4), 0)], [.47, -.12, -1], (580, 750),
                   tags=[('A', route['points'][4], 0, 0, route['colour'])])
    return composite(main, [detail('A', 0, [.5, -.7, 1]), plate, detail('A', 1, [.24, -.05, -1])])


def reference():
    """Update the grouped CAD references from the changed arm onwards."""
    blocks = (HERE/'model.ldr').read_text().split('\n0 STEP\n')
    stages = json.loads((HERE/'steps.json').read_text(encoding='utf8'))
    n = 0
    for j,(block,step) in enumerate(zip(blocks, stages, strict=True), 1):
        start = n
        n += sum(line.startswith('1 ') for line in block.splitlines())
        if j < 8:
            continue
        prior = [parts[k] for k in range(1, start+1)]
        fresh = [(*parts[k], 0) for k in range(start+1, n+1)]
        picture = render(prior, fresh, step['eye'], (904, 904))
        save(picture, HERE/'steps'/f'sambot-reference-{j:02}.png')
    all_parts = [(*piece, 0) for piece in parts.values()]
    all_parts.extend((*wire, 0) for wire in cable_pieces('ready').values())
    save(render([], all_parts, [-.8,-.52,1], (1170, 1170)), HERE/'sambot-reference.png')


def approach(n):
    """Show the approach before the sideways move, or the first pair of studs."""
    if n == 43:
        base = parts[97]
        ends = [([x, -66, 180], [x, -14, 180]) for x in (-150, -130)]
        return render([base], [(*parts[98], [0,-56,0])], [.64,-.47,-1], (850,800),
                      arrows=ends, focus='new')
    side = 1 if n == 4 else -1
    first = 11 if n == 4 else 4
    fixed = [parts[k] for k in range(first, first+4)]
    frame = parts[first+4]
    arrows = [([side*x, -200, -80], [side*x,-200,0]) for x in (60,180)]
    return render(fixed, [(*frame, [20*side,0,-80])], [side*.85,-.95,-.52],
                  (820,1030), arrows=arrows)


def installed_a():
    route = plan['optional']
    wire = leads.solid(draw, 'sambot-fitted-A', *leads.lead(route, parts))
    context = [parts[i] for i in (1, 4, 11, 91)]
    context.extend(cable_pieces('ready')[key] for key in 'BC')
    return render(context, [(wire, route['colour'], np.eye(4), 0)], [.47, -.12, -1],
                  (850, 820), tags=[('A', route['points'][4], 0, 0, route['colour'])])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, default=LESSONS/'cad-tracked')
    cli.add_argument('--only', type=int, nargs='+', default=range(66, len(steps)+1))
    cli.add_argument('--arm', type=Path, help='add the optional A inset to the plain step 38 PNG')
    cli.add_argument('--references', action='store_true')
    args = cli.parse_args()
    if args.arm:
        return save(optional(args.arm), args.output/'sambot-step-38.png')
    if args.references:
        return reference()
    for n in args.only:
        if n in (4, 7, 43):
            name = f'sambot-step-{n:02}.png'
            with Image.open(HERE/'steps'/name) as plate_src:
                base = plate_src.convert('RGB')
            inset = approach(n)
            save(composite(base, [inset]), args.output/name)
            continue
        spec = plan['plates'][str(n)]
        image = plate(n)
        panels = [detail(*d) for d in spec.get('details', [])]
        if n == 66:
            panels.append(installed_a())
        if 'second' in spec:
            panels.append(plate(n, True))
        save(composite(image, panels, numbered=n == 66), args.output / f'sambot-step-{n:02}.png')
        print('SamBot', n, len(panels), 'additional views', flush=True)


if __name__ == '__main__':
    main()
