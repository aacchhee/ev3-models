"""Rebuild DroidBot 2.0 guide data and supplemental plates from final placements."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LESSONS = ROOT / 'studio/guides/lessons'
CAD = ROOT / 'cad'
sys.path[:0] = [str(CAD), str(CAD / 'variants'), str(CAD / 'variants/simple-sugo-standard')]
import step_plan

PLAN, ROWS, FRAMES = step_plan.load(HERE)
IDS = {f.step['id']: n for n, f in enumerate(FRAMES, 1)}
PLATES = PLAN['drawings']
ROUTES = PLAN['routes']
MODEL = 'droidbot-2'


def plate(name):
    return f'{MODEL}-{name}-p{PLAN["pages"][name]}'


def lessons():
    """A plate complements the corresponding original page, always available in full."""
    reader = step_plan.reader(PLAN, ROWS)
    chapters = {c['start']: c['title'] for c in reader['chapters']}
    encode = lambda x: json.dumps(x, ensure_ascii=False)
    lines = [f'  credit: {encode(reader["credit"])}',
             f'  license: {reader["license"]}', f'  pages: {reader["pages"]}', '  chapters:']
    for frame, row in zip(FRAMES, reader['steps'], strict=True):
        key = frame.step['id']
        if key in chapters:
            lines.extend([f'    - title: {encode(chapters[key])}', '      steps:'])
        if PLATES.get(key, {}).get('adaptedOrder'):
            lines.append('        -')
        else:
            lines.append(f'        - page: {PLAN["pages"][key]}')
        if key in PLATES:
            lines.append('          plate: ' + plate(key))
            if PLATES[key]['kind'] != 'fit':
                lines.append('          hint: ""')
        tray = row['parts'].split()
        cables = Counter(ROUTES[route]['part'] for route in PLAN['cables'].get(key, []))
        tray.extend(f'{part}:{count}' for part, count in cables.items())
        if tray:
            lines.append('          tray: ' + ' '.join(tray))
        lines.append('          text: ' + encode(row['text']))
    return '\n'.join(lines) + '\n'


def stage(path, output):
    """The routine checker reads type-1 placements in order, grouped with STEP."""
    path.mkdir(parents=True, exist_ok=True)
    originals(path, {page for key, page in PLAN['pages'].items()
                     if not PLATES.get(key, {}).get('adaptedOrder')})
    drawings = path / 'cad-tracked'
    drawings.mkdir(exist_ok=True)
    reader = step_plan.reader(PLAN, ROWS)
    assembled = ['0 DroidBot 2.0 - ordered parts']
    for n, (frame, row) in enumerate(zip(FRAMES, reader['steps'], strict=True), 1):
        step = frame.step
        if n > 1:
            assembled.append('0 STEP')
        for ref in step['refs']:
            assembled.extend([f'0 !BRICKSTUDIO ID {ref}', ROWS[ref]])
        key = step['id']
        page = PLAN['pages'][key]
        photos = Path('ev3lessons') / MODEL
        row['pictures'] = [str(photos / f'{page}.webp')]
        if PLATES.get(key, {}).get('adaptedOrder'):
            row['pictures'] = []
        if key in PLATES:
            file = Path('cad-tracked') / (plate(key) + '.png')
            (path / file).write_bytes((output / file).read_bytes())
            row['pictures'].append(str(file))
        row['parts'] = {k: int(n) for k, n in (t.split(':') for t in row['parts'].split())}
    (path / 'model.ldr').write_text('\n'.join(assembled) + '\n', encoding='utf8')
    (path / 'reader.json').write_text(json.dumps(reader, ensure_ascii=False, indent=2) + '\n',
                                     encoding='utf8')


def fit_column(image):
    """Keep the step number over the drawing when a portrait view uses a wide canvas."""
    from PIL import ImageChops

    ink = ImageChops.invert(image)
    left, top, right, bottom = ink.getbbox()
    if (right-left) * (bottom-top) >= .75 * image.width * image.height:
        return image
    header = ink.crop((0, 0, image.width, 128)).getbbox()
    body = ink.crop((0, 128, image.width, image.height)).getbbox()
    if not header or not body or body[0] < header[2] or body[1] < 1:
        return image
    margin = 25
    column = image.crop((body[0]-margin, 0, body[2]+margin, image.height))
    column.paste('white', (0, 0, column.width, 128))
    column.paste(image.crop(header), (margin, header[1]))
    return column


def credit(path):
    """Include the same credit records that the shared catalogue verifies."""
    from PIL import Image, PngImagePlugin
    script = """
      const credit = require('./studio/guides/cad/credits.cjs');
      console.log(JSON.stringify(credit.texts(process.argv[1]).map(x => x.toString('latin1'))));
    """
    data = json.loads(subprocess.check_output(['node', '-e', script, path], cwd=ROOT))
    info = PngImagePlugin.PngInfo()
    for record in data:
        key, value = record.split('\x00')
        info.add_text(key, value)
    info.add_text('LDraw', 'Parts from LDraw.org (CC BY 2.0 and 4.0).')
    with Image.open(path) as source:
        picture = source.convert('RGB')
    if path.parent.name == 'cad-tracked':
        picture = fit_column(picture)
    picture.save(path, pnginfo=info)


def render(output, selected):
    import numpy as np
    import assembly as g
    import draw
    import keyed_leads
    import leads
    from PIL import Image, ImageDraw, ImageFilter

    def placement(line):
        fields = line.split()
        part, matrix = g.reference(fields)
        return Path(part).stem, int(fields[1]), matrix

    parts = {key: placement(line) for key, line in ROWS.items()}

    def cable(key):
        mesh = keyed_leads.solid(draw, 'cable-' + key, *keyed_leads.lead(ROUTES[key], parts))
        return mesh, ROUTES[key]['colour'], np.eye(4)

    def pieces(keys):
        return [parts[i] for i in keys]


    def contact_fit(path, n, frame, groups, eye, info):
        # The bearings have moulded pins. At the roller, two coaxial pins
        # already occupy the centre holes. Mark only the actual contacts.
        from socket_marks import Socket
        (moving, delta), = groups
        old = pieces(frame.before)
        normal = np.array([0, np.sign(delta[1]), 0])
        rings, arrows = [], []
        for beam, xs, z, start, stop in info['contacts']:
            for x in xs:
                c = (x, stop, z)
                shaft = (x, start, z)
                ring = Socket(frame.step['draw'].index(beam), parts[beam][0], c, None)
                rings.append((np.array(c), normal, ring))
                arrows.append((np.array(shaft), np.array(c)))
        image = draw.step(path, n, old, [(*p, np.array(delta)) for p in moving],
                          eye, arrows=arrows, rings=rings, boxparts=[],
                          up=info.get("up", (0,-1,0)))
        if draw.step.hidden:
            raise ValueError(f'Hidden contact targets at step {n}')
        print(n, 'visible contact targets', len(rings), flush=True)
        return image

    def through_shaft(path, n, old_keys, groups, eye, info):
        # An axle through three already touching parts has one exposed entrance.
        # Check every engaged socket against the section and mark the entrance.
        old = pieces(old_keys)
        (moving, delta), = groups
        (shaft,) = moving
        rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()]
                for p, c, m in old + moving]
        target = len(old)
        offsets = np.zeros((len(rows), 3))
        offsets[target] = delta
        mouths = draw.marks(rows, offsets)
        contacts = {old_keys[socket.row] for _, _, socket in mouths}
        if contacts != set(info['depth'][:-1]):
            raise ValueError(f'Step {n} section and axle contacts differ: {contacts}')
        mouth = max(mouths, key=lambda m: np.dot(m[0], delta))
        tip = g.placed(draw.coloured(shaft[0]+'.dat')[0], shaft[2])
        start = shaft[2][:3, 3].copy() + delta
        axis = info['axis']
        if delta[axis] > 0:
            start[axis] = tip[..., axis].min() + delta[axis]
        else:
            start[axis] = tip[..., axis].max() + delta[axis]
        image = draw.step(path, n, old, [(*shaft, np.array(delta))], eye,
                          arrows=[(start, mouth[0])], rings=[mouth], boxparts=[])
        if draw.step.hidden:
            raise ValueError(f'Step {n} axle entrance obscured')
        print(n, 'entrance', mouth[2].part, 'section', sorted(contacts), flush=True)
        return image

    def inset_depth(info):
        # Orthographic section along the shaft. Overlay the actual shaft last so
        # its end, and any exposed shank, remain visible through the support.
        *supports, shaft = info['depth']
        centre = parts[shaft][2][:3, 3]
        axis = info['axis']
        eye = [1, 0, 0] if axis != 0 else [0, 0, 1]
        up = (0, -1, 0)
        size = (580, 230) if axis != 1 else (230, 390)
        scale = (size[int(axis == 1)] - 80) / (160 if shaft == 3 else 100 if shaft == 20 else 60)
        location = draw.camera(eye, up) @ centre
        box = (location[0] - size[0] / (2 * scale), location[1] - size[1] / (2 * scale), scale)
        image = Image.new('RGB', size, 'white')
        for key in supports + [shaft]:
            part, colour, matrix = parts[key]
            if part == '95650':
                # Cut away the colour sensor housing behind the mounting tab.
                vertices, colours = draw.coloured(part + '.dat')
                world = g.placed(vertices, matrix)
                same_tab = np.abs(world[:, :, 2] - centre[2]).min(axis=1) < 10.01
                part = 'colour-tab-' + str(key)
                draw.TUBE[part + '.dat'] = vertices[same_tab], colours[same_tab]
            surface, mask = draw.raster([(part, colour, matrix, key == shaft)], eye, *size, box, 2, up)
            silhouette = Image.fromarray(mask.astype(np.uint8) * 255)
            image.paste(Image.fromarray(surface.astype(np.uint8)), mask=silhouette.resize(size, Image.LANCZOS))
            edge = mask & ~np.asarray(silhouette.filter(ImageFilter.MinFilter(9)), dtype=bool)
            stroke = Image.fromarray(edge.astype(np.uint8)*255).resize(size, Image.LANCZOS)
            image.paste((62, 75, 83), (0, 0, *size), stroke)
        return image


    def latch_section(image, info):
        # Look through the latch along the cables. At the pin plane, show the
        # two wire cross sections in their actual positions under the beam.
        pins = info['latch']
        centre = parts[pins[0]][2][:3, 3]
        items = [(*p, True) for p in pieces([77, 75, 148, 150, *pins])]
        for key in ('tool', 'gyro'):
            route = ROUTES[key]
            centres, rings, _ = keyed_leads.lead(route, parts)
            i = np.flatnonzero(centres[:, 0] < centre[0])[0]
            stub = keyed_leads.solid(draw, 'end-' + key, None, leads.cut(rings[i-1:i+1]), [])
            items.append((stub, route['colour'], np.eye(4), True))

        width, height, scale = 1120, 490, 5.5
        view = [-1, 0, 0]
        origin = (-parts[pins[1]][2][2, 3] - 60, centre[1] - 35, scale)
        rgb, _ = draw.raster(items, view, width, height, origin, 2, (0, -1, 0))
        panel = Image.fromarray(rgb.astype(np.uint8))
        pen = ImageDraw.Draw(panel)
        x = int((-centre[2] + 24 - origin[0]) * scale)
        # The pin centre is 10 LDU below the beam's top face.
        top, bottom = int(5*scale), int(25*scale)
        pen.line([(x-52, top), (x, top), (x, bottom), (x-52, bottom)],
                 fill=draw.GREEN, width=6)
        pen.text((x+14, (top+bottom)//2), '1', font=draw.F(52), anchor='lm', fill=draw.DARK)
        pen.rounded_rectangle((2, 2, width-2, height-2), 14, outline=(120, 200, 165), width=4)
        out = Image.new('RGB', (image.width, image.height + height + 36), 'white')
        out.paste(image)
        out.paste(panel, ((image.width-width)//2, image.height + 18))
        return out

    def service(path, n, frame, info):
        """Show the parts moving out. Short cable ends keep the working area visible."""
        step = frame.step
        removed, delta = info.get('off', ([], [0, 0, 0]))
        old = pieces([i for i in frame.before if i not in removed and not (i == 73 and 'lid' in info)])
        new = [(*part, np.array(delta)) for part in pieces(removed)]
        arrows, tags = list(step.get('arrows', [])), []
        if 'lid' in info:
            # The two children of 95646 are the case and the snap-on lid.
            for name, at in g.lib.refs('95646.dat'):
                item = (Path(name).stem, 71 if name == '99143.dat' else 15, parts[73][2] @ at)
                if name == '99143.dat':
                    new.append((*item, np.array(info['lid'])))
                else:
                    old.append(item)

        for key in step.get('routes', []):
            if 'lid' in info and key in PLATES['battery-loops']['unplug']:
                continue
            route = ROUTES[key]
            _, rings, (_, plug) = keyed_leads.lead(route, parts)
            # Close the cut and use a different mesh for every view.
            cable = keyed_leads.solid(draw, f'droidbot-2-{n}-{key}', None,
                                      leads.cut(rings[-12:]), [plug])
            item = cable, route['colour'], np.eye(4)
            if key in info.get('unplug', []):
                axis, centre = plug[:3, 2], plug[:3, 3]
                new.append((*item, info['gap'] * axis))
                arrows.append((centre + 10 * axis, centre + (info['gap'] - 18) * axis))
                tags.append((route['to'][1], centre, 0, -78, route['colour']))
            elif removed:
                new.append((*item, np.array(delta)))
            else:
                old.append(item)
        draw.step(path, n, old, new, step['eye'], arrows=arrows, tags=tags, boxparts=[])

    for name in selected:
        if name == 'cover':
            path = output / 'cad-covers' / (MODEL + '.png')
            path.parent.mkdir(parents=True, exist_ok=True)
            cover = PLAN['cover']
            shown = pieces(cover['refs']) + [cable(key) for key in ROUTES]
            draw.step(path, None, [], [(*part, np.zeros(3)) for part in shown],
                      cover['eye'], boxparts=[], W=1050, H=900)
            credit(path)
            print(name, flush=True)
            continue
        n = IDS[name]
        frame = FRAMES[n - 1]
        step, info = frame.step, PLATES[name]
        path = output / 'cad-tracked' / (plate(name) + '.png')
        path.parent.mkdir(parents=True, exist_ok=True)
        eye = step['eye']
        if info['kind'] == 'service':
            service(path, n, frame, info)
        elif 'spans' in info:
            image = leads.render(path, n, frame, parts, ROUTES, info)
            if 'latch' in info:
                image = latch_section(image, info)
            image.save(path)
        elif info['kind'] == 'fit':
            if 'pose' in info:
                key, angle, pivot = info['pose']
                part, colour, original = parts[key]
                parts[key] = part, colour, g.rotation(angle, 'x', pivot) @ original
            groups = [(pieces(keys), shift) for keys, shift in frame.pull]
            if info.get('motorPins'):
                # Show the two entries with the hidden mounting rib in section.
                moving, delta = groups[0]
                ends = [m[:3, 3] + delta - (0, 0, 30) for _, _, m in moving]
                holes = [np.array([x, -130, -50]) for x in (50, 90)]
                from socket_marks import Socket
                rings = [(c, [0, 0, 1], Socket(0, '64179', tuple(c), None)) for c in holes]
                image = draw.step(path, n, pieces(frame.before),
                                  [(*part, np.array(delta)) for part in moving], eye,
                                  rings=rings, arrows=list(zip(ends, holes)), boxparts=[])
                if draw.step.hidden:
                    raise ValueError('Hidden motor pin')
            elif info.get('through'):
                # The aligned motor tab conceals the second bore in the frame.
                # Mark the entrance and expose the inner stop in section.
                fixed, shaft = groups
                keys = frame.before + frame.pull[0][0]
                image = through_shaft(path, n, keys, [shaft], eye, info)
            elif 'contacts' in info:
                image = contact_fit(path, n, frame, groups, eye, info)
            elif 'depth' in info and len(info['depth']) == 4 and len(groups) == 1:
                image = through_shaft(path, n, frame.before, groups, eye, info)
            else:
                # Newly selected supports belong to the tray even if stationary.
                fresh = [key for key in frame.before if key in step.get('fixed', ())]
                old = [key for key in frame.before if key not in fresh]
                if fresh:
                    groups = [(pieces(fresh), [0, 0, 0]), *groups]
                image = draw.auto(path, n, pieces(old), groups, eye, boxparts=[],
                                  up=info.get('up', (0,-1,0)),
                                  whole=step.get('whole', False), hand=step.get('arrows', []))
                print(n, name, *draw.REPORT[n], flush=True)
                if draw.REPORT[n][-1]:
                    raise ValueError(f'Hidden targets at step {n}')
            if 'pose' in info:
                parts[key] = part, colour, original
            if 'depth' in info:
                detail = inset_depth(info)
                # Reserve a strip for the section when all corners contain drawing.
                if not draw.inset(image, detail, np.array(image).min(axis=-1) < 250):
                    canvas = Image.new('RGB', (image.width, image.height+detail.height+50), 'white')
                    canvas.paste(image)
                    x, y = (canvas.width-detail.width)//2, image.height+15
                    canvas.paste(detail, (x,y))
                    ImageDraw.Draw(canvas).rounded_rectangle((x-5,y-5,x+detail.width+5,y+detail.height+5),
                                                           12, outline=(120,200,165), width=4)
                    image = canvas
            if info.get('enlarge'):
                # Frame the small pair of upper sockets once, alongside the full fit.
                main = fit_column(image)
                w, h = main.size
                detail = main.crop((w*0.25, h*0.30, w*0.69, h*0.70))
                detail = detail.resize((round(detail.width*2.3), round(detail.height*2.3)), Image.Resampling.LANCZOS)
                image = Image.new('RGB', (w+detail.width+48, h), 'white')
                image.paste(main)
                x, y = w+18, (h-detail.height)//2
                image.paste(detail, (x, y))
                ImageDraw.Draw(image).rectangle((x-4,y-4,x+detail.width+4,y+detail.height+4),
                                                outline=(0,166,109), width=4)
            if 'pins' in info or 'overview' in info:
                if 'pins' in info:
                    beam, *pins = info['pins']
                    detail = draw.auto(path, n, [], [(pieces([beam]), [0, 0, 0]),
                                       (pieces(pins), [0, 62, 0])], [.5, 1, .55],
                                       boxparts=[], W=690, H=500)
                    if draw.REPORT[n][-1]:
                        raise ValueError('Hidden corner pin')
                    # Omit the second step number inside the detail.
                    detail.paste('white', (0, 0, 174, 111))
                else:
                    items = [(*part, True) for part in pieces(info['overview'])]
                    detail = draw.straight(items, info.get('contextEye', [.43, -.65, 1]),
                                           700, 450, up=info.get('up', (0,-1,0)))
                if not draw.inset(image, detail, np.array(image).min(axis=-1) < 250):
                    canvas = Image.new('RGB', (image.width, image.height + detail.height+34), 'white')
                    canvas.paste(image)
                    x, y = (canvas.width-detail.width)//2, image.height+10
                    canvas.paste(detail, (x, y))
                    ImageDraw.Draw(canvas).rectangle((x-4,y-4,x+detail.width+4,y+detail.height+4),
                                                     outline=(0,166,109), width=4)
                    image = canvas
            if info.get('repeat') == 2:
                ImageDraw.Draw(image).text((190, 41), '2×', font=draw.F(56), fill=draw.DARK)
            image.save(path)
        elif info['kind'] == 'seat':
            # At a one-stud gap the four pin tips touch their targets.
            # Show the exact approach, then each receiving face unobstructed.
            (unit, offset), = frame.pull
            new = [(*part, np.array(offset)) for part in pieces(unit)]
            arrows = [([118, -2, -35], [46, -2, -35])]
            image = draw.step(path, n, pieces(frame.before), new, eye, arrows=arrows,
                              W=1500, H=1050, up=(0, 1, 0), boxparts=[])
            rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()]
                    for p, c, m in pieces(frame.before + unit)]
            shifts = np.zeros((len(rows), 3))
            shifts[len(frame.before):] = offset
            mouths = draw.marks(rows, shifts)
            canvas = Image.new('RGB', (1500, 1560), 'white')
            canvas.paste(image)
            for k, angle, x in [(32, [1, .52, .07], 20), (21, [-1, .12, .1], 770)]:
                index = (frame.before + unit).index(k)
                marks = [(c - shifts[index], axis, h) for c, axis, h in mouths
                         if h.row == index and np.dot(axis, angle) > 0]
                print(n, k, marks, flush=True)
                if len(marks) != 2:
                    raise ValueError('Check both entry sockets')
                part, = pieces([k])
                view = draw.step(path, None, [], [(*part, np.zeros(3))], angle,
                                 W=710, H=460, rings=marks, up=(0, 1, 0), boxparts=[])
                if draw.step.hidden:
                    raise ValueError('Obscured ultrasonic mounting socket')
                canvas.paste(view, (x, 1070))
                ImageDraw.Draw(canvas).rounded_rectangle((x-5, 1065, x+715, 1535), 12,
                                                         outline=(120,200,165), width=4)
            canvas.save(path)
        elif info['kind'] == 'raise':
            # Approach the pin tips from underneath. Keep one stud forward
            # until the sensor and the rear pair are both level with the frame.
            offset = np.asarray(info['offset'])
            new = [(*part, offset) for part in pieces(info['unit'])]
            # Only the start of the lead is drawn. The rest waits behind the robot.
            feed = {key: value for key, value in ROUTES['sonar'].items() if key != 'to'} | info['feed']
            new.append(leads.span('feed', feed, parts, 0, feed['shown'], offset))
            arrows = []
            for k in (27, 21):
                point = parts[k][2][:3, 3] + offset
                arrows.append((point, point - (0, offset[1], 0)))
            image = draw.step(path, n, pieces(info['support']), new, eye,
                              up=(0, 1, 0), arrows=arrows, boxparts=[])
            # Hide the near drive motor in the side view to expose the
            # channel below the large frame while the robot is inverted.
            detail = draw.step(path, None, pieces(info['side']), new, (0, .16, 1),
                               up=(0, 1, 0), boxparts=[], W=1500, H=865)
            canvas = Image.new('RGB', (image.width, image.height + detail.height + 26), 'white')
            canvas.paste(image)
            canvas.paste(detail, (0, image.height + 26))
            ImageDraw.Draw(canvas).line((30, image.height + 13, 1470, image.height + 13),
                                        (194, 210, 212), width=3)
            canvas.save(path)
        elif info['kind'] == 'approach':
            # This is a sideways positioning move. No pin enters a hole until
            # the following vertical movement. Keep the full rail together.
            raised = np.asarray(info['raised'])
            side = np.asarray(info['side'])
            new = [(*part, raised + side) for part in pieces(info['unit'])]
            targets = [parts[k][2][:3, 3] + raised for k in (9, 12)]
            arrows = [(p + side, p) for p in targets]
            image = draw.step(path, n, pieces(info['support']), new, eye,
                              arrows=arrows, boxparts=[])
            ImageDraw.Draw(image).text((190, 41), '2×', font=draw.F(56), fill=draw.DARK)
            image.save(path)
        elif info['kind'] == 'rim':
            image = Image.new('RGB', (1500, 805), 'white')
            for i in [0, 1]:
                items = []
                for part, colour, matrix in pieces(step['draw'][:2]):
                    matrix = g.rotation(i * 180, 'x', matrix[:3, 3]) @ matrix
                    items.append((part, colour, matrix, True))
                panel = draw.straight(items, eye, 730, 780)
                image.paste(draw.tick(panel, i == 0), (750*i+10, 15))
            # Show the bush and the loose wheel in order along the shaft.
            stack = info['stack']
            groups = [(pieces(keys), delta) for keys, delta in stack['slide']]
            result = draw.auto(path, n, pieces(stack['base']), groups,
                               stack['eye'], whole=True, boxparts=[], W=1500, H=860)
            if draw.REPORT[n][-1]:
                raise ValueError('Hidden wheel contact')
            print(n, 'wheel stack', *draw.REPORT[n], flush=True)
            canvas = Image.new('RGB', (1500, result.height+image.height+20), 'white')
            canvas.paste(result)
            ImageDraw.Draw(canvas).text((190, 41), '2×', font=draw.F(56), fill=draw.DARK)
            canvas.paste(image, (0, result.height+20))
            canvas.save(path)
        elif info['kind'] == 'orientation':
            image = Image.new('RGB', (1500, 850), 'white')
            for i in [0, 1]:
                items = []
                for part, colour, matrix in pieces(step['draw']):
                    transform = g.rotation(180 * i, 'z', matrix[:3, 3]) @ matrix
                    transform[2, 3] = -100 + (101 if matrix[2, 3] > 0 else -101)
                    items.append((part, colour, transform, True))
                panel = draw.straight(items, eye, 730, 800)
                image.paste(draw.tick(panel, i == 0), (750*i+10,25))
            ImageDraw.Draw(image).line((750, 30, 750, 820), (194, 210, 212), width=3)
            image.save(path)
        else:
            ids = step.get('draw', frame.assembled)
            old, new = pieces(ids), []
            if info["kind"] == "assembled":
                old, new = [], [(*part, np.zeros(3)) for part in old]
            # Cables that are already plugged into the EV3 are faded like the earlier parts.
            wired = [key for f in FRAMES[:n-1] if PLAN['drawings'].get(f.step['id'], {}).get('kind') == 'wiring'
                     for key in f.step['routes'] if ROUTES[key]['to'][0] in f.assembled]
            old += [cable(key) for key in wired if key not in step.get('routes', [])]
            new += [(*cable(key), np.zeros(3)) for key in step.get('routes', [])]
            draw.step(path, n, old, new, eye, boxparts=[], tags=step.get('tags', []))
        credit(path)


def originals(output, selected):
    """Keep the credited originals byte-for-byte for reader and single-step builds."""
    photos = Path('ev3lessons') / MODEL
    for page in sorted(selected):
        path = photos / f'{page}.webp'
        (output / photos).mkdir(parents=True, exist_ok=True)
        (output / path).write_bytes((LESSONS / path).read_bytes())


def check_originals(pdf, output):
    """Render all pages at one scale and compare after equal downsampling."""
    from hashlib import sha256
    from statistics import mean
    from PIL import Image, ImageChops, ImageStat

    digest = 'dae177f0072f1a7d257d7e692ecf7d6641a25cecd49828df9a65724437648042'
    if sha256(pdf.read_bytes()).hexdigest() != digest:
        raise ValueError('Different manual revision. Check the credited source.')
    out = output / 'pdf'
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(['pdftoppm', '-png', '-scale-to', '700', pdf, out / 'p'], check=True)
    errors = []
    for page in range(1, PLAN['reader']['pages'] + 1):
        def normalized(path):
            with Image.open(path) as im:
                return im.convert('RGB').resize((350, 262), Image.Resampling.LANCZOS)
        original = normalized(out / f'p-{page:03}.png')
        webp = normalized(LESSONS / 'ev3lessons' / MODEL / f'{page}.webp')
        errors.append(mean(ImageStat.Stat(ImageChops.difference(original, webp)).mean))
        if errors[-1] > 4:
            raise ValueError(f'Inspect source page {page}: {errors[-1]:.2f} difference')
    print(f'{len(errors)} photos, mean difference {mean(errors):.3f}, maximum {max(errors):.3f} / 255')


def check(output, rendered, public):
    from PIL import Image, ImageChops

    if public != (HERE / 'public.yml').read_text(encoding='utf8'):
        raise ValueError('Rebuild public.yml')
    if MODEL + ':\n' + public not in (LESSONS / 'ev3lessons.yml').read_text(encoding='utf8'):
        raise ValueError('Rebuild the reader with tools/rover_guide.py')
    for name in [*PLATES, 'cover']:
        if name == 'cover':
            relative = Path('cad-covers') / (MODEL + '.png')
        else:
            relative = Path('cad-tracked') / (plate(name) + '.png')
        with Image.open(LESSONS / relative) as reference:
            if reference.info.get('License') != PLAN['reader']['license']:
                raise ValueError(f'Check licence on {relative}')
            if name in rendered:
                with Image.open(output / relative) as candidate:
                    if (candidate.size != reference.size or candidate.info != reference.info
                            or ImageChops.difference(reference, candidate).getbbox()):
                        raise ValueError(f'Review regenerated artwork {relative}')
    for page in range(1, PLAN['reader']['pages'] + 1):
        with Image.open(LESSONS / 'ev3lessons' / MODEL / f'{page}.webp') as photo:
            photo.verify()
    print(len(FRAMES), 'steps,', len(ROWS), 'pieces,', len(ROUTES), 'cables,',
          len(PLATES), 'supplementary illustrations')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build' / MODEL)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--only', help='comma-separated step IDs, numbers, or cover')
    group.add_argument('--images', action='store_true')
    parser.add_argument('--stage', type=Path, help='prepare a routine-check directory')
    parser.add_argument('--manual', type=Path, help='compare every original photo with this source PDF')
    parser.add_argument('--clearance', action='store_true', help='check floor and cable clearances')
    parser.add_argument('--check', action='store_true', help='compare with published data and pictures')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if output in (LESSONS, HERE):
        parser.error('Generate into a separate output directory')
    names, photos = [], set()
    if args.only:
        for field in args.only.split(','):
            if field.isdecimal() and 1 <= int(field) <= len(FRAMES):
                field = FRAMES[int(field) - 1].step['id']
            if field not in IDS and field != 'cover':
                parser.error('Unknown step ' + field)
            if field != 'cover':
                photos.add(PLAN['pages'][field])
            if field in PLATES or field == 'cover':
                names.append(field)
    if args.images:
        names = [*PLATES, 'cover']
        photos = set(range(1, PLAN['reader']['pages'] + 1))
    originals(output, photos)
    if args.manual:
        check_originals(args.manual, output)
    if args.clearance:
        from clearance import clearances
        clearances(ROWS, ROUTES)
    if names:
        render(output, names)
    public = lessons()
    (output / 'public.yml').write_text(public, encoding='utf8')
    if args.stage:
        stage(args.stage, output if args.images else LESSONS)
    if args.check:
        check(output, names, public)


if __name__ == '__main__':
    main()
