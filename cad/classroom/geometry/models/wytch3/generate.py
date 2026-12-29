"""Draw the Wytch3 guide from its identified placements and editable step plan."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from functools import cache, partial
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAD = ROOT / 'cad'
ART = ROOT / 'studio/guides/lessons/cad-tracked'
sys.path[:0] = [str(CAD / 'variants/simple-sugo-standard'), str(CAD / 'variants'), str(CAD)]
from battery_steps import lid_off, load, outwards, unplugged
from step_plan import reader
from generate import select_steps

LANGUAGES = ['EN', 'NB', 'RU', 'DE']
MOULDED = {
    '48989': [((0, y, 10 * z), (0, y, 30 * z)) for y in (-20, 20) for z in (-1, 1)],
    '98568p02': [((0, 0, -20), (0, 0, 0))],
}
BELT = 'belt4544143'
TREAD = '53992'


def row(line):
    from connections import reference
    fields = line.split()
    name, matrix = reference(fields)
    return Path(name).stem, int(fields[1]), matrix


@cache
def local_parts():
    """Add the fitted red band and one whole tread to the parts archive."""
    from assembly import lib, placed
    import draw
    import numpy as np
    archive = lib.text
    own = {BELT + '.dat': (HERE / (BELT + '.dat')).read_text(encoding='utf8'),
           TREAD + '.dat': '0 Technic Tread with 36 Treads'}
    lib.text = lambda name: own.get(name) or archive(name)
    links = [row(line) for line in load(HERE)[1].values() if '53992k0' in line]
    links = [(name + '.dat', matrix) for name, _, matrix in links if matrix[2, 3] < 0]
    if len(links) != 36:
        raise ValueError('Expected one tread of 36 links on the left')
    mesh = np.concatenate([placed(draw.coloured(name)[0], matrix) for name, matrix in links])
    draw.TUBE[TREAD + '.dat'] = mesh, np.full(len(mesh), 16)


def trim(image):
    """Keep a narrow white gutter around all the marks and the parts tray."""
    from PIL import Image, ImageChops
    left, top, right, bottom = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()
    return image.crop((max(0, left - 18), max(0, top - 18),
                       min(image.width, right + 18), min(image.height, bottom + 18)))


def credit(image, path):
    from PIL.PngImagePlugin import PngInfo
    data = PngInfo()
    js = ('console.log(JSON.stringify(require("./studio/guides/cad/credits.cjs")'
          '.texts(process.argv[1]).map(t=>t.toString("latin1"))))')
    for record in json.loads(subprocess.check_output(['node', '-e', js, path.name], cwd=ROOT)):
        data.add_text(*record.split('\0', 1))
    trim(image).save(path, pnginfo=data)


def plate(step):
    return 'wytch3-' + step['id']


def grips(library, rows, moulded=True):
    """Treat pins and axle ends moulded onto a part like separate pins."""
    import numpy as np
    import pull
    from connections import placed
    known = pull.loose_joints(library, rows)
    yield from known
    if not moulded:
        return
    frames = []
    for _, _, position, matrix in rows:
        frame = np.eye(4)
        frame[:3, :3], frame[:3, 3] = np.reshape(matrix, (3, 3)), position
        frames.append(frame)
    for i, row in enumerate(rows):
        for pin in MOULDED.get(row[0], []):
            a, b = placed(np.array(pin, float), frames[i])
            axis = (b - a) / 20
            for k, other in enumerate(rows):
                if k == i:
                    continue
                for ends in library.holes(other[0] + '.dat'):
                    s, e = placed(np.array(ends), frames[k])
                    if (np.linalg.norm(np.cross([s - a, e - a], axis), axis=1).max() < .5
                            and min(max((s - a) @ axis, (e - a) @ axis), 20)
                            - max(min((s - a) @ axis, (e - a) @ axis), 0) > 3):
                        yield i, k, axis, (a, b), (s, e)


@contextmanager
def drawing_views():
    """Use flat leads with keyed plugs, and include the pins moulded onto connectors."""
    import draw
    import numpy as np
    import pull
    from assembly import placed
    from leads import cable_mesh
    local_parts()
    tube, step, marks = draw.tube, draw.step, draw.marks
    pull.loose_joints, aim = pull.joints, pull.pull

    def fitted(name, cable):
        wire, plugs = cable_mesh(cable)
        triangles = np.concatenate([wire, *plugs])
        draw.TUBE[name + '.dat'] = triangles, np.full(len(triangles), 16)
        return name

    def plate(file, number, earlier, new, eye, *, cables=(), **options):
        old, fresh = list(earlier), list(new)
        for i, (lead, colour, first) in enumerate(cables):
            part = fitted(f'cable{number}{i}', lead)
            if first:
                fresh.append((part, colour, np.eye(4), np.zeros(3)))
            else:
                old.append((part, colour, np.eye(4)))
        return step(file, number, old, fresh, eye, **options)

    @cache
    def box(name, *place):
        points = placed(draw.coloured(name + '.dat')[0], np.array(place).reshape(4, 4)).reshape(-1, 3)
        return points.min(axis=0), points.max(axis=0)

    def near(library, rows, moves):
        """Drop arrows between parts on one line that never meet, and the second of two that face each other."""
        moved, arrows = aim(library, rows, moves)
        way = [np.zeros(3) for _ in rows]
        for ids, vector in moves:
            for i in ids:
                way[i] = np.array(vector, float)
        bounds = []
        for (name, _, centre, turn), offset in zip(rows, way, strict=True):
            place = np.eye(4)
            place[:3, :3], place[:3, 3] = np.reshape(turn, (3, 3)), np.add(centre, offset)
            bounds.append(box(name, *place.ravel().tolist()))
        low, high = (np.array(side) for side in zip(*bounds))

        def owner(point, rows):
            rows = np.array(rows)
            gap = np.linalg.norm(np.maximum(0, np.maximum(low[rows] - point, point - high[rows])), axis=1)
            touching = rows[gap < gap.min() + .5]
            return min(touching, key=lambda i: np.prod(high[i] - low[i]))

        kept = []
        for start, end in arrows:
            start, end = np.array(start, float), np.array(end, float)
            # An arrow starts at a part that moves its way and ends at one that moves differently.
            aimed = [i for i, offset in enumerate(way) if offset @ (start - end) > .99 * np.linalg.norm(offset)
                     * np.linalg.norm(start - end) > 0]
            first = owner(start, aimed)
            last = owner(end, [i for i, offset in enumerate(way) if np.linalg.norm(offset - way[first]) > .1])
            if np.linalg.norm(end - start) > np.linalg.norm(way[first] - way[last]) + 1:
                continue
            size = np.prod(high[first] - low[first])
            for k, (a, b, other) in enumerate(kept):
                if np.linalg.norm(a - end) < 12 and np.linalg.norm(b - start) < 12:
                    if size < other:
                        kept[k] = start, end, size
                    break
            else:
                kept.append((start, end, size))
        return moved, [(a, b) for a, b, _ in kept]

    def mouths(rows, shifts):
        pull.joints = grips
        return marks(rows, shifts)

    draw.tube, draw.step, draw.marks, pull.pull = fitted, plate, mouths, near
    try:
        yield
    finally:
        draw.tube, draw.step, draw.marks = tube, step, marks
        pull.joints, pull.pull = pull.loose_joints, aim


def tray(step, items):
    """The band and the tread are one piece each, whatever the model is made of."""
    parts = [items[i][:2] for i in step['refs']]
    links = [p for p in parts if p[0].startswith('53992k0')]
    return [p for p in parts if p not in links] + [(TREAD, 0)] * (len(links) // 36)


def render(plan, parts, frames, numbers, dest, cover):
    import draw
    import numpy as np
    import pull
    draw.PAL[28] = '897d62'  # dark tan, as in tools/drawing/renderer.cjs
    draw.thumb = cache(draw.thumb)
    items = {i: row(line) for i, line in parts.items()}
    dest.mkdir(exist_ok=True, parents=True)
    from leads import lead
    with drawing_views(), TemporaryDirectory(dir=dest) as folder:
        scratch = Path(folder) / 'temp.png'
        routes = {name: (lead(spec, items), spec['colour']) for name, spec in plan['routes'].items()}
        if cover:
            scene = [(*items[i], True) for i in plan['cover']['refs']]
            scene += [(draw.tube('cover-' + name, cable), colour, np.eye(4), True)
                      for name, (cable, colour) in routes.items()]
            credit(draw.straight(scene, plan['cover']['eye'], 1300, 1300), dest / 'wytch3-cover.png')
        for number in numbers:
            frame = frames[number - 1]
            step = frame.step
            earlier = [items[i] for i in frame.before]
            groups, opening = lid_off(step, [([items[i] for i in ids], offset) for ids, offset in frame.pull])
            names = step.get('routes', [])
            fresh = [n for n in names if plan['routes'][n]['first'] == step['id']]
            # A new part that stays in place while others join it is as bright as they are.
            hand = [*step.get('arrows', []), *unplugged(step, routes), *opening]
            opts = dict(boxparts=tray(step, items), tags=step.get('tags', []), W=1280, H=1024,
                        fixed_count=len(step.get('fixed', [])),
                        cables=[(*routes[name], name in fresh or name in step.get('unplug', {})) for name in names])
            print(number, step['id'], flush=True)
            if groups:
                # A part lowered into a gap and then pushed sideways has hand-drawn arrows.
                pull.joints = partial(grips, moulded=not step.get('arrows'))
                with outwards(step):
                    image = draw.auto(scratch, number, earlier, groups, step['eye'],
                                      hand=hand, whole=step.get('whole', False),
                                      view=not step.get('alone'),
                                      arrow_gap=plan['arrowGaps'].get(step['id'], 0), **opts)
                print('Visibility', number, *draw.REPORT[number], flush=True)
                if ('+ second view' in draw.REPORT[number]) != (step['id'] in plan['secondViews']):
                    print('Update secondViews for', step['id'], flush=True)
            elif step.get('whole'):
                image = draw.step(scratch, number, [], [(*item, (0, 0, 0)) for item in earlier],
                                  step['eye'], **opts)
            else:
                image = draw.step(scratch, number, earlier, [], step['eye'], arrows=hand, **opts)
            if fresh:
                lead_tray(image, [plan['routes'][name] for name in fresh])
                for name in fresh:
                    image = frame_detail(image, connector_detail(plan['routes'][name], items))
            detail = step.get('detail', {})
            if detail.get('under'):
                # The same leads from below, where they pass under the frame.
                scene = [(*items[i], False) for i in frame.before]
                scene += [(draw.tube(f'under-{name}', routes[name][0]), routes[name][1], np.eye(4), name in fresh)
                          for name in names]
                image = frame_detail(image, draw.straight(scene, detail['eye'], 900, 640))
            elif detail.get('holes'):
                image = frame_detail(image, hole_view(scratch, earlier, groups, detail))
            elif detail:
                image = frame_detail(image, detail_picture(items, detail))
            credit(image, dest / (plate(step) + '.png'))


def hole_view(file, earlier, units, detail):
    """Mark the holes near one point that receive the units, without the units in front of them."""
    import draw
    import numpy as np
    new = [(part, offset) for unit, offset in units for part in unit]
    rows = [[name, colour, matrix[:3, 3].tolist(), matrix[:3, :3].ravel().tolist()]
            for name, colour, matrix in [*earlier, *(part for part, _ in new)]]
    shifts = np.array([[0, 0, 0]] * len(earlier) + [offset for _, offset in new], float)
    rings = [ring for ring in draw.marks(rows, shifts)
             if ring[2].row < len(earlier) and np.linalg.norm(ring[0] - np.array(detail['near'])) < 40]
    points = (np.array([ring[0] for ring in rings]) @ draw.camera(detail['eye']).T)[:, :2]
    return draw.step(file, None, earlier, [], detail['eye'], rings=rings, W=460, H=350, boxparts=[],
                     focus=(points.min(axis=0) - 24, points.max(axis=0) + 24))


def connector_detail(route, items):
    """Look at each offset latch on approach and again after seating."""
    from PIL import Image, ImageDraw
    import draw
    import numpy as np
    from assembly import shift
    from leads import BRICK, lead, profile
    from flat_cable import surface

    width, height = 294, 246
    panel = Image.new('RGB', (4 * width, height), 'white')
    cable = lead(route, items)
    _, rings = profile(cable)
    for number, (body, pose, run) in enumerate(((route['device'], cable[1][0], rings),
                                                (BRICK, cable[1][1], rings[::-1]))):
        eye = pose[:3, :3] @ route['plugEyes'][number]
        camera = draw.camera(eye)
        scale = width / 100
        for k, pull in enumerate((52, 0)):
            delta = pose[:3, 2] * pull
            origin = pose[:3, 3] + pose[:3, 2] * (pull / 2 + 7)
            start = (camera @ origin)[:2] - np.array([width, height]) / (2 * scale)
            # Follow the lead until the whole ribbon has left the frame, so
            # that no cut end shows and later loops stay out of it.
            flat = ((run + delta) @ camera.T)[..., :2] - start
            outside = np.any(np.all(flat < 0, axis=1)
                             | np.all(flat > np.array([width, height]) / scale, axis=1), axis=1)
            if not outside.any():
                raise ValueError('The lead ends inside the plug detail of port ' + route['port'])
            neck = run[:outside.argmax() + 1]
            neck = surface(neck if not number else neck[::-1])
            label = f"neck-{route['port']}-{number}-{k}"
            draw.TUBE[label + '.dat'] = neck, np.full(len(neck), 16)
            assembly = [(*items[body], False),
                        ('933c01', route['colour'], shift(*delta) @ pose, True),
                        (label, route['colour'], shift(*delta), True)]
            pixels, _ = draw.raster(assembly, eye, width, height, (*start, scale), 2)
            tile = Image.fromarray(pixels.astype('uint8'))
            pen = ImageDraw.Draw(tile)
            if pull:
                a, b = [((camera @ (pose[:3, 3] + pose[:3, 2] * z))[:2] - start) * scale
                        for z in (32, 9)]
                along = (b - a) / np.linalg.norm(b - a)
                side = np.array([-along[1], along[0]])
                pen.line((tuple(a), tuple(b)), width=9, fill='white')
                pen.line((tuple(a), tuple(b - 8 * along)), width=5, fill=draw.GREEN)
                pen.polygon([tuple(b), *(tuple(b - 14 * along + h * side) for h in (-8, 8))],
                            fill=draw.GREEN)
            if number and pull:
                pen.rounded_rectangle((4, 4, 52, 52), 8, fill='white', outline=draw.DARK, width=2)
                pen.text((28, 28), route['port'], anchor='mm', font=draw.F(34), fill=draw.DARK)
            panel.paste(tile, ((2 * number + k) * width, 0))
    pen = ImageDraw.Draw(panel)
    for i in range(1, 4):
        pen.line((i * width, 0, i * width, height), width=5, fill='white' if i % 2 else draw.DARK)
    return panel


def lead_tray(image, routes):
    """Show the number and the length of the leads taken from the box."""
    from PIL import ImageDraw
    import draw
    pen = ImageDraw.Draw(image)
    x = 209
    for route in routes:
        ink = '#' + draw.PAL[route['colour']]
        pen.rounded_rectangle((x, 26, x + 333, 108), 14, fill=(223, 242, 232),
                              outline=(120, 200, 165), width=2)
        pen.line((x + 25, 68, x + 114, 68), fill=ink, width=8)
        for plug in (x + 18, x + 98):
            pen.rounded_rectangle((plug, 58, plug + 25, 78), 3, fill=ink)
        pen.text((x + 141, 67), f"1× {route['cm']} cm", font=draw.F(34), anchor='lm', fill=draw.DARK)
        x += 353


def detail_picture(items, detail):
    """The right and the wrong way round, or a cut that shows how deep a part goes in."""
    import draw
    from assembly import lib, rotation
    from PIL import Image, ImageFilter

    eye = detail['eye']
    if detail['kind'] == 'orientation':
        result = Image.new('RGB', (632, 295), 'white')
        for side in (0, 1):
            turn = rotation(side * detail['angle'], detail['axis'], detail['pivot'])
            example = [(*items[key][:2], turn @ items[key][2] if key in detail['pins'] else items[key][2], True)
                       for key in detail['parts']]
            panel = draw.straight(example, eye, 304, 287)
            draw.tick(panel, not side, xy=(0, 0))
            result.paste(panel, (side * 318 + 6, 4))
        return result

    axle = items[detail['axle']]
    shaft = axle[2][:3, 0]
    if abs(shaft @ eye) > .001:
        raise ValueError('Cutaway must be parallel to the shaft')
    up = (0, 0, 1) if abs(eye[1]) > .9 else (0, -1, 0)
    width, height = detail['size']
    scale = detail['scale']
    x, y = (draw.camera(eye, up) @ axle[2][:3, 3])[:2] + detail['offset']
    box = x - width / (2 * scale), y - height / (2 * scale), scale

    def image(scene):
        pixels, mask = draw.raster(scene, eye, width, height, box, 2, up)
        return Image.fromarray(pixels.astype('uint8')), Image.fromarray(255 * mask.astype('uint8'))

    # Project the installed axle through the opaque receiver with the same
    # scale, centre and axes as the surrounding faces.
    section, _ = image([(*items[k], False) for k in detail['parts']])
    layers = []
    if detail['hub']:
        motor, _, frame = items[detail['motor']]
        offset = next(m for n, m in lib.refs(motor + '.dat') if n == detail['hub'] + '.dat')
        layers.append((detail['hub'], 4, frame @ offset, True))
    layers += [(*items[k], True) for k in detail['pins'] + [detail['axle']]]
    for entry in layers:
        surface, mask = image([entry])
        edge = mask.filter(ImageFilter.MaxFilter(7))
        section.paste((62, 76, 86), (0, 0, width, height), edge.resize(section.size, Image.LANCZOS))
        section.paste(surface, mask=mask.resize(section.size, Image.LANCZOS))
    return section


def frame_detail(image, picture):
    from PIL import Image, ImageDraw
    import draw
    import numpy as np
    if draw.inset(image, picture, np.any(np.asarray(image) < 248, axis=2)):
        return image
    # Reserve space when nothing else is free: beside a tall plate, otherwise below it.
    w, h = image.size
    if h + picture.height > 1.2 * w:
        page = Image.new('RGB', (w + picture.width + 40, max(h, picture.height + 140)), 'white')
        page.paste(image, (0, (page.height - h) // 2 if h < page.height - 200 else 0))
        x, y = w + 16, (page.height - picture.height) // 2
        page.paste(picture, (x, y))
        ImageDraw.Draw(page).rounded_rectangle((x - 4, y - 4, x + picture.width + 4, y + picture.height + 4), 12,
                                               outline=(120, 200, 165), width=4)
        return page
    page = Image.new('RGB', (max(w, picture.width + 40), h + picture.height + 32), 'white')
    page.paste(image, ((page.width - w) // 2, 0))
    x = (page.width - picture.width) // 2
    page.paste(picture, (x, h + 12))
    ImageDraw.Draw(page).rounded_rectangle((x - 4, h + 8, x + picture.width + 4,
                                            h + 16 + picture.height), 12,
                                           outline=(120, 200, 165), width=4)
    return page


def guide(plan, parts):
    data = reader(plan, parts)
    for step, item in zip(plan['steps'], data['steps'], strict=True):
        counts = Counter()
        for token in item['parts'].split():
            name, quantity = token.split(':')
            counts[TREAD + '-0' if name.startswith(TREAD) else name] += int(quantity)
        if TREAD + '-0' in counts:
            counts[TREAD + '-0'] //= 36
        item['id'] = step['id']
        item['parts'] = dict(counts)
        item['page'] = plan['sourcePages'].get(step['id'])
        item['pictures'] = ['../../../../../studio/guides/lessons/cad-tracked/' + plate(step) + '.png']
    return data


def packed(value):
    return json.dumps(value, ensure_ascii=False)


def lesson(plan, data):
    """The chapters of the online reader. It adds the redraw credit and the licence itself."""
    bylines = [text.partition('EV3Lessons.com')[0] + 'EV3Lessons.com' for text in data['credit']]
    lines = ['wytch3:', '  credit: ' + packed(bylines), '  license: ' + data['license'],
             '  pages: 97', '  cover: ' + data['cover'], '  actionLines: true', '  chapters:']
    for i, (step, spec) in enumerate(zip(data['steps'], plan['steps'], strict=True), 1):
        if str(i) in plan['chapters']:
            lines.extend(['    - title: ' + packed(plan['chapters'][str(i)]), '      steps:'])
        hints = ['added'] * bool(spec['refs'] or spec.get('join'))
        if i == 1:
            hints.append('rings')
        if step['id'] in plan['secondViews']:
            hints.append('secondView')
        lines.append('        - plate: ' + plate(step))
        if step['page']:
            lines.append('          page: ' + str(step['page']))
        lines.extend(['          hint: ' + packed(' '.join(hints)),
                      '          text: ' + packed(step['text'])])
    return '\n'.join(lines) + '\n'


def stock(data):
    import csv
    from io import StringIO
    counts = Counter()
    for step in data['steps']:
        counts.update(step['parts'])
    out = StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['LDraw', 'Colour', 'Quantity'])
    for key in sorted(counts):
        writer.writerow([*key.rsplit('-', 1), counts[key]])
    return out.getvalue()


def manual(plan, data):
    art = '../../../../../studio/guides/lessons/cad-tracked/'
    lines = ['# Wytch3', '', f'![Wytch3]({art}{data["cover"]}.png)', '',
             f'[{data["designer"]} · EV3Lessons]({data["source"]}) · [CC BY-NC-SA 4.0]({data["license"]}) · '
             '[LDraw](model.ldr) · [Parts](stock.csv) · [Sources and recipe](CREDITS.md)', '']
    for lang, code in enumerate(LANGUAGES):
        needs = ' · '.join(text[lang] for text in data['needs'])
        lines += [f'**{code}** · {data["intro"][lang]}', '', needs + '. ' + ' '.join(t[lang] for t in data['swap']), '',
                  data['view'][lang], '', data['credit'][lang], '']
    for i, (step, spec) in enumerate(zip(data['steps'], plan['steps'], strict=True), 1):
        if str(i) in plan['chapters']:
            lines += ['## ' + ' · '.join(plan['chapters'][str(i)]), '']
        page = plan['chassisPages'].get(step['id'])
        source = (f' · [LEGO {page}]({plan["chassisSource"]}#page={page})' if page else
                  f' · [PDF {step["page"]}]({data["source"]}#page={step["page"]})' if step['page'] else '')
        lines += [f'### {i}{source}', '', f'![{i} · {step["id"]}]({step["pictures"][0]})', '']
        leads = [route for route in plan['routes'].values() if route['first'] == step['id']]
        parts = [f'{n} × `{name}`' for name, n in step['parts'].items()]
        parts += [f'1 × {route["cm"]} cm · {route["port"]}' for route in leads]
        if parts:
            lines += [' · '.join(parts), '']
        for code, caption in zip(LANGUAGES, step['text'], strict=True):
            lines += [f'**{code}**', ''] + [f'{n}. {t}' for n, t in enumerate(caption.splitlines(), 1)] + ['']
    return '\n'.join(lines)


def bundle(where, plan, data, parts):
    """Write the parts library and the stepped model with its reader for the shared checks.

    The checks look for plan.json and joint-exceptions.json beside a model in a folder called models.
    """
    from shutil import copyfile
    model = where / 'models' / HERE.name
    model.mkdir(exist_ok=True, parents=True)
    lines = [line for line in (HERE / 'model.ldr').read_text(encoding='utf8').splitlines()[:4]]
    steps = []
    for spec, step, raw in zip(plan['steps'], data['steps'], reader(plan, parts)['steps'], strict=True):
        if steps:
            lines.append('0 STEP')
        for key in spec['refs']:
            lines.extend([f'0 !BRICKSTUDIO ID {key}', parts[key]])
        picture = plate(spec) + '.png'
        copyfile(ART / picture, model / picture)
        tokens = (token.split(':') for token in raw['parts'].split())
        steps.append({**step, 'parts': {name: int(n) for name, n in tokens}, 'pictures': [picture]})
    # The checks read every part from one archive. Pass this one with --library.
    copyfile(ROOT / 'ldraw/used-parts.zip', where / 'library.zip')
    with ZipFile(where / 'library.zip', 'a') as archive:
        archive.write(HERE / (BELT + '.dat'), f'ldraw/parts/{BELT}.dat')
    copyfile(HERE / 'plan.json', model / 'plan.json')
    # The notes count the placements as model.ldr lists them. The stepped model has its own order.
    saved, order = list(parts), [key for spec in plan['steps'] for key in spec['refs']]
    notes = json.loads((HERE / 'joint-exceptions.json').read_text(encoding='utf8'))
    for note in notes:
        numbers = [order.index(saved[number - 1]) + 1 for number in note['placements']]
        note['placements'] = sorted(numbers) if note['finding'] == 'overlap' else numbers
    (model / 'joint-exceptions.json').write_text(json.dumps(notes, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    (model / 'model.ldr').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (model / 'reader.json').write_text(packed({**data, 'steps': steps}) + '\n', encoding='utf8')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify the saved guide and picture set')
    parser.add_argument('--images', action='store_true', help='draw the cover and all pictures, or those named by --only')
    parser.add_argument('--only', help='draw these step numbers, ranges or stable IDs')
    parser.add_argument('--output', type=Path, help='preview folder instead of the saved pictures')
    parser.add_argument('--bundle', type=Path, help='write the step model and reader for routine.py')
    args = parser.parse_args()
    plan, parts, frames = load(HERE)
    data = guide(plan, parts)
    if args.images or args.only:
        numbers = (select_steps(args.only, len(frames), {s['id']: n for n, s in enumerate(plan['steps'], 1)})
                   if args.only else range(1, len(frames) + 1))
        render(plan, parts, frames, numbers, args.output or ART, args.images)
        if args.output:
            return
    if args.bundle:
        bundle(args.bundle, plan, data, parts)
    book, needs = ART.parent / 'ev3lessons.yml', ART.parent / 'needs.yml'
    chapters, notes = book.read_text(encoding='utf8'), needs.read_text(encoding='utf8')
    start = chapters.index('\nwytch3:\n') + 1
    end = chapters.index('\n\nseesaw:\n', start)
    # The overview takes its battery lines from batteries.yml, only BUILD.md names the battery here.
    equipment = ('wytch3:\n  base:\n' + ''.join(f'    - {packed(line)}\n' for line in data['needs'] if '95656' not in line[0])
                 + '  alternatives:\n' + ''.join(f'    - {packed(line)}\n' for line in data['swap']))
    docs = {
        HERE / 'stock.csv': stock(data),
        HERE / 'BUILD.md': manual(plan, data),
        HERE / 'reader.json': json.dumps(data, indent=2, ensure_ascii=False) + '\n',
        book: chapters[:start] + lesson(plan, data) + chapters[end + 1:],
        needs: re.sub(r'(?m)^wytch3:.*\n(?:[ ].*\n)*', lambda _: equipment, notes),
    }
    for path, text in docs.items():
        if not args.check:
            path.write_text(text, encoding='utf8', newline='\n')
        elif path.read_text(encoding='utf8') != text:
            raise ValueError('Stale guide: ' + str(path))
    if args.check:
        from PIL import Image
        expected = {plate(step) for step in plan['steps']} | {data['cover']}
        if {p.stem for p in ART.glob('wytch3-*.png')} != expected:
            raise ValueError('Regenerate the Wytch3 picture set')
        for name in sorted(expected):
            with Image.open(ART / (name + '.png')) as image:
                if not image.info.get('Source', '').startswith(data['source']) or image.info.get('License') != data['license']:
                    raise ValueError('Missing source or licence on ' + name)
                image.verify()
    print(len(frames), 'steps,', len(parts), 'placements')


if __name__ == '__main__':
    main()
