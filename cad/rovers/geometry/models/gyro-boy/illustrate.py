"""Render Gyro Boy from the stable plan using the shared step and socket tools."""
from functools import partial
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(CAD), str(CAD / 'variants'), str(CAD / 'variants/simple-sugo-standard')]
import assembly as g
import draw
from lead_tray import add_leads
from step_plan import load
from generate import select_steps
from finish import trim


def moulded(library, rows):
    """Include integral pin ends of the two cross-block designs."""
    sockets, pins = [], []
    for i, (name, _, centre, matrix) in enumerate(rows):
        rotation = np.reshape(matrix, (3, 3))
        for a, b in library.holes(name + '.dat'):
            sockets.append((i, rotation @ a + centre, rotation @ b + centre))
        if name in ('55615', '48989'):
            for child, mat in library.refs(name + '.dat'):
                if child not in ('connect.dat', 'connect7.dat'):
                    continue
                root = rotation @ mat[:3, 3] + centre
                axis = -rotation @ mat[:3, 1]
                pins.append((i, root, axis))
    for i, root, axis in pins:
        for j, a, b in sockets:
            # A tread link clips over the first half of each integral pin.
            depth = 10 if rows[j][0] == '57518' else 20
            if i == j or np.linalg.norm(.5 * (a + b) - root - .5 * depth * axis) > 1:
                continue
            if abs((b - a) @ axis) > depth - 3:
                yield i, j, axis, (root, root + 20 * axis), (a, b)


def fitted(drawer, library, rows, moving=None):
    for i, j, axis, pin, socket in drawer(library, rows):
        # The far upright can share an axis without joining the moving part.
        if moving is not None and (i in moving) == (j in moving):
            continue
        # A 4519 axle's cross-section primitive is solid. It enters the
        # 32054 bush, never the reverse.
        if rows[j][0] == '4519':
            continue
        # The 45590 through-hole primitive extends 20 LDU beyond the rubber.
        if rows[j][0] == '45590':
            a, b = socket
            socket = a, (a + b) / 2
        yield i, j, axis, pin, socket
    for joint in moulded(library, rows):
        i, j = joint[:2]
        if moving is None or (i in moving) != (j in moving):
            yield joint


def placement(line):
    fields = line.split()
    name, transform = g.reference(fields)
    return Path(name).stem, int(fields[1]), transform


def section(spec, parts, dest, plan):
    """Section through the final seated axle, or a pair of contrasting rim views."""
    size = (860, 388)
    image = Image.new('RGB', size, 'white')
    if spec['type'] in ('loop', 'parked'):
        # Unnumbered panels share draw.tube's generated filenames.
        draw.coloured.cache_clear()
        keys = spec['parts']
        if spec['type'] == 'parked':
            items = [(*parts[k], np.zeros(3)) for k in keys]
            leads = [(plan['routes'][p]['points'], 906) for p in plan['steps'][-1]['routes']]
            image = draw.step(dest, None, [], items, spec['eye'], boxparts=[],
                              cables=leads, W=850, H=850)
        else:
            # Crop around the return loop where it passes below the rear rail.
            wire = plan['routes']['C']
            middle = (draw.camera(spec['eye']) @ [0, -232, -218])[:2]
            span = np.array([170, 108])
            image = draw.step(dest, None, [parts[k] for k in keys], [], spec['eye'],
                              boxparts=[], cables=[(wire['points'], wire['colour'])],
                              focus=(middle-span, middle+span), W=850, H=550)
        size = image.size
    elif spec['type'] == 'fit':
        items = [(*parts[k], k in spec['new']) for k in spec['parts']]
        # Look between the fork's prongs, then through the aligned cross socket.
        for i, view in enumerate(('face', 'eye')):
            inset = draw.straight(items, spec[view], 415, 364, up=spec['up'])
            image.paste(inset, (12 + 420*i, 12))
    elif spec['type'] == 'opposite':
        disc, first, second = [parts[key] for key in spec['parts']]
        pivot = disc[2][:3, 3]
        for i in range(2):
            turned = g.rotation(60*i, 'x', pivot) @ second[2]
            inset = draw.straight([(*disc, False), (*first, True), (*second[:2], turned, True)],
                                  [-spec['side'], 0, 0], 415, 365)
            draw.tick(inset, not i, (5, 5))
            image.paste(inset, (12 + 420*i, 12))
    else:
        # Look perpendicular to the shaft with all the seated ends in frame.
        # Draw the shaft through a window in the cut pieces using the same projection.
        shaft = [(*parts[k], True) for k in [spec['shaft'], *spec.get('also', [])]]
        seats = [(*parts[k], False) for k in spec['parts']]
        eye = np.array(spec['eye'])
        axis = shaft[0][2][:3, 0]
        if abs(eye @ axis) > .001:
            raise ValueError(f'End-on view of {spec["shaft"]}')
        up = np.cross(axis, eye) * (-1 if spec.get('flip') else 1)
        lo, hi = draw.frame(shaft, eye, 0, up)
        width, height = 836, 364
        scale = min(width/(hi[0]-lo[0]+30), height/(hi[1]-lo[1]+30))
        origin = (lo+hi)/2 - np.array([width, height])/(2*scale)
        args = eye, width, height, (*origin, scale), 2, up
        back, _ = draw.raster(seats, *args)
        front, mask = draw.raster(shaft, *args)
        mask = mask.reshape(height, 2, width, 2).mean((1, 3))
        # The antialiased edge includes a fine white separator.
        image.paste(Image.fromarray(np.where(mask[..., None] > 0, front, back).astype(np.uint8)),
                    (12, 12))
        if spec.get('compare'):
            # Compare the two ends in the same projection as the seated pins.
            holder = Image.new('RGB', (1220, 388), 'white')
            holder.paste(image, (0, 0))
            name, colour, matrix, _ = shaft[0]
            for i in range(2):
                turn = matrix.copy()
                if i:
                    turn[:3, :2] *= -1
                pin = draw.straight([(name, colour, turn, True)], eye, 241, 166, up=up)
                holder.paste(pin, (889, 14+180*i))
                draw.tick(holder, not i, (1136, 62+180*i))
            image, size = holder, holder.size
    ImageDraw.Draw(image).rounded_rectangle((2, 2, size[0]-3, size[1]-3), 14,
                                           outline=(120, 200, 165), width=4)
    image.save(dest, quality=91, method=4)


def cover(folder, plan, rows):
    spec = plan['cover']
    items = [(*placement(rows[k]), np.zeros(3)) for k in spec['refs']]
    leads = [(plan['routes'][k]['points'], 906) for k in plan['steps'][-1]['routes']]
    dest = folder / 'cover.webp'
    image = draw.step(dest, None, [], items, spec['eye'], boxparts=[], cables=leads, W=1100, H=1080)
    image.save(dest, quality=91, method=4)
    trim(dest)


def render(folder, numbers):
    plan, rows, frames = load(HERE)
    parts = {key: placement(line) for key, line in rows.items()}
    folder.mkdir(parents=True, exist_ok=True)
    joints = draw._p.joints
    sections_only = numbers == 'sections'
    for n in range(1, len(frames)+1) if sections_only else numbers:
        if n == 0:
            cover(folder, plan, rows)
            continue
        frame = frames[n - 1]
        step = frame.step
        if spec := plan['sections'].get(step['id']):
            section(spec, parts, folder / f'{n}-d.webp', plan)
        if sections_only:
            continue
        dest = folder / f'{n}.webp'
        prior = [parts[key] for key in frame.before]
        groups = [([parts[i] for i in keys], offset) for keys, offset in frame.pull]
        options = dict(W=plan['widths'].get(step['id'], 1100), H=880, boxparts=[parts[key][:2] for key in step['refs']])
        routes = [plan['routes'][key] for key in step.get('routes', [])]
        if routes:
            options['cables'] = [(r['points'], r['colour']) for r in routes]
        if muted := plan['mutedRoutes'].get(step['id']):
            # Transport an attached lead with its subassembly during a join.
            draw.PAL[907] = '97acbd'
            offsets = {k: np.asarray(o) for keys, o in frame.pull for k in keys}
            for route, anchor in muted.items():
                offset = offsets[anchor] if anchor else np.zeros(3)
                line = (np.array(plan['routes'][route]['points']) + offset).tolist()
                options.setdefault('cables', []).append((line, 907))
        options['tags'] = step.get('tags', [])
        moving = None
        if step['id'] in plan['localJoints']:
            moving = range(len(prior), len(prior) + len(step['join']))
        draw._p.joints = partial(fitted, joints, moving=moving)
        if groups:
            scale = draw.SMALL
            try:
                if step['id'] in plan['wideViews']:
                    draw.SMALL = 0
                picture = draw.auto(dest, n, prior, groups, step['eye'],
                                    view=step['id'] not in plan['fixedViews'],
                                    hand=step.get('arrows', []), whole=step.get('whole', False), **options)
            finally:
                draw.SMALL = scale
        else:
            if step['id'] == 'park-stand':
                stand = [(*part, np.array([0, 0, -175])) for part in prior[:48]]
                prior = prior[48:]
            else:
                stand = []
            picture = draw.step(dest, n, prior, stand, step['eye'],
                                arrows=step.get('arrows', ()), **options)
        add_leads(picture, n, plan, step).save(dest, quality=91, method=4)
        trim(dest)
        print(n, step['id'], *draw.REPORT.get(n, ()), flush=True)
    draw._p.joints = joints


if __name__ == '__main__':
    plan, _, frames = load(HERE)
    names = {f.step['id']: i for i, f in enumerate(frames, 1)}
    target = sys.argv[2]
    selection = [0] if target == 'cover' else select_steps(target, len(frames), names) if target != 'sections' else target
    render(Path(sys.argv[1]), selection)
