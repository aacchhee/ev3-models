"""Draw the COR3 adaptation from its identified placements and editable step plan."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
from itertools import count
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAD = ROOT / 'cad'
ART = ROOT / 'studio/guides/lessons/cad-tracked'
sys.path[:0] = [str(CAD / 'variants/simple-sugo-standard'), str(CAD / 'variants'), str(CAD)]
from step_plan import load, reader
from generate import select_steps
import battery_view

# Steps with this `optional` number form the last section. 1 to 3 are the tools.
BATTERIES = 4
BATTERY_HINTS = {'battery-unplug': 'corCable corPorts', 'battery-button-beam': 'takeOff',
                 'battery-colour-beam': 'takeOff', 'battery-lift': 'fromBehind takeOff',
                 'battery-open': '', 'battery-close': 'fromBehind added'}


def row(line):
    from connections import reference
    fields = line.split()
    name, matrix = reference(fields)
    return Path(name).stem, int(fields[1]), matrix


def trim(image):
    """Keep a narrow white gutter around all the marks and close wide empty bands."""
    from PIL import Image, ImageChops
    import numpy as np
    difference = ImageChops.difference(image, Image.new('RGB', image.size, 'white'))
    left, top, right, bottom = difference.getbbox()
    image = image.crop((max(0, left - 18), max(0, top - 18),
                        min(image.width, right + 18), min(image.height, bottom + 18)))
    pixels = np.asarray(image)
    since = np.arange(len(pixels))
    inked = np.any(pixels < 255, axis=(1, 2))
    since -= np.maximum.accumulate(np.where(inked, since, 0))
    return Image.fromarray(pixels[since <= 40])


def credit(image, path):
    from PIL.PngImagePlugin import PngInfo
    data = PngInfo()
    js = 'console.log(JSON.stringify(require("./studio/guides/cad/credits.cjs").texts(process.argv[1]).map(t=>t.toString("latin1"))))'
    for record in json.loads(subprocess.check_output(['node', '-e', js, path.name], cwd=ROOT)):
        data.add_text(*record.split('\0', 1))
    trim(image).save(path, pnginfo=data)


def plate(step):
    return 'cor3-' + step['id']


@contextmanager
def drawing_views():
    """Use fitted plugs, separate cable trays and actual socket depths for COR3."""
    import draw
    import numpy as np
    import pull
    import socket_marks
    from assembly import lib, placed
    from leads import cable_mesh
    tube, step, marks = draw.tube, draw.step, draw.marks
    serial = count()

    def bores(rows, shifts):
        # Mark the actual keyed bore. Moving its cross onto the outer rim
        # hides the wheel-to-axle arrow in the two wheel fitting views.
        return socket_marks.marks(lib, rows, shifts, pull.joints(lib, rows))

    def fitted(name, cable):
        wire, plugs = cable_mesh(cable)
        triangles = np.concatenate([wire, *plugs])
        # draw keeps the first mesh it meets under a name.
        known = draw.TUBE.get(name + '.dat')
        if known is not None and not np.array_equal(known[0], triangles):
            raise ValueError(f'Two shapes for {name}')
        draw.TUBE[name + '.dat'] = triangles, np.full(len(triangles), 16)
        return name

    def plate(file, number, earlier, new, eye, *, cables=(), flush_axle=None, **options):
        # COR3 counts and labels its leads in its own tray. Pass the fitted
        # meshes as coloured objects, including the two plugs on each lead.
        objects = list(new)
        earlier = list(earlier)
        for route, colour, pale in cables:
            part = fitted(f'cable{next(serial)}', route)
            if pale:
                earlier.append((part, colour, np.eye(4)))
            else:
                objects.append((part, colour, np.eye(4), np.zeros(3)))
        if flush_axle is not None:
            # Coaxial but separate joints. A beam cannot slide onto an end
            # that stops flush inside the preceding beam.
            part, _, matrix = flush_axle
            ends = placed(np.array(lib.pin_axis(part + ".dat")), matrix)
            arrows = options['arrows']
            keep = [a for a in arrows if np.linalg.norm(ends - a[1], axis=1).min() > 3]
            if len(keep) != 6 or len(arrows) != 7:
                raise ValueError('Check both pairs of fork pins and both free front holes')
            options['arrows'] = keep
        return step(file, number, earlier, objects, eye, **options)

    draw.tube, draw.step, draw.marks = fitted, plate, bores
    try:
        yield
    finally:
        draw.tube, draw.step, draw.marks = tube, step, marks


def render(plan, parts, frames, numbers, dest, cover):
    import numpy as np
    import draw
    from PIL import Image
    draw.thumb = __import__('functools').cache(draw.thumb)
    items = parts_upright = {i: row(line) for i, line in parts.items()}
    dest.mkdir(exist_ok=True, parents=True)
    from leads import lead
    with drawing_views(), TemporaryDirectory(dir=dest) as folder:
        scratch = Path(folder) / 'temp.png'
        if cover:
            spec = plan['cover']
            scene = [(*items[i], True) for i in spec['refs']]
            for name in spec['routes']:
                part = draw.tube('cover-' + name, lead(plan['routes'], name, items))
                scene.append((part, plan['routes'][name]['colour'], np.eye(4), True))
            image = draw.straight(scene, spec['eye'], 1500, 1100)
            credit(image, dest / 'cor3-adapted.png')
        for number in numbers:
            frame = frames[number - 1]
            items = parts_upright
            if frame.step.get('optional') == BATTERIES:
                items = battery_view.with_lid(items)
            roll = turned(plan, frame.step['id'])
            if roll is not None:
                items, frame = rolled(items, frame, roll)
            step = frame.step
            earlier = [items[i] for i in frame.before]
            groups = [([items[i] for i in ids], offset) for ids, offset in frame.pull]
            routes = plan['routes']
            cables, tray = [], []
            unrolled = {i: offset for group, offset in frames[number - 1].pull for i in group}
            # A lead that this one has to cross stays in the picture, pale like the build.
            for name in plan['crossed'].get(step['id'], []):
                part = draw.tube('crossed-' + name, lead(routes, name, parts_upright))
                earlier.append((part, routes[name]['colour'], np.eye(4)))
            fixed = step.get('fixedRoutes', [])
            if not set(fixed) <= set(step.get('routes', [])):
                raise ValueError('Faded leads must be among the routes of ' + step['id'])
            for name in step.get('routes', []):
                spec = routes[name]
                main = routes[spec['lead']] if 'lead' in spec else spec
                cable = lead(routes, name, parts_upright, unrolled.get(main['device'], (0, 0, 0)))
                cable = cable if roll is None else rolled_lead(cable, roll)
                # Leads that are plugged in and not touched here are pale like the build.
                cables.append((cable, main['colour'], name in fixed))
                if spec.get('first') == step['id']:
                    tray.append(spec)
            opts = dict(boxparts=[items[i][:2] for i in step['refs']], cables=cables,
                        tags=step.get('tags', []), W=1280, H=1024)
            if step['id'] == 'sensor-fork':
                # Axle 22 ends in 183. Only the two pins project into 185.
                opts['flush_axle'] = items[22]
            print(number, step['id'], flush=True)
            if groups:
                image = draw.auto(scratch, number, earlier, groups, step['eye'],
                                  hand=step.get('arrows', []), whole=step.get('whole', False),
                                  view=not step.get('alone'), halves=step.get('halves', False), **opts)
                print('Visibility', number, *draw.REPORT[number], flush=True)
            elif step['id'] in plan['apart']:
                spec = plan['apart'][step['id']]
                image = draw.step(scratch, number, earlier, battery_view.moved(items, spec),
                                  step['eye'], arrows=spec['arrows'], **opts)
            elif step['id'] == 'battery-open':
                pieces, arrows = battery_view.opened(items)
                image = draw.step(scratch, number, [], pieces, step['eye'], arrows=arrows, **opts)
            elif step.get('whole') and (step.get('optional') or step['id'] == 'start-here'):
                # The final inspection shows the actual colour of the completed build.
                assembled = [(*item, (0, 0, 0)) for item in earlier]
                image = draw.step(scratch, number, [], assembled, step['eye'], **opts)
            else:
                image = draw.step(scratch, number, earlier, [], step['eye'], **opts)
                lead_tray(image, tray)
            if not step.get('optional'):
                image = base_details(image, items, frame, plan)
            else:
                image = decorate(image, items, step)
            connections = [name for name in step.get('routes', [])
                           if routes[name].get('first') == step['id'] or step['id'].startswith('wire-')]
            if connections:
                image = frame_detail(image, connector_detail(routes, connections, items))
            if step['id'] in ('first-side-and-rear-shaft', 'rear-lugs'):
                image = frame_detail(image, turn_over(items, frame.before, roll))
            if step['id'] == 'start-here':
                image = frame_detail(image, changeover(items))
            if step['id'].endswith('-launch'):
                image = frame_detail(image, button_panel(items[161]))
            if step['id'] == 'battery-unplug':
                image = frame_detail(image, battery_view.unplugged(routes, items))
            credit(image, dest / (plate(step) + '.png'))


def turned(plan, name):
    """The roll over the long axis, front still ahead, in which a step is built.

    Some steps have the base upside down. While the drives are joined the first
    one lies on its outer face, so that everything else is set down on top of it.
    """
    from assembly import rotation
    degrees = 180 if name in plan['upsideDown'] else 90 if name in plan['lying'] else 0
    return rotation(degrees, 'z', [0, 0, 0]) if degrees else None


def rolled(items, frame, roll):
    """Turn a step. The plan keeps placements, pulls, arrows and cameras upright."""
    def turn(vector):
        return [float(x) for x in roll[:3, :3] @ vector]

    step = {**frame.step, 'eye': turn(frame.step['eye'])}
    if 'arrows' in step:
        step['arrows'] = [[turn(point) for point in arrow] for arrow in step['arrows']]
    if 'tags' in step:
        step['tags'] = [[name, turn(point), *rest] for name, point, *rest in step['tags']]
    if 'eye' in step.get('detail', {}):
        step['detail'] = {**step['detail'], 'eye': turn(step['detail']['eye'])}
    parts = {i: (part, colour, roll @ m) for i, (part, colour, m) in items.items()}
    return parts, replace(frame, step=step, pull=[(ids, turn(v)) for ids, v in frame.pull])


def rolled_lead(cable, roll):
    points, ends = cable
    return points @ roll[:3, :3].T, tuple(roll @ pose for pose in ends)


def turn_over(items, keys, turn):
    """The base before and after it is rolled over, seen from the rear."""
    import draw
    import numpy as np
    from PIL import Image, ImageDraw

    panel = Image.new('RGB', (1120, 390), 'white')
    for x, roll in ((0, np.linalg.inv(turn)), (640, None)):
        scene = [(part, colour, m if roll is None else roll @ m, True)
                 for part, colour, m in (items[k] for k in keys)]
        panel.paste(draw.straight(scene, [.42, -.5, -1], 480, 390), (x, 0))
    pen = ImageDraw.Draw(panel)
    pen.arc((505, 130, 615, 240), 180, 360, fill=draw.DARK, width=9)
    pen.polygon([(610, 222), (590, 182), (631, 182)], fill=draw.DARK)
    return panel


def changeover(items):
    """At a tool change remove the two collector bars before its arms.

    The numbers are those of the caption lines. Line 3 has a view before and after.
    """
    from assembly import shift
    from PIL import Image, ImageDraw
    import draw

    panel = Image.new('RGB', (1180, 398), 'white')
    pen = ImageDraw.Draw(panel)
    for n in range(3):
        if n == 0:
            scene = [(*items[k], False) for k in range(201, 225)]
            for k, delta in [(225, (0, 78, 52)), (226, (0, 151, 101))]:
                part, colour, m = items[k]
                scene.append((part, colour, shift(*delta) @ m, True))
            eye = [.35, .98, -1]
        else:
            scene = [(*items[66], True), (*items[64], False)]
            for k in range(201, 213):
                part, colour, m = items[k]
                scene.append((part, colour, shift(-98 if n == 2 else 0, 0, 0) @ m, n == 2))
            eye = [-.4, -.97, -.74]
        x = 394*n
        panel.paste(draw.straight(scene, eye, 390, 342), (x, 48))
        if n < 2:
            pen.text((x+18, 2), str(n+2), font=draw.F(43), fill=draw.DARK)
    pen.line((742, 34, 818, 34), width=9, fill=draw.DARK)
    pen.polygon([(842, 34), (815, 19), (815, 49)], fill=draw.DARK)
    return panel


def button_panel(brick):
    """Show the stock EV3 keypad upright, looking straight at its face."""
    import draw
    import numpy as np
    from PIL import ImageDraw

    part, colour, _ = brick
    image = draw.straight([(part, colour, np.eye(4), True)], [0, -1, 0], 640, 400, up=(0, 0, 1))
    pen = ImageDraw.Draw(image)
    for name, x, y, dx, ink in [('Back', 253, 200, -1, '#C42B27'), ('Enter', 320, 253, 1, '#077258')]:
        end = 157 if dx < 0 else 481
        pen.ellipse((x-28, y-28, x+28, y+28), width=5, outline=ink)
        pen.line([(x + 28*dx, y), (end, y)], width=5, fill=ink)
        pen.text((end + dx*9, y), name, font=draw.F(38), fill=ink, anchor='rm' if dx < 0 else 'lm')
    return image


def connector_detail(routes, names, items):
    """Look at each offset latch on approach and again after seating."""
    from PIL import Image, ImageDraw
    import draw
    import numpy as np
    from assembly import shift
    from leads import lead, profile
    from flat_cable import surface

    width, height = (294, 246) if len(names) == 2 else (407, 320)
    panel = Image.new('RGB', (2 * width * len(names), height), 'white')
    for number, name in enumerate(names):
        device = 'lead' in routes[name]
        route = routes[routes[name]['lead']] if device else routes[name]
        body = route['device'] if device else 161
        cable = lead(routes, name, items)
        pose = cable[1][0 if device else -1]
        _, rings = profile(cable)
        if not device:
            rings = rings[::-1]
        # A view across the latch side shows both the flexible tab and
        # the cable entry. The two panels use the same direction. Where the
        # lead would cross its own plug, the plan looks from the other side.
        eye = pose[:3, :3] @ routes[name].get('plugEye', [1.2, 1.1, 1.])
        camera = draw.camera(eye)
        scale = width / 100
        for k, pull in enumerate((52, 0)):
            delta = pose[:3, 2] * pull
            origin = pose[:3, 3] + pose[:3, 2] * (pull / 2 + 7)
            start = (camera @ origin)[:2] - np.array([width, height]) / (2 * scale)
            # Follow the lead from its plug until the whole ribbon has left the
            # frame, so that no cut end shows and later loops stay out of it.
            flat = ((rings + delta) @ camera.T)[..., :2] - start
            outside = np.any(np.all(flat < 0, axis=1)
                             | np.all(flat > np.array([width, height]) / scale, axis=1), axis=1)
            if not outside.any():
                raise ValueError('The lead ends inside the plug detail of ' + name)
            neck = rings[:outside.argmax() + 1]
            neck = surface(neck if device else neck[::-1])
            label = f'neck-{name}-{k}'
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
                pen.rounded_rectangle((4, 4, 52, 52), 8, fill='white', outline=draw.DARK, width=2)
                pen.text((28, 28), route['port'], anchor='mm', font=draw.F(34), fill=draw.DARK)
            panel.paste(tile, ((2 * number + k) * width, 0))
    pen = ImageDraw.Draw(panel)
    for i in range(1, 2 * len(names)):
        pen.line((i * width, 0, i * width, height), width=5, fill='white' if i % 2 else draw.DARK)
    return panel


def lead_tray(image, routes):
    """Use the trace colours to identify the loose leads at first connection."""
    from PIL import ImageDraw
    import draw
    batches = {}
    for route in routes:
        if 'cm' in route:
            batches.setdefault(route['cm'], []).append(route['colour'])
    pen = ImageDraw.Draw(image)
    x = 209
    for length, colours in batches.items():
        pen.rounded_rectangle((x, 26, x + 333, 108), 14, fill=(223, 242, 232),
                              outline=(120, 200, 165), width=2)
        for n, colour in enumerate(colours):
            y = 68 + 31 * n - 15 * (len(colours) - 1)
            ink = '#' + draw.PAL[colour]
            pen.line((x + 25, y, x + 114, y), fill=ink, width=8)
            for plug in (x + 18, x + 98):
                pen.rounded_rectangle((plug, y - 10, plug + 25, y + 10), 3, fill=ink)
        pen.text((x + 141, 67), f'{len(colours)}× {length} cm',
                 font=draw.F(34), anchor='lm', fill=draw.DARK)
        x += 353


def detail_picture(items, detail):
    """A common projection for the fitted support, hub and exposed section."""
    import numpy as np
    import draw
    from assembly import lib, rotation, shift
    from PIL import Image, ImageDraw, ImageFilter

    eye = detail['eye']
    axes = detail['parts']
    if 'battery' in detail:
        # The grey pack under its well. The view beside it shows the pack seated.
        brick, colour, matrix = items[detail['battery']]
        scene = []
        for name, local in lib.refs(brick + '.dat'):
            pack = name == '95656.dat'
            m = shift(0, detail['drop'], 0) @ matrix @ local if pack else matrix @ local
            scene.append((Path(name).stem, 71 if pack else colour, m, pack))
        panel = draw.straight(scene, eye, 316, 456)
        lo, hi = draw.frame(scene, eye)
        zoom = min(286 / (hi[0] - lo[0]), 426 / (hi[1] - lo[1]))
        (x, low), (_, high) = [((draw.camera(eye) @ point)[:2] - (lo + hi) / 2) * zoom + [158, 228]
                               for point in detail['arrow']]
        pen = ImageDraw.Draw(panel)
        pen.line((x, low, x, high + 24), fill=draw.GREEN, width=8)
        pen.polygon([(x, high), (x - 13, high + 30), (x + 13, high + 30)], fill=draw.GREEN)
        return panel
    if 'shaft' in detail:
        # Looking into the sleeve from the button side. Project the actual
        # cross orientation, with the long arm represented by its centreline.
        shaft = items[detail['shaft']]
        angle = detail['angle']
        panel = Image.new('RGB', (554, 276), 'white')
        panel.paste(draw.straight([(*shaft, True)], eye, 240, 240), (6, 18))
        d = ImageDraw.Draw(panel)
        direction = draw.camera(eye) @ shaft[2][:3, 1]
        if not np.isclose(np.degrees(np.arctan2(-direction[0], direction[1])), angle, atol=.01):
            raise ValueError('Startup indicator differs from sleeve')
        for axis in (direction[:2], direction[1::-1] * [1, -1]):
            line = [tuple([126, 138] + a * axis) for a in (-81, 81)]
            d.line(line, fill='white', width=20)
            d.line(line, fill=draw.GREEN, width=13)
        x, y = 447, 25
        d.line(((x, y), (x, 254)), fill=(140, 154, 166), width=4)
        d.line(((x, y), tuple([x, y] + direction[:2] * 253)), fill=draw.GREEN, width=13)
        d.ellipse((x-12, y-12, x+12, y+12), fill=draw.DARK)
        d.arc((x-136, y-136, x+136, y+136), 90, 90 + angle, fill=draw.DARK, width=4)
        d.text((421, 194), f'{round(angle)}°', font=draw.F(36), anchor='mm', fill=draw.DARK)
        return panel
    if detail['kind'] == 'orientation':
        result = Image.new('RGB', (632, 295), 'white')
        for side in (0, 1):
            transform = rotation(side * detail['angle'], detail['axis'], detail['pivot'])
            example = []
            for key in axes:
                part, colour, matrix = items[key]
                if key in detail['pins']:
                    matrix = transform @ matrix
                example.append((part, colour, matrix, True))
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
    centre = draw.camera(eye, up) @ axle[2][:3, 3]
    x, y = centre[:2] + detail['offset']
    box = x - width / (2 * scale), y - height / (2 * scale), scale

    def image(scene):
        pixels, mask = draw.raster(scene, eye, width, height, box, 2, up)
        return Image.fromarray(pixels.astype('uint8')), Image.fromarray(255 * mask.astype('uint8'))

    # Project the installed axle through the opaque receiver, using precisely
    # the same scale, centre and axes as the surrounding faces.
    section, _ = image([(*items[k], False) for k in axes])
    layers = []
    if detail['hub']:
        motor, _, frame = items[detail['motor']]
        hub = detail['hub']
        offset = next(m for n, m in lib.refs(motor + '.dat') if n == hub + '.dat')
        layers.append((hub, 4, frame @ offset, True))
    layers += [(*items[k], True) for k in detail['pins'] + [detail['axle']]]
    for entry in layers:
        surface, mask = image([entry])
        edge = mask.filter(ImageFilter.MaxFilter(7))
        section.paste((62, 76, 86), (0, 0, width, height), edge.resize(section.size, Image.LANCZOS))
        section.paste(surface, mask=mask.resize(section.size, Image.LANCZOS))
    return section


def decorate(image, items, step):
    if 'detail' not in step:
        return image
    if step['id'].endswith('-angle'):
        from tool_view import angle_view, place_mark, start_mark
        image = place_mark(image, start_mark(items, step))
        picture = angle_view(items, step)
    else:
        picture = detail_picture(items, step['detail'])
        if step['id'].endswith('-mount'):
            from tool_view import mounting
            picture = mounting(picture, items, step['detail']['motor'])
    return frame_detail(image, picture)


def frame_detail(image, picture):
    from PIL import Image, ImageDraw
    import draw
    import numpy as np
    if draw.inset(image, picture, np.any(np.asarray(image) < 248, axis=2)):
        return image
    # Reserve space below the plate when the second camera fills the margin.
    w, h = image.size
    h = min(h, int(np.flatnonzero(np.any(np.asarray(image) < 248, axis=(1, 2)))[-1]) + 19)
    page = Image.new('RGB', (w, h + picture.height + 32), 'white')
    page.paste(image.crop((0, 0, w, h)))
    x = (w - picture.width) // 2
    page.paste(picture, (x, h + 12))
    ImageDraw.Draw(page).rounded_rectangle((x - 4, h + 8, x + picture.width + 4,
                                            h + 16 + picture.height), 12,
                                           outline=(120, 200, 165), width=4)
    return page


def beside(image, pack, leads):
    """The plate and its three small views in one wide page."""
    from PIL import Image, ImageDraw

    # draw.auto leaves the plate on the left and its second camera in this box.
    under = image.crop((704, 232, 1256, 792)).resize((449, 456), Image.LANCZOS)
    page = Image.new('RGB', (1510, 1024), 'white')
    page.paste(image.crop((0, 0, 700, 1024)))
    pen = ImageDraw.Draw(page)
    for panel, x, y in ((under, 710, 24), (pack, 1174, 24), (leads, 710, 506)):
        page.paste(panel, (x, y))
        pen.rounded_rectangle((x - 4, y - 4, x + panel.width + 4, y + panel.height + 4), 14,
                              outline=(120, 200, 165), width=4)
    return page


def base_details(image, items, frame, plan):
    """Local construction views and the seated position in the full base."""
    from PIL import Image, ImageDraw
    import draw
    import numpy as np
    from leads import lead
    from assembly import shift

    step = frame.step
    detail = step.get('detail', {})
    if not detail:
        return image

    def show(panel):
        nonlocal image
        image = frame_detail(image, panel)

    if detail.get('locator'):
        # Include the complete assembly even when the main view omits obstructions.
        scene = [(*items[k], k in step['refs']) for k in frame.assembled]
        show(draw.straight(scene, step['eye'], 435, 342))
        if detail['kind'] == 'orientation':
            return image
    if 'align' in detail:
        from socket_marks import cross_arm, cross_outline, draw_cross
        from assembly import lib, placed
        eye = detail['eye']
        strip = Image.new('RGB', (440, 207), 'white')
        for n, key in enumerate(detail['parts']):
            part, colour, m = items[key]
            panel = draw.straight([(*items[key], True)], eye, 210, 207)
            ends = placed(np.array(lib.holes(part + '.dat')[0]), m)
            arm = cross_arm(lib, [part, colour, m[:3, 3], m[:3, :3]], ends)
            points = cross_outline(np.zeros(3), np.array(eye), arm)
            path = (points @ draw.camera(eye).T)[:, :2] * 8.5 + [105, 103.5]
            draw_cross(ImageDraw.Draw(panel), [tuple(p) for p in path], draw.GREEN, 5)
            strip.paste(panel, (n * 225, 0))
        show(strip)
    elif 'framePins' in detail:
        # Look straight into the three side holes, from rear to front.
        marks = [(items[k][2][:3, 3], 'ring') for k in detail['framePins']]
        view = draw.straight([(*items[detail['parts'][0]], True)], detail['eye'], 720, 140, marks)
        show(view)
    elif 'meshing' in detail:
        # The two bevels from above, as they must meet.
        pair = [(*items[k], k in detail['highlight']) for k in detail['parts']]
        show(draw.straight(pair, detail['eye'], 425, 390))
    elif 'exit' in detail:
        spec = detail['exit']
        scene = [(*items[k], False) for k in spec['parts']]
        for name in step['routes']:
            cable = lead(plan['routes'], name, items)
            part = draw.tube('detail-' + name, cable)
            scene.append((part, plan['routes'][name]['colour'], np.eye(4), True))
        view = draw.straight(scene, spec['eye'], 780, 490)
        lo, hi = draw.frame(scene, spec['eye'])
        zoom = min(750 / (hi[0] - lo[0]), 460 / (hi[1] - lo[1]))
        pen = ImageDraw.Draw(view)
        for name, point in spec['tags']:
            colour = plan['routes'][name]['colour']
            port = plan['routes'][plan['routes'][name]['lead']]['port']
            x, y = ((draw.camera(spec['eye']) @ point)[:2] - (lo + hi) / 2) * zoom + [390, 245]
            pen.rounded_rectangle((x - 29, y - 29, x + 29, y + 29), 13, fill='#' + draw.PAL[colour])
            pen.text((x, y), port, font=draw.F(38), fill='white', anchor='mm')
        image = beside(image, detail_picture(items, detail), view)
    elif 'partial' in detail:
        # The axle starts in the colour tower and supports both half bushes
        # before its tip enters the other T. Compare with the seated section.
        part, colour, m = items[detail['axle']]
        partial = shift(detail['partial'], 0, 0) @ m
        scene = [(*items[k], k in detail['pins']) for k in detail['parts']]
        scene.append((part, colour, partial, True))
        start = draw.straight(scene, [0, -.24, -1], 600, 290)
        seated = detail_picture(items, detail)
        panel = Image.new('RGB', (610 + seated.width, 290), 'white')
        panel.paste(start)
        panel.paste(seated, (610, (290 - seated.height) // 2))
        show(panel)
    elif 'opposite' in detail:
        top = detail_picture(items, detail)
        bottom = detail_picture(items, detail['opposite'])
        panel = Image.new('RGB', (top.width, 2 * top.height + 8), 'white')
        panel.paste(top)
        panel.paste(bottom, (0, top.height + 8))
        show(panel)
    else:
        return decorate(image, items, step)
    return image


def guide(plan, parts):
    data = reader(plan, parts)
    for step, item in zip(plan['steps'], data['steps'], strict=True):
        item['id'] = step['id']
        item['parts'] = {token.split(':')[0]: int(token.split(':')[1])
                         for token in item['parts'].split()}
        item['page'] = plan['sourcePages'][step['id']]
        item['pictures'] = ['../../../../../studio/guides/lessons/cad-tracked/' + plate(step) + '.png']
    return data


def packed(value):
    return json.dumps(value, ensure_ascii=False)


def lesson(plan, data):
    # The reader adds the translated redraw credit and licence link.
    bylines = [s.partition('EV3Lessons.com')[0] + 'EV3Lessons.com · LDraw CC BY 2.0 / 4.0'
               for s in data['credit']]
    lines = ['cor3:', '  credit: ' + packed(bylines), '  license: ' + data['license'],
             '  pages: 50', '  actionLines: true', '  cover: ' + data['cover'], '  chapters:']
    for i, step in enumerate(data['steps'], 1):
        if str(i) in plan['chapters']:
            lines.extend(['    - title: ' + packed(plan['chapters'][str(i)]), '      steps:'])
        source = ('page: ' + str(step['page']) + '\n          ') if step['page'] else ''
        lines.extend(['        - ' + source + 'plate: ' + plate(step),
                      '          text: ' + packed(step['text'])])
        spec = plan['steps'][i - 1]
        hints = []
        if step['id'] == 'start-here':
            hints.append('corStock')
        elif step['id'].endswith('-preflight'):
            hints.extend(('corTrace', 'benchGuide'))
        elif step['id'].endswith(('-launch', '-test')):
            hints.extend(('corStop', 'benchGuide'))
        elif step.get('optional') == BATTERIES:
            hints.extend(BATTERY_HINTS[step['id']].split())
        elif step.get('optional'):
            hints.append('corForks' if step['optional'] == 2 else 'corRevisedTool')
        elif step.get('page'):
            hints.append('corOriginal')
        if i == 1:
            hints.append('corByline')
        if (spec.get('draw') or spec.get('away') and not spec.get('whole')) and step.get('optional') != BATTERIES:
            hints.append('corDetail')
        if spec.get('routes') and not step.get('optional') and step['id'] != 'start-here':
            hints.append('corCable')
        if step['id'].startswith('wire-') or step['id'] in ('check-wiring', 'start-here'):
            hints.append('corPorts')
        if spec.get('pull') and not spec.get('routes'):
            hints.append('added')
        lines.append('          hint: ' + packed(' '.join(hints)))
    return '\n'.join(lines) + '\n\n'


def stock(plan, data):
    import csv
    from io import StringIO
    counts = [Counter() for _ in range(4)]
    for step in data['steps']:
        if step.get('optional') != BATTERIES:
            counts[step.get('optional', 0)].update(step['parts'])
    out = StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['LDraw', 'Colour', 'Base', '+Collector', '+Forks', '+Hook',
                     '45544 stock', 'Catalogue ID', 'LEGO element'])
    shortages = {}
    for key in sorted(sum(counts, Counter())):
        qty, mould, element = plan['stock45544'][key]
        used = [group[key] for group in counts]
        if used[0] + max(used[1:]) > qty:
            raise ValueError(f'Not enough pieces of {key}')
        if sum(used) > qty:
            shortages[key] = sum(used) - qty
        writer.writerow([*key.split('-'), *used, qty, mould, element])
    totals = [group.total() for group in counts]
    if totals != [178, 26, 20, 5] or shortages != {'32123b-14': 6, '32140-4': 2}:
        raise ValueError(f'Update the kit notes for {totals}, {shortages}')
    return out.getvalue()


def manual(plan, data):
    lines = ['# COR3', '', '![COR3](../../../../../studio/guides/lessons/cad-tracked/cor3-adapted.png)',
             '', '[Michael Buss Andersen · EV3Lessons](' + data['source'] + ') · '
             '[CC BY-NC-SA 4.0](' + data['license'] + ') · [LDraw](model.ldr) · '
             '[Inventory](stock.csv) · [Sources and recipe](CREDITS.md)', '']
    for lang, code in enumerate(['EN', 'NB', 'RU', 'DE']):
        lines += ['**' + code + '** · ' + data['intro'][lang], '', data['view'][lang], '', data['needs'][lang],
                  '', data['kitNote'][lang], '', data['power'][lang], '', data['recheck'][lang], '', data['gearSafety'][lang], '', data['credit'][lang], '']
    lines += ['| Assembly | Pieces | With five leads | With leads, battery counted separately |', '|---|---:|---:|---:|',
              '| Base | 178 | 183 | 184 |', '| Base + [collector](collector.ldr) | 204 | 209 | 210 |',
              '| Base + [forks](fork.ldr) | 198 | 203 | 204 |', '| Base + [hook](hook.ldr) | 183 | 188 | 189 |', '']
    for i, step in enumerate(data['steps'], 1):
        if str(i) in plan['chapters']:
            lines += ['## ' + ' · '.join(plan['chapters'][str(i)]), '']
        parts = ' · '.join(f'{qty} × `{name}`' for name, qty in step['parts'].items())
        source = f"[PDF {step['page']}]({data['source']}#page={step['page']})"
        label = f"{i} · {source}" if step['page'] else str(i)
        lines += [f"### {label}", '', f"![{i} · {step['id']}]({step['pictures'][0]})", '']
        if parts:
            lines += [parts, '']
        for code, caption in zip(['EN', 'NB', 'RU', 'DE'], step['text']):
            lines += [f'**{code}**', ''] + [f'{n}. {t}' for n, t in enumerate(caption.splitlines(), 1)] + ['']
        if step['id'].endswith(('-preflight', '-launch', '-test')):
            lines += ['[EV3 · START](../../../../../robots/cor3/START.md)', '']
            notes = data['preflight'] if step['id'].endswith('-preflight') else data['test']
            for note in notes:
                lines.extend([note, ''])
    return '\n'.join(lines)


def base_guide(plan, data):
    """The base alone, with the battery section as its only extra section."""
    steps = []
    for number, step in enumerate(data['steps'], 1):
        if step.get('optional') == BATTERIES:
            extra = plan['chapters'].get(str(number)) or extra
            steps.append({**step, 'optional': 1})
        elif not step.get('optional'):
            steps.append(step)
    return {**data, 'extra': [extra], 'steps': steps}


def bundle(where, plan, data, parts, option):
    # The general classroom checker takes one complete assembly at a time.
    where.mkdir(exist_ok=True, parents=True)
    from shutil import copyfile
    lines = (HERE / 'model.ldr').read_text().splitlines()[:7]
    if option:
        data = {**data, 'steps': [s for s in data['steps'] if s.get('optional', 0) in (0, option)]}
    else:
        data = base_guide(plan, data)
    refs = {step['id']: step['refs'] for step in plan['steps']}
    selected = []
    for info in data['steps']:
        if selected:
            lines.append('0 STEP')
        for key in refs[info['id']]:
            lines.extend(['0 !BRICKSTUDIO ID ' + str(key), parts[key]])
        picture = plate(info) + '.png'
        copyfile(ART / picture, where / picture)
        selected.append({**info, 'pictures': [picture]})
    (where / 'model.ldr').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (where / 'reader.json').write_text(packed({**data, 'steps': selected}) + '\n', encoding='utf8')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify the saved guide and picture set')
    parser.add_argument('--images', action='store_true', help='draw all pictures and cover')
    parser.add_argument('--only', help='draw these step numbers, ranges or stable IDs')
    parser.add_argument('--output', type=Path, help='preview folder instead of saved pictures')
    parser.add_argument('--bundles', type=Path, help='write four separate model/reader pairs for routine.py')
    args = parser.parse_args()
    plan, parts, frames = load(HERE)
    data = guide(plan, parts)
    if args.images or args.only:
        selected = (select_steps(args.only, len(frames), {s['id']: n for n, s in enumerate(plan['steps'], 1)})
                    if args.only else range(1, len(frames) + 1))
        render(plan, parts, frames, selected, args.output or ART, not args.only)
        if args.output:
            return
    if args.bundles:
        for opt, name in enumerate(['base', 'collector', 'fork', 'hook']):
            bundle(args.bundles / name, plan, data, parts, opt)
    book = ART.parent / 'ev3lessons.yml'
    meta = ART.parent / 'needs.yml'
    previous = book.read_text(encoding='utf8')
    notes = meta.read_text(encoding='utf8')
    start = notes.index('\ncor3:') + 1
    end = notes.index('\ncyberbot:', start)
    equipment = ('cor3:\n  base:\n    - ' + packed(data['start']) + '\n  cables:\n    - ' + packed(data['cables']) +
                 '\n  details:\n' +
                 '\n'.join('    - ' + packed(line) for line in data['spares']))
    docs = {
        HERE / 'stock.csv': stock(plan, data),
        HERE / 'BUILD.md': manual(plan, data),
        HERE / 'reader.json': json.dumps(base_guide(plan, data), indent=2, ensure_ascii=False) + '\n',
        book: previous[:previous.index('\ncor3:\n') + 1] + lesson(plan, data)
              + previous[previous.index('\ndroidbot-jr:\n') + 1:],
        meta: notes[:start] + equipment + notes[end:],
    }
    for path, text in docs.items():
        if args.check:
            if path.read_text(encoding='utf8') != text:
                raise ValueError('Stale guide: ' + str(path))
        else:
            path.write_text(text, encoding='utf8', newline='\n')
    if args.check:
        from PIL import Image
        expected = {plate(s) for s in plan['steps']} | {data['cover']}
        if {p.stem for p in ART.glob('cor3-*.png')} != expected:
            raise ValueError('Regenerate the COR3 picture set')
        for name in sorted(expected):
            with Image.open(ART / (name + '.png')) as im:
                if im.info.get('Source') != data['source'] or im.info.get('License') != data['license']:
                    raise ValueError('Missing source or licence on ' + name)
                im.verify()
    print(len(frames), 'steps including three alternative tools and the battery change. One 45544 per build.')


if __name__ == '__main__':
    main()
