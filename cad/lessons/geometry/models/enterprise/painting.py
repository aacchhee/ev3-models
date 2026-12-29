from io import BytesIO
from dataclasses import replace

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import pictures
import wiring

from labels import save
from pictures import plan, frames, stage, parts, draw, raster, g, triangles, service_frame, shown_part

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
    vertical = span[0] < span[1]
    w, h = (320, 800) if vertical else (800, 320)
    scale = min(690/max(span), 320/43)
    box = (*(edge + span/2 - np.array([w, h])/2/scale), scale)
    drawing = Image.new('RGB', (w, h), 'white')
    for key in [*spec['through'], axle]:
        name, colour, pose = parts[key]
        if key == axle:
            pose = pose.copy()
            pose[:3,3] += offset
        highlight = key == axle
        if key in (1,59) and axle in (2,62):
            ref, m = next((p,m) for p,m in g.lib.refs(name+'.dat') if p == '99617c01.dat')
            name, pose, colour, highlight = ref[:-4], pose@m, 4, True
        surface, mask = raster([(name, colour, pose, highlight)], eye, w,h,box,2)
        silhouette = Image.fromarray(mask.astype(np.uint8)*255)
        drawing.paste(Image.fromarray(surface), mask=silhouette.resize((w,h), Image.LANCZOS))
        edge = mask & ~np.asarray(silhouette.filter(ImageFilter.MinFilter(9)), dtype=bool)
        contour = Image.fromarray(edge.astype(np.uint8)*255).resize((w,h), Image.LANCZOS)
        drawing.paste((64,75,84), (0,0,w,h), contour)
    return drawing.transpose(Image.Transpose.ROTATE_90) if vertical else drawing


def frame_detail(frame, spec, cut):
    """Expose the two frame holes beside the section through the fitted pin."""
    ids, _, _, rings, _ = stage(frame)
    file = BytesIO()
    file.name = 'openings.png'
    panel = draw.step(file, None, [parts[k] for k in spec['internal']], [], spec['frameEye'],
                      rings=pictures.exposed(ids, rings, spec), boxparts=[], W=800, H=435,
                      up=(0,1,0) if frame.step['id'] in plan['inverted'] else (0,-1,0))
    if draw.step.hidden:
        raise ValueError('Frame detail obscures an inner opening')
    panel = trim(panel)
    image = Image.new('RGB', (max(panel.width,cut.width), panel.height+cut.height+16), 'white')
    image.paste(panel, ((image.width-panel.width)//2,0))
    image.paste(cut, ((image.width-cut.width)//2,panel.height+16))
    return image


def orientation(spec, ids, shifts):
    panels = Image.new('RGB', (1050,540), 'white')
    for col, degrees in enumerate((0, spec['degrees'])):
        items = []
        for key in spec['refs']:
            name, colour, pose = parts[key]
            pose = pose.copy()
            pose[:3,3] += shifts[ids.index(key)]
            if key in spec['turn']:
                v = triangles(key).reshape(-1,3)
                centre = (v.min(axis=0)+v.max(axis=0))/2+shifts[ids.index(key)]
                pose = g.rotation(degrees,spec['axis'],centre) @ pose
            items.append((name, colour, pose, True))
        panel = draw.straight(items, spec['eye'], 504, 447)
        panels.paste(panel, (10+col*525,82))
        draw.tick(panels, not col, (232+col*525,15))
    return trim(panels)


def framed(image):
    box = Image.new('RGB', (image.width+20, image.height+20), 'white')
    box.paste(image, (10,10))
    ImageDraw.Draw(box).rounded_rectangle((0,0,box.width-1,box.height-1),16,outline=(120,200,165),width=5)
    return box


def brace_detail(image, group):
    """Show what to keep together if the side sensor is present."""
    power = plan['power']
    ids = power['groups'][group] + power['attached'][group]
    unit = trim(draw.straight([(*parts[k], True) for k in ids], plan['braceEyes'][group], 445, 385))
    busy = np.any(np.asarray(image) != 255, axis=2)
    if not draw.inset(image, unit, busy):
        raise ValueError(f'No space to show the sensor on {group}')


def view(frame, eye, complete=False):
    step = frame.step
    name = step['id']
    service = plan['service'].get(name, {}).get('kind')
    if service in ('unplug', 'replug'):
        return bank(frame, eye, service == 'unplug'), set()
    if service in ('open', 'cells', 'close'):
        return lid(eye, service), set()
    ids, shifts, _, rings, arrows = stage(frame)
    if service == 'charge':
        # The LDraw 11186 jack is recessed in the groove under 2 and 3.
        key = plan['power']['brick']
        pose = parts[key][2]
        centre = (pose @ [*plan['power']['jack'], 1])[:3]
        direction = -pose[:3,2]
        rings.append((centre, direction, pictures.socket_marks.Socket(
            ids.index(key), parts[key][0], tuple(centre), None)))
        arrows.append((centre + 135*direction, centre + 14*direction))
    split = 0 if complete or name in plan['checks'] else len(frame.before)
    old = []
    for k, shift in zip(ids[:split], shifts):
        typ, colour, pose = shown_part(frame, k)
        if np.any(shift):
            pose = pose.copy()
            pose[:3, 3] += shift
        old.append((typ, colour, pose))
    new = [(*shown_part(frame,k), shifts[i]) for i,k in enumerate(ids) if i>=split]
    cables, focus = [], None
    # Cables from earlier steps stay plugged in. Draw them faded like the earlier parts.
    kept = [] if complete else step.get('fixedRoutes', [])
    old.extend(piece[:3] for piece in wiring.fitted(frame, kept, [])[0])
    leads, tags = wiring.fitted(frame, [k for k in step.get('routes', []) if k not in kept], step.get('tags', []))
    new.extend(leads)
    extra = []
    if guide := plan['continuation'].get(name):
        # Mark the same bend where the lead emerges from below in both views.
        route = plan['routes'][guide['route']]
        shift = guide['main' if eye == step['eye'] else 'reverse']
        extra.append((route['port'], route['via'][guide['via']], *shift))
    if name == 'gyro-lead':
        lo, hi = draw.frame([(p, c, m, False) for p, c, m in old] +
                            [(p, c, m, True) for p, c, m, _ in new], eye)
        focus = (lo - 18, hi + 18)
    file = BytesIO()
    file.name = 'page.png'
    image = draw.step(file, None, old, new, eye, arrows=arrows, rings=rings, boxparts=[], focus=focus,
                      W=1500, H=1320, cables=cables, tags=tags, extra=extra,
                      up=(0,1,0) if name in plan['inverted'] else (0,-1,0))
    group = plan['service'].get(name, {}).get('group')
    if group in plan['braceEyes']:
        brace_detail(image, group)
    hidden = set(draw.step.hidden)
    image = trim(image)
    if name == 'mount-brick':
        # On a new build the service frame does not exist yet.
        # Show the two power choices before the main assembly.
        choice = lid(eye, 'cells')
        width = max(image.width, 900)
        choice = choice.resize((width, round(width * choice.height / choice.width)), Image.Resampling.LANCZOS)
        panel = Image.new('RGB', (width, image.height + choice.height + 38), 'white')
        panel.paste(choice)
        y = choice.height + 18
        ImageDraw.Draw(panel).line((0, y, width, y), '#bdcbd9', 3)
        panel.paste(image, ((width - image.width) // 2, y + 20))
        image = panel
    return image, hidden


def keyed(panel, eye, centre, pose):
    """Outline the asymmetric 54732bs01 mouth at the seated 933c01 transform."""
    profile = [(-13,0),(-13,-25),(-2,-25),(-2,-29),(1,-29),(1,-36),
               (10,-36),(10,-29),(13,-29),(13,0),(-13,0)]
    points = np.array([[x, -17-y, 9, 1] for x,y in profile]) @ pose.T
    projection = points[:,:3] @ draw.camera(eye)[:2].T
    xy = (projection-centre)*draw.step.scale + np.array(panel.size)/2
    pen = ImageDraw.Draw(panel)
    for shade, width in [('white', 8), (draw.GREEN, 5)]:
        pen.line(list(map(tuple, xy)), fill=shade, width=width, joint='curve')


def bank(frame, eye, unplug):
    """One row of plugs in a shared view, including optional devices."""
    ports = '1234' if eye[0]>0 else 'ABC'
    old = [shown_part(frame, 23)]
    new, arrows, seated, labels = [], [], [], []
    for port in ports:
        colour = next(r['colour'] for r in plan['routes'].values() if r['port'] == port)
        pose = wiring.plug(23, port)
        seated.append(pose)
        direction = pose[:3,2]
        remote = pose.copy()
        remote[:3,3] += plan['service'][frame.step['id']]['travel']*direction
        new.append(('933c01', 47, remote, np.zeros(3)))
        new.append(wiring.straight(f'loose-{port}', remote, 43, colour))
        labels.append((port, wiring.tail(remote)+43*direction, 0, 46, colour))
        path = [remote[:3,3] - 38*direction, pose[:3,3] + 18*direction]
        arrows.append(path[::-1] if unplug else path)
    items = [(p,c,m,False) for p,c,m in old] + [(p,c,m,True) for p,c,m,d in new]
    lo, hi = draw.frame(items, eye)
    area = (lo, hi + [0, 21])
    file = BytesIO()
    file.name = 'ports.png'
    panel = draw.step(file, None, old, new, eye, arrows=arrows, W=1450, H=1020,
                      boxparts=[], focus=area, tags=labels)
    for pose in seated:
        keyed(panel, eye, sum(area)/2, pose)
    return trim(panel)


def lid(eye, kind):
    """The bare brick and removable lid use local EV3 coordinates."""
    body = ('99141c01', parts[23][1], np.eye(4))
    if kind == 'cells':
        from battery_detail import cells
        image = cells()
        panel = Image.new('RGB', (image.width, image.height+100), 'white')
        panel.paste(image)
        pen = ImageDraw.Draw(panel)
        pen.text((image.width/2, image.height+47), '6 × AA   +   −', fill=draw.DARK,
                 font=draw.F(57), anchor='mm')
        # A rechargeable pack replaces the lid. The AA slots have moulded polarity marks.
        pack = lid([.47, 1, -.6], 'pack')
        pack = pack.resize((round(pack.width * image.height / pack.height), image.height), Image.Resampling.LANCZOS)
        both = Image.new('RGB', (pack.width + 38 + panel.width, panel.height), 'white')
        both.paste(pack)
        both.paste(panel, (pack.width + 38, 0))
        pen = ImageDraw.Draw(both)
        pen.text((pack.width/2, image.height+47), '95656', fill=draw.DARK, font=draw.F(57), anchor='mm')
        return both
    raised = np.eye(4)
    raised[1,3] = 225
    new = [('95656' if kind == 'pack' else '99143', 71, raised, np.zeros(3))]
    arrows = []
    for side in (-50, 50):
        start, end = [86, 98, side], [86, 184, side]
        arrows.append((start,end) if kind == 'open' else (end,start))
    if kind == 'open':
        for side in (-50, 50):
            arrows.append(([155, 215, side], [92, 215, side]))
    file = BytesIO()
    file.name = 'lid.png'
    lo, hi = draw.frame([(*body,False), (*new[0][:3], True)], eye, up=(0,1,0))
    panel = draw.step(file, None, [body], new, eye, arrows=arrows, W=1450, H=1320,
                      boxparts=[], focus=(lo-52,hi+52), up=(0,1,0))
    return trim(panel)


def connections(frame):
    """Face each socket from the latch side. Show the key and the straight cable exit."""
    step = frame.step
    key = step['id']
    panels = []
    route = plan['routes'][step['routes'][-1]]
    for end in plan['plugs'][key]:
        host, port = (23, route['port']) if end == 'brick' else (route['part'], None)
        seated = wiring.plug(host, port)
        direction = seated[:3, 2]
        if host == 72:
            # With the infrared sensor fitted the plug must enter the gap sideways.
            over = seated[:3, 3] + 35 * direction
            loose = seated.copy()
            loose[:3, 3] = over + [0, 0, 78]
            lead = wiring.straight('left-approach', loose, 10, route['colour'])
            eye = [1, -.09, .14]
            centre = draw.camera(eye)[:2] @ (over + [0, 0, 30])
            area = (centre - [91, 68], centre + [91, 68])
            file = BytesIO()
            file.name = 'approach.png'
            panel = draw.step(file, None, [parts[host], parts[34]],
                              [('933c01', 47, loose, np.zeros(3)), lead],
                              eye, arrows=[(over + [0, 0, 58], over)],
                              W=682, H=510, boxparts=[], focus=area)
            panels.append(framed(panel))
        insert = seated.copy()
        insert[:3, 3] += plan['cableOffset'] * direction
        eye = seated[:3, :3] @ plan['plugEye']
        centre = draw.camera(eye)[:2] @ (seated[:3, 3] + direction * 39)
        area = (centre - [81, 59], centre + [81, 59])
        lead = wiring.straight(f'lead-{key}-{end}', insert, 30, route['colour'])
        arrow = [insert[:3, 3] - 21 * direction, seated[:3, 3] + 12 * direction]
        file = BytesIO()
        file.name = 'plug.png'
        panel = draw.step(file, None, [parts[host]], [('933c01', 47, insert, np.zeros(3)), lead],
                          eye, arrows=[arrow], W=682, H=510, boxparts=[], focus=area)
        keyed(panel, eye, centre, seated)
        if port:
            ink = ImageDraw.Draw(panel)
            ink.rounded_rectangle((590, 10, 660, 80), 12, fill='#' + draw.PAL[route['colour']])
            ink.text((625, 45), port, font=draw.F(48), fill='white', anchor='mm')
        panels.append(framed(panel))
    if count := plan['separate'].get(key):
        if count != len(panels):
            raise ValueError(f'{key} has {len(panels)} close-ups')
        return panels
    full = Image.new('RGB', (sum(p.width for p in panels), panels[0].height), 'white')
    for i, panel in enumerate(panels):
        full.paste(panel, (i*panel.width, 0))
    return [full]


def render(n, folder):
    frame = service_frame(frames[n-1])
    step = frame.step
    name = step['id']
    print(n, name, flush=True)
    out = folder / f'enterprise-{n}.png'
    image, hidden = view(frame, step['eye'])
    save(image, out)
    extras = []
    if detail := plan['local'].get(name):
        local = replace(frame, before=detail['keep'])
        panel, unmarked = view(local, detail['eye'])
        extras.append(framed(panel))
        if 'rear' in detail:
            rear, _ = view(local, detail['rear'])
            extras.append(framed(rear))
        if name in ('gyro-pins', 'gyro'):
            # Match by part ID and hole centre, since the detail omits the chassis.
            sub = stage(local)[0]
            main = stage(frame)[0]
            shown = {(sub[h.row], h.centre) for _,_,h in stage(local)[3] if h not in unmarked}
            hidden = {h for h in hidden if (main[h.row], h.centre) not in shown}
    if name in plan['plugs']:
        extras.extend(connections(frame))
    if options := plan['comparisons'].get(name):
        variant = replace(frame, step={**step, **options, 'tags':[]}, before=frame.assembled)
        extras.append(view(variant, options['eye'], complete=True)[0])
    if name in plan['otherEyes']:
        reverse = replace(frame, step={**step, "tags": []})
        image, obscured = view(reverse, plan['otherEyes'][name])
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
            if spec.get('internal'):
                image = frame_detail(frame, spec, image)
        else:
            image = orientation(spec, ids, shifts)
        extras.append(framed(image))
    for j,image in enumerate(extras,1):
        save(image, folder / f'enterprise-{n}-d{j}.png')


def cover(folder):
    """Show only the devices and leads required by the selected program."""
    steps = {f.step['id']: f for f in frames}
    for name, spec in plan['portraits'].items():
        frame = steps[spec['frame']]
        shown = [*frame.before, *frame.step['refs']]
        step = {**frame.step, 'routes': spec['routes'], 'tags': []}
        frame = replace(frame, step=step, before=shown, pull=[])
        image = view(frame, spec['eye'], complete=True)[0]
        save(image, folder/(name+'.png'))


def gyro_trays(folder):
    """Two additional shapes for the keyed mount, in their assembly colours."""
    for ref in (110, 111):
        name, colour, m = parts[ref]
        image = trim(draw.straight([(name, colour, m, True)], [.72, -.62, 1], 720, 640))
        save(image, folder / (name + '.png'))
