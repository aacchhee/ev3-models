from io import BytesIO
from dataclasses import replace

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from labels import save
from pictures import service, leads, plan, frames, stage, parts, draw, raster, g, triangles, joints

# draw.step uses num for both printed numbers and its cable mesh names.
# Reader numbers are external. Give each distinct mesh a new name instead.
draw.tube = lambda _, cable: leads.solid(draw, f'cable{len(draw.TUBE)}', *cable)


def trim(image):
    bounds = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()
    if bounds is None:
        raise ValueError('Empty drawing')
    return image.crop((bounds[0]-5, bounds[1]-5, bounds[2]+5, bounds[3]+5)) if (
        bounds[0]>=5 and bounds[1]>=5 and bounds[2]<=image.width-5 and bounds[3]<=image.height-5) else image.crop(bounds)


def section(spec):
    """Framed side section along the fitted shaft. Preserve the common
    scale and registration of every layer, including the real motor hub."""
    axle = spec['shaft']
    eye = spec['eye']
    offset = spec.get('offset', [0, 0, 0])
    v = (triangles(axle).reshape(-1, 3) + offset) @ draw.camera(eye).T
    edge = v[:, :2].min(axis=0)
    span = np.ptp(v[:, :2], axis=0)
    if span[0] < span[1]:
        raise ValueError('Turn the section to look along a transverse axis')
    w, h = 800, 320
    scale = min((w-110)/span[0], h/43)
    box = (*(edge + span/2 - np.array([w, h])/2/scale), scale)
    drawing = Image.new('RGB', (w, h), 'white')
    for key in [*spec['through'], axle]:
        name, colour, pose = parts[key]
        if key == axle or key in spec.get('shift', []):
            pose = pose.copy()
            pose[:3,3] += offset
        highlight = key in (axle, 36)
        if key in (6,8) and axle in (156,18):
            ref, m = next((p,m) for p,m in g.lib.refs(name+'.dat') if p == '99617c01.dat')
            name, pose, colour, highlight = ref[:-4], pose@m, 4, True
        surface, mask = raster([(name, colour, pose, highlight)], eye, w,h,box,2)
        if axle in (7, 143, 136) and key in (6, 8, 145, 138) or (axle, key) == (148, 34):
            # The straight side view would hide the two free axle ends
            # behind the casing, and the front bar in the side of its frame.
            # Show only each pierced lug, bounded by its real LDraw socket extent.
            ends = next(h for a,b,_,_,h in joints() if a==axle and b==key)
            x = (ends @ draw.camera(eye).T)[:,0]
            horizontal = (np.arange(mask.shape[1])+.5)/(2*scale)+box[0]
            mask &= (horizontal>=x.min()) & (horizontal<=x.max())
        silhouette = Image.fromarray(mask.astype(np.uint8)*255)
        drawing.paste(Image.fromarray(surface), mask=silhouette.resize((w,h), Image.LANCZOS))
        edge = mask & ~np.asarray(silhouette.filter(ImageFilter.MinFilter(9)), dtype=bool)
        contour = Image.fromarray(edge.astype(np.uint8)*255).resize((w,h), Image.LANCZOS)
        drawing.paste((64,75,84), (0,0,w,h), contour)
    return drawing


def orientation(spec, ids, shifts):
    """Right and wrong way round, side by side. `gap` brings the turned part closer to its
    place than the step does, `width` and `height` size each view to match."""
    w, h = spec.get('width', 504), spec.get('height', 447)
    panels = Image.new('RGB', (2*w+42,h+93), 'white')
    for col, degrees in enumerate((0, spec['degrees'])):
        items = []
        for key in spec['refs']:
            name, colour, pose = parts[key]
            pose = pose.copy()
            shift = np.array(shifts[ids.index(key)], dtype=float)
            if key in spec['turn'] and 'gap' in spec:
                shift *= spec['gap']/np.linalg.norm(shift)
            pose[:3,3] += shift
            if key in spec['turn']:
                v = triangles(key).reshape(-1,3)
                centre = (v.min(axis=0)+v.max(axis=0))/2+shift
                pose = g.rotation(degrees,spec['axis'],centre) @ pose
            items.append((name, colour, pose, True))
        panel = draw.straight(items, spec['eye'], w, h)
        panels.paste(panel, (10+col*(w+21),82))
        draw.tick(panels, not col, (w//2-20+col*(w+21),15))
    return trim(panels)


def framed(image):
    box = Image.new('RGB', (image.width+20, image.height+20), 'white')
    box.paste(image, (10,10))
    ImageDraw.Draw(box).rounded_rectangle((0,0,box.width-1,box.height-1),16,outline=(120,200,165),width=5)
    return box


def earlier(frame):
    """Cables plugged in at both ends before this step, on parts that the step shows and in ports it leaves alone."""
    n = next(i for i, f in enumerate(frames) if f.step['id'] == frame.step['id'])
    before = [k for f in frames[:n] for k in f.step.get('routes', [])]
    routes = plan['routes']
    taken = {routes[k]['port'] for k in frame.step.get('routes', []) if k not in before}
    return [k for k in dict.fromkeys(before) if 'to' in routes[k] and routes[k]['port'] not in taken
            and {routes[k]['from'], routes[k]['to'][0]} <= set(frame.before)]


def view(frame, eye, complete=False):
    ids, shifts, joints, rings, arrows = stage(frame)
    step = frame.step
    name = step['id']
    split = 0 if complete or name in plan['checks'] else len(frame.before)
    if name in service:
        split = service[name][2]
    old = []
    for k, shift in zip(ids[:split], shifts):
        typ, colour, pose = parts[k]
        if np.any(shift):
            pose = pose.copy()
            pose[:3, 3] += shift
        old.append((typ, colour, pose))
    new = [(*parts[k], shifts[i]) for i,k in enumerate(ids) if i>=split]
    if name == 'replace-cells':
        # Split the actual 95646 shortcut into its case and removable AA lid.
        case = next(i for i, key in enumerate(ids) if key == 75)
        _, colour, at = old[case]
        old[case] = ('99141c01', colour, at)
        spec = plan['batteryMoves'][name]
        lid = spec['lid']
        if eye != step['eye']:
            arrows, lid = spec['catches'], [0, 0, 0]
        new.append(('99143', 71, at @ g.shift(0, 90, 0), lid))
    if name == 'free-uprights':
        # Each side gets its own view. Avoid projecting a far arrow through the EV3.
        arrows = [(a, b) for a, b in arrows if (b[0] - a[0])*eye[0] > 0]
    routes = plan['routes']
    if name == 'ease-cables':
        routes = {k: dict(routes[k], points=plan['batteryPoses']['eased'][k]) for k in step['routes']}
    # A plug goes with its motor or sensor while that is pulled out.
    moved = dict(zip(ids, shifts))
    # Cables from earlier steps stay plugged in. Draw them faded like the earlier parts.
    # The battery steps move the drive cables aside and then leave them out.
    shown = step.get('routes', [])
    # Both drive cables were plugged into the motors before. This step plugs in their other ends.
    kept = [] if complete or name == 'base' or name in service or name in plan['checks'] else earlier(frame)
    for k in kept:
        old.append((draw.tube(None, leads.lead(routes[k], parts)), routes[k]['colour'], np.eye(4)))
    cables = [(leads.lead(routes[k], parts, (moved.get(routes[k]['from'], 0), 0)), routes[k]['colour'])
              for k in shown if k not in kept]
    tags = []
    for key in step.get('tags', []):
        route = routes[key]
        rear = name=='drive-cables'
        point = route['points'][0 if rear else -1]
        dx,dy = (0,60) if rear else (0,-68)
        tags.append((route['port'], point, dx, dy, route['colour']))
    # For a push at the exposed end or a pull on a plug, include the
    # whole arrow in the frame, even where it extends past the parts.
    focus = None
    if name in ('gear-seat', 'range', 'slide-wheels', 'ease-cables', 'free-uprights', 'lift-uprights') or (
            name == 'replace-cells' and eye != step['eye']):
        camera = draw.camera(eye)[:2]
        extent = [(triangles(k).reshape(-1, 3)+v) @ camera.T for k, v in zip(ids, shifts)]
        extent.append(np.array(arrows).reshape(-1, 3) @ camera.T)
        extent.extend(rings.reshape(-1, 3) @ camera.T for (_, rings, _), _ in cables)
        corners = np.vstack(extent)
        focus = (corners.min(axis=0) - 10, corners.max(axis=0) + 10)
    file = BytesIO()
    file.name = 'page.png'
    image = draw.step(file, None, old, new, eye, arrows=arrows, rings=rings, boxparts=[], focus=focus,
                      W=1500, H=1320, cables=cables, tags=tags,
                      up=(0,1,0) if name in plan['inverted'] else (0,-1,0))
    return trim(image), {h for h in draw.step.hidden}


def render(n, folder):
    frame = frames[n-1]
    step = frame.step
    name = step['id']
    print(n, name, flush=True)
    out = folder / f'discovery-{n}.png'
    image, hidden = view(frame, step['eye'])
    save(image, out)
    extras = []
    if options := plan['comparisons'].get(name):
        variant = replace(frame, step={**step, **options, 'tags':[]})
        seated = options.get('seated', False)
        if seated:
            # Turn the unit round with its new parts in place.
            variant = replace(variant, pull=[(ids, [0, 0, 0]) for ids, _ in frame.pull])
        extras.append(view(variant, options['eye'], complete=not seated)[0])
    if name in plan['otherEyes']:
        image, obscured = view(frame, plan['otherEyes'][name])
        hidden &= obscured
        extras.append(image)
    ids, shifts, *_ = stage(frame)
    spec = plan['details'].get(name, {})
    internal = set(spec.get('internal', []))
    missing = {ids[h.row] for h in hidden} - internal
    if missing:
        raise ValueError(f'Hidden sockets on placements {missing}')
    if spec:
        if spec['kind']=='section':
            image = section(spec)
        else:
            image = orientation(spec, ids, shifts)
        extras.append(framed(image))
    for j,image in enumerate(extras,1):
        save(image, folder / f'discovery-{n}-d{j}.png')


def cover(folder):
    """Each version with just the devices and cables that its program needs."""
    steps = {f.step['id']: f for f in frames}
    for name, spec in plan['portraits'].items():
        frame = steps[spec['frame']]
        step = {**frame.step, 'routes': spec['routes'], 'tags': []}
        image, _ = view(replace(frame, step=step), spec['eye'], complete=True)
        save(image, folder/(name+'.png'))
