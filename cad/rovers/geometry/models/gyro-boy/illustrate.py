"""Render Gyro Boy from the stable plan using the shared step and socket tools."""
from functools import partial
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(HERE), str(CAD), str(CAD / 'variants'), str(CAD / 'variants/simple-sugo-standard')]
import assembly as g
import batteries
import draw
import leads
from lead_tray import add_leads
from step_plan import load
from generate import select_steps
from finish import detail_files, framed, trim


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
        # The horizontal pair on this drive is at local Y = ±20. The
        # pin bore in 54725 runs from 12 to 28. Its two recessed mouths
        # open at 10 and 30, where the wheel pins meet the motor hub.
        if rows[j][0] == '95658':
            a, b = socket
            local = np.reshape(rows[j][3], (3, 3)).T @ ((a + b) / 2 - rows[j][2])
            if np.allclose(abs(local), (20, 20, 0)):
                lip = 2 * (b - a) / np.linalg.norm(b - a)
                socket = a - lip, b + lip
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


def wires(plan, parts, keys, colour=None, offset=(0, 0, 0)):
    """Flat leads for the shared renderer, in their route colours unless one is given."""
    routes = plan['routes']
    return [((key, routes[key], parts, np.asarray(offset)), colour or routes[key]['colour']) for key in keys]


def window(spec, eye):
    centre = (draw.camera(eye) @ spec['centre'])[:2]
    return centre - spec['span'], centre + spec['span']


def wheel(dest, n, prior, groups, eye, spec, W, H, **options):
    """Show the socket mouths in front and all three tips from below."""
    (unit, offset), = groups
    moving = [(*piece, np.asarray(offset)) for piece in unit]
    rows = [[p, c, m[:3, 3], m[:3, :3]] for p, c, m in prior + unit]
    shifts = np.zeros((len(rows), 3))
    shifts[len(prior):] = offset
    path = [(range(len(prior), len(rows)), offset)]
    _, arrows = draw._p.pull(g.lib, rows, path)
    rings = draw.marks(rows, shifts)
    tips = draw.tips(draw._p.joints(g.lib, rows), shifts, range(len(rows)))
    triangles = [g.placed(draw.coloured(p + '.dat')[0], g.shift(*s) @ m)
                 for (p, _, m), s in zip(prior + unit, shifts)]
    sight = draw.Sight(triangles, [], rings, tips=tips)
    other = spec['pinView']
    if len(tips) != 3 or len(arrows) != 3 or sight.look(eye)[0] or sight.look(other)[1]:
        raise ValueError(f'Check wheel sockets and tips at step {n}')
    # Leave the circular marks and the central cross clear of arrowheads.
    arrows = [(a, b - spec['arrowGap'] * (b - a) / np.linalg.norm(b - a))
              for a, b in np.asarray(arrows)]
    image = Image.new('RGB', (W, H), 'white')
    main = draw.step(dest, n, prior, moving, eye, arrows=arrows, rings=rings,
                     W=W-580, H=H, **options)
    image.paste(main)
    ends = (np.array(arrows).reshape(-1, 3) @ draw.camera(other).T)[:, :2]
    focus = (ends.min(0)-60, ends.max(0)+60)
    side = draw.step(dest, None, prior, moving, other, arrows=arrows, rings=rings,
                     boxparts=[], W=552, H=500, focus=focus)
    y = (H-side.height)//2
    image.paste(side, (W-576, y))
    ImageDraw.Draw(image).rounded_rectangle((W-580, y-4, W-20, y+504), 14,
                                           outline=(120, 200, 165), width=4)
    draw.REPORT[n] = ('3 hub sockets visible, 3 pin and axle tips visible',)
    return image


def plugs(spec, parts, dest, plan, W, H):
    """Show keyed plugs in line with their sockets, latches in view, before they are pushed home."""
    draw.coloured.cache_clear()
    items, arrows, ends = [], [], []
    for i, (key, end) in enumerate(spec['ends']):
        route = plan['routes'][key]
        pose = leads.ends(key, route, parts)[end]
        out = pose[:3, 2]
        name = leads.register(f'plug{i}', (key, route, parts), end, spec['pull'])
        items.append((name, route['colour'], np.eye(4), np.zeros(3)))
        # From the tip of the housing to just outside the socket mouth.
        arrows.append((pose[:3, 3] + (spec['pull'] - 21) * out, pose[:3, 3] + 10 * out))
        ends += [pose[:3, 3] - 12 * out, pose[:3, 3] + (spec['pull'] + spec.get('tail', 40)) * out]
    flat = np.array(ends) @ draw.camera(spec['eye']).T
    lo, hi = flat[:, :2].min(0) - spec['margin'], flat[:, :2].max(0) + spec['margin']
    return draw.step(dest, None, [parts[k] for k in spec['parts']], items, spec['eye'], boxparts=[],
                     focus=(lo, hi), arrows=arrows, W=W, H=H, tags=spec.get('tags', []))


def cropped(items, view, up, height=560, edge=8):
    """A window onto the finished joint. The edge keeps outlines from wrapping round the crop."""
    middle = (draw.camera(view['eye'], up) @ view['centre'])[:2]
    span = np.array(view['span'], float)
    zoom = height / (2 * span[1])
    W, H = (np.rint(2 * span * zoom) + 2 * edge).astype(int)
    pixels, _ = draw.raster(items, view['eye'], W, H, (*(middle - span - edge / zoom), zoom), 2, up)
    return Image.fromarray(pixels[edge:-edge, edge:-edge].astype(np.uint8))


def section(spec, parts, dest, plan):
    """Section through the final seated axle, or a pair of contrasting rim views.

    Different views come back as pictures of their own, right and wrong ways in one picture.
    """
    size = (860, 388)
    image = Image.new('RGB', size, 'white')
    if spec['type'] in ('loop', 'parked'):
        # Unnumbered panels share draw.tube's generated filenames.
        draw.coloured.cache_clear()
        keys = spec['parts']
        if spec['type'] == 'parked':
            items = [(*parts[k], np.zeros(3)) for k in keys]
            image = draw.step(dest, None, [], items, spec['eye'], boxparts=[],
                              cables=wires(plan, parts, plan['steps'][-1]['routes'], 906), W=850, H=850)
        else:
            # Crop around the return loop where it passes below the rear rail.
            middle = (draw.camera(spec['eye']) @ [0, -232, -218])[:2]
            span = np.array([170, 108])
            image = draw.step(dest, None, [parts[k] for k in keys], [], spec['eye'],
                              boxparts=[], cables=wires(plan, parts, ['C']),
                              focus=(middle-span, middle+span), W=850, H=550)
            if 'ends' in spec:
                # The return loop, then both plugs of the 50 cm lead close up. A third picture
                # would narrow the drawing in every step of the guide.
                pair = Image.new('RGB', (960, 440), 'white')
                for i, view in enumerate(spec['ends']):
                    pair.paste(plugs({**spec, **view}, parts, dest, plan, 470, 440), (490*i, 0))
                ImageDraw.Draw(pair).line((480, 0, 480, 440), fill=(201, 216, 229), width=3)
                return [framed(image), framed(pair)]
        size = image.size
    elif spec['type'] == 'plug':
        image = plugs(spec, parts, dest, plan, 1000, 640)
        size = image.size
    elif spec['type'] in ('handling', 'grip'):
        # A loose table build may share the step with a change of grip on the chassis.
        # Show the chassis just before the join, without the approaching assembly.
        draw.coloured.cache_clear()
        focus = window(spec, spec['eye']) if 'centre' in spec else None
        highlight = spec.get('seated', [])
        seated = [(*parts[k], np.zeros(3)) for k in highlight]
        earlier = [parts[k] for k in spec['parts'] if k not in highlight]
        image = draw.step(dest, None, earlier, seated,
                          spec['eye'], boxparts=[], W=920, H=720, focus=focus,
                          cables=wires(plan, parts, spec.get('routes', [])),
                          tags=spec.get('tags', []))
        size = image.size
    elif spec['type'] in ('support', 'drape'):
        draw.coloured.cache_clear()
        if spec['type'] == 'support':
            # The rear housing rests above the central black block. The
            # red button protrudes beyond the upright and remains free.
            base = [(*parts[k], np.zeros(3)) for k in spec['parts'] if k <= 48]
            unit = [parts[k] for k in spec['parts'] if k > 48]
            image = draw.step(dest, None, unit, base, spec['eye'], boxparts=[],
                              W=725, H=715)
        else:
            stage = next(s for s in plan['steps'] if s['id'] == 'sort-leads')
            image = draw.step(dest, None, [parts[k] for k in spec['parts']], [],
                              spec['eye'], boxparts=[], W=890, H=740,
                              cables=wires(plan, parts, stage['routes']), tags=spec.get('tags', []))
        size = image.size
    elif spec['type'] == 'choice':
        # Viewed along the axle, the two round holes flank a cross socket.
        # Show the selected bore before the motor tabs cover it.
        sensor = parts[spec['parts'][0]]
        centre = sensor[2][:3, 3]
        delta = parts[spec['alignWith']][2][:3, 3] - centre
        face = [(*sensor, True)]
        lo, hi = draw.frame(face, spec['eye'])
        scale = min(380 / (hi[0] - lo[0]), 310 / (hi[1] - lo[1]))
        for i, sign in enumerate((1, -1)):
            inset = draw.straight(face, spec['eye'], 410, 340, zoom=scale)
            bore = (draw.camera(spec['eye']) @ (centre + sign * delta))[:2]
            x, y = (bore - (lo+hi)/2) * scale + [205, 170]
            r = 10 * scale
            ink = draw.GREEN if not i else (211, 34, 34)
            ImageDraw.Draw(inset).ellipse((x-r, y-r, x+r, y+r), outline=ink, width=7)
            draw.tick(inset, not i, (14, 248))
            image.paste(inset, (10 + 430*i, 24))
        ImageDraw.Draw(image).line((430, 18, 430, 370), fill=(201, 216, 229), width=3)
    elif spec['type'] == 'mount':
        # See the two EV3 sockets from the side that faces the bracket.
        fixed = [parts[k] for k in spec['parts']]
        moving = [(*parts[k], np.array(spec['offset'])) for k in spec['new']]
        pins = [parts[k][2][:3, 3] for k in spec['pins']]
        axis = np.array([1, 0, 0])
        # The pin collar and near side of the brick share a plane when seated.
        mouths = [pin + spec['offset'] for pin in pins]
        brick = moving[0][0]
        rings = [(p, axis, draw.socket_marks.Socket(len(fixed), brick, tuple(p), None))
                 for p in mouths]
        arrows = [(p + 14*axis, tip - 26*axis) for p, tip in zip(mouths, pins)]
        image = draw.step(dest, None, fixed, moving, spec['eye'], boxparts=[],
                          W=1000, H=665, rings=rings, arrows=arrows)
        size = image.size
    elif spec['type'] == 'fit':
        # Look between the fork's prongs, then through the aligned cross socket. Draw all
        # parts in place by now, so that a filled hole never looks free, and crop to the joint.
        items = [(*parts[k], k in spec['new']) for k in spec['parts']]
        return [framed(cropped(items, view, spec['up'])) for view in spec['views']]
    elif spec['type'] == 'turned':
        # The pins fit either way round. Compare the seated part with a half turn about them.
        name, colour, matrix = parts[spec['new']]
        axis = parts[spec['pins'][0]][2][:3, 0]
        pivot = np.mean([parts[k][2][:3, 3] for k in spec['pins']], axis=0)
        half = np.eye(4)
        half[:3, :3] = 2 * np.outer(axis, axis) - np.eye(3)
        half[:3, 3] = pivot - half[:3, :3] @ pivot
        views = [[(name, colour, pose, True), *[(*parts[k], False) for k in spec['parts']]]
                 for pose in (matrix, half @ matrix)]
        spans = [np.subtract(*reversed(draw.frame(view, spec['eye']))) for view in views]
        zoom = min(min(380/w, 334/h) for w, h, *_ in spans)
        for i, view in enumerate(views):
            inset = draw.straight(view, spec['eye'], 410, 364, zoom=zoom)
            draw.tick(inset, not i, (10, 5))
            image.paste(inset, (10 + 430*i, 12))
        ImageDraw.Draw(image).line((430, 18, 430, 370), fill=(201, 216, 229), width=3)
    elif spec['type'] == 'rim':
        # Keep the sprocket at the same end in both panels. Enlarge each
        # opening along the axle axis on its own side of the tyre.
        size = (1140, 440)
        image = Image.new('RGB', size, 'white')
        gear, rim, tyre = (parts[k] for k in spec['parts'])
        side = spec['side']
        for i in range(2):
            turn = g.rotation(180*i, 'y', rim[2][:3, 3])
            wheel = (*rim[:2], turn @ rim[2], True)
            hub = gear[2].copy()
            hub[0, 3] += side * 40
            pieces = [(*gear[:2], hub, True), wheel, (*tyre, True)]
            panel = draw.straight(pieces, [0, -.1, 1], 550, 233)
            image.paste(panel, (10+570*i, 4))
            # The cross at the far end is visible through the round
            # counterbore. Mark only the entrance nearest the viewer.
            centre = 285 + 570*i + 42*side
            for direction in (-1, 1):
                face = draw.straight([wheel], [direction, 0, 0], 180, 180, zoom=6)
                scale = 3
                overlay = Image.new('RGBA', (180*scale, 180*scale))
                pen = ImageDraw.Draw(overlay)
                if direction == side*(-1 if i else 1):
                    pen.ellipse((36*scale,)*2 + (144*scale,)*2, fill='white')
                    pen.ellipse((40*scale,)*2 + (140*scale,)*2, outline=draw.GREEN, width=11*scale)
                else:
                    outline = draw.socket_marks.cross_outline(np.zeros(3), np.array([0, 0, 1]), [1, 0, 0])
                    vertices = [tuple((xy[:2]*6 + 90)*scale) for xy in outline]
                    draw.socket_marks.draw_cross(pen, vertices, draw.GREEN, 5*scale)
                overlay = overlay.resize(face.size, Image.Resampling.LANCZOS)
                face.paste(overlay, (0, 0), overlay)
                mask = Image.new('L', face.size)
                ImageDraw.Draw(mask).ellipse((0, 0, 179, 179), fill=255)
                x = centre - direction*108
                image.paste(face, (x-90, 243), mask)
                leader = ImageDraw.Draw(image)
                line = [(x, 242), (centre-direction*44, 191)]
                leader.line(line, fill='white', width=9)
                leader.line(line, fill=(99, 117, 135), width=4)
            draw.tick(image, not i, (24+570*i, 20))
        ImageDraw.Draw(image).line([(570, 24), (570, 416)], fill=(201, 216, 229), width=3)
    elif spec['type'] == 'opposite':
        disc, first, second = [parts[key] for key in spec['parts']]
        pivot = disc[2][:3, 3]
        size = (1260, 388)
        image = Image.new('RGB', size, 'white')
        # All three pairs are diametral. Only the horizontal pair aligns
        # with the keyed motor hub when the long slot is upright.
        for i, angle in enumerate((0, 60, -60)):
            turn = g.rotation(angle, 'x', pivot)
            pins = [(*p[:2], turn @ p[2], True) for p in (first, second)]
            inset = draw.straight([(*disc, False), *pins], [-spec['side'], 0, 0], 408, 364)
            pen = ImageDraw.Draw(inset)
            for y in (28, 54, 80, 268, 294, 320):
                pen.line((204, y, 204, y+16), width=5, fill=draw.DARK)
            draw.tick(inset, not i, (10, 5))
            image.paste(inset, (6 + 420*i, 12))
    else:
        # Look perpendicular to the shaft with all the seated ends in frame.
        # Draw the shaft through a window in the cut pieces using the same projection.
        shaft = [(*parts[k], True) for k in [spec['shaft'], *spec.get('also', [])]]
        seats = [(*parts[k], False) for k in spec['parts']]
        eye = np.array(spec['eye'])
        axis = shaft[0][2][:3, 0]
        if abs(eye @ axis) > .001:
            raise ValueError(f'End-on view of {spec["shaft"]}')
        up = spec.get('up', np.cross(axis, eye) * (-1 if spec.get('flip') else 1))
        lo, hi = draw.frame(shaft, eye, 0, up)
        if spec.get('narrow'):
            size = (716, 716)
            image = Image.new('RGB', size, 'white')
        width, height = size[0] - 24, size[1] - 24
        scale = min(width/(hi[0]-lo[0]+30), height/(hi[1]-lo[1]+30))
        origin = (lo+hi)/2 - np.array([width, height])/(2*scale)
        args = eye, width, height, (*origin, scale), 2, up
        back, _ = draw.raster(seats, *args)
        front, mask = draw.raster(shaft, *args)
        mask = mask.reshape(height, 2, width, 2).mean((1, 3))
        # The antialiased edge includes a fine white separator.
        image.paste(Image.fromarray(np.where(mask[..., None] > 0, front, back).astype(np.uint8)),
                    (12, 12))
        if side := spec.get('hub'):
            # A face view separates the three socket mouths that overlap
            # with arrowheads on the exploded wheel view.
            motor = parts[spec['parts'][0]]
            axis = [side, 0, 0]
            rings = []
            for z in (-20, 0, 20):
                centre = (80*side, 0, z)
                key = draw.socket_marks.Socket(0, motor[0], centre, None if z else (0, 1, 0))
                rings.append(((90*side, 0, z), axis, key))
            hub = draw.step(dest, None, [motor], [], axis, boxparts=[], rings=rings,
                            focus=([-33, -33], [33, 33]), W=508, H=508)
            return [framed(image), framed(hub)]
        if spec.get('compare'):
            # Compare the two ends in the same projection as the seated pins.
            holder = Image.new('RGB', (size[0]+360, size[1]), 'white')
            holder.paste(image, (0, 0))
            name, colour, matrix, _ = shaft[0]
            for i in range(2):
                turn = matrix.copy()
                if i:
                    turn[:3, :2] *= -1
                if 'up' in spec:
                    # Upright pins stand side by side.
                    pin = draw.straight([(name, colour, turn, True)], eye, 130, 330, up=up)
                    holder.paste(pin, (size[0]+20 + 165*i, size[1]//2 - 230))
                    draw.tick(holder, not i, (size[0]+57 + 165*i, size[1]//2 + 125))
                    continue
                pin = draw.straight([(name, colour, turn, True)], eye, 241, 166, up=up)
                y = size[1]//2 - 180 + 180*i
                holder.paste(pin, (size[0]+29, y))
                draw.tick(holder, not i, (size[0]+276, y+48))
            image, size = holder, holder.size
    ImageDraw.Draw(image).rounded_rectangle((2, 2, size[0]-3, size[1]-3), 14,
                                           outline=(120, 200, 165), width=4)
    return [image]


def wrist_ends(part):
    """Look through the fork axle line to distinguish the two ends of 60483."""
    name, colour, matrix = part
    eye, up = matrix[:3, 1], -matrix[:3, 2]
    pair = Image.new('RGB', (440, 244), 'white')
    for i in range(2):
        turn = matrix @ g.rotation(180 * i, 'y', (0, 0, 10))
        face = draw.straight([(name, colour, turn, True)], eye, 144, 238, up=up)
        pair.paste(face, (12 + 220*i, 3))
        draw.tick(pair, not i, (145 + 220*i, 158))
    return pair


def cover(folder, plan, rows):
    spec = plan['cover']
    parts = {key: placement(line) for key, line in rows.items()}
    items = [(*parts[k], np.zeros(3)) for k in spec['refs']]
    dest = folder / 'cover.webp'
    image = draw.step(dest, None, [], items, spec['eye'], boxparts=[],
                      cables=wires(plan, parts, plan['steps'][-1]['routes'], 906), W=1100, H=1080)
    image.save(dest, quality=91, method=4)
    trim(dest)


def render(folder, numbers):
    plan, rows, frames = load(HERE)
    parts = {key: placement(line) for key, line in rows.items()}
    folder.mkdir(parents=True, exist_ok=True)
    joints = draw._p.joints
    draw.tube = leads.register
    sections_only = numbers == 'sections'
    for n in range(1, len(frames)+1) if sections_only else numbers:
        if n == 0:
            cover(folder, plan, rows)
            continue
        if n > len(frames):
            draw._p.joints = joints
            batteries.render(folder, plan, parts, n, trim)
            continue
        frame = frames[n - 1]
        step = frame.step
        if spec := plan['sections'].get(step['id']):
            views = section(spec, parts, folder / f'{n}-d.webp', plan)
            if len(views) != plan['separate'].get(step['id'], 1):
                raise ValueError(f'{step["id"]} has {len(views)} close-ups')
            for file, view in zip(detail_files(n, len(views)), views):
                view.save(folder / file, quality=91, method=4)
        if sections_only:
            continue
        dest = folder / f'{n}.webp'
        prior = [parts[key] for key in frame.before]
        groups = [([parts[i] for i in keys], offset) for keys, offset in frame.pull]
        options = dict(W=plan['widths'].get(step['id'], 1100), H=880, boxparts=[parts[key][:2] for key in step['refs']])
        if step.get('routes'):
            options['cables'] = wires(plan, parts, step['routes'])
        if muted := plan['mutedRoutes'].get(step['id']):
            # Transport an attached lead with its subassembly during a join.
            draw.PAL.update({907: '97acbd', 908: 'ea8a84', 909: '79a7dc', 910: 'e5a06d', 911: 'b59acb'})
            # Unnumbered second views reuse cable names across steps.
            draw.coloured.cache_clear()
            offsets = {k: np.asarray(o) for keys, o in frame.pull for k in keys}
            for route, anchor in muted.items():
                offset = offsets[anchor] if anchor else np.zeros(3)
                colour = 907
                if route in ('gyro', 'touch', '2-lift', '3-lift', 'D-free', 'A-rest', 'D-rest',
                             '2-rest', '3-rest') and step['id'] not in ('seat-ev3', 'drive-ports'):
                    colour = {4: 908, 901: 909, 902: 910, 903: 911}[plan['routes'][route]['colour']]
                options.setdefault('cables', []).extend(wires(plan, parts, [route], colour, offset))
        options['tags'] = step.get('tags', [])
        moving = None
        if step['id'] in plan['localJoints']:
            moving = range(len(prior), len(prior) + len(step['join']))
        draw._p.joints = partial(fitted, joints, moving=moving)
        if spec and spec.get('hub'):
            picture = wheel(dest, n, prior, groups, step['eye'], spec, **options)
        elif step['id'] == 'touch':
            # Mark the bore that the axle will cross after the tabs align.
            # Its seated centre comes from the axle in the following step.
            centre = parts[spec['alignWith']][2][:3, 3]
            (sensor,), offset = groups[0]
            hole = draw.socket_marks.Socket(len(prior), sensor[0], tuple(centre), None)
            axis = np.array([1, 0, 0])
            mouth = centre + offset + 10 * axis
            picture = draw.step(dest, n, prior, [(*sensor, np.array(offset))], step['eye'],
                                arrows=step['arrows'], rings=[(mouth, axis, hole)], **options)
        elif step['id'] == 'sort-leads':
            # The loose EV3 from the preceding step still lies on the table.
            # Keep it separate from the chassis until the next drawing.
            chassis = draw.step(dest, n, prior, [], step['eye'], W=680, H=890,
                                cables=options['cables'], tags=options['tags'], boxparts=[])
            loose = frames[n-2]
            draw.coloured.cache_clear()
            brick = draw.step(dest, None, [parts[k] for k in loose.before], [],
                              loose.step['eye'], W=730, H=690, boxparts=[],
                              cables=wires(plan, parts, loose.step['routes']),
                              tags=loose.step['tags'])
            picture = Image.new('RGB', (1430, 890), 'white')
            picture.paste(chassis)
            picture.paste(brick, (690, 154))
            ImageDraw.Draw(picture).line((684, 148, 684, 841), fill=(201, 216, 229), width=3)
        elif close := plan['closeViews'].get(step['id']):
            # The tread hinge clips onto a lip rather than into a hole.
            # Keep the lip and raised leads large while the free ends remain aloft.
            items = [(*part, np.array(offset)) for group, offset in groups for part in group]
            picture = draw.step(dest, n, prior, items, step['eye'],
                                focus=window(close, step['eye']), arrows=step['arrows'], **options)
        elif groups:
            scale = draw.SMALL
            try:
                if step['id'] in plan['wideViews']:
                    draw.SMALL = 0
                clear = step['id'] in plan['clearOverviews']
                picture = draw.auto(dest, n, prior, groups, step['eye'], overview=not clear,
                                    view=step['id'] not in plan['fixedViews'],
                                    hand=step.get('arrows', []), whole=step.get('whole', False), **options)
                if clear:
                    # Keep the entire pin in view, including the pale ends
                    # beyond the arrows that the normal inset can overlap.
                    items = [(*part, False) for part in prior]
                    items.extend((p, c, g.shift(*v) @ m, True)
                                 for group, v in groups for p, c, m in group)
                    small = draw.straight(items, step['eye'], 400, 330)
                    busy = np.any(np.asarray(picture) < 252, axis=2)
                    if not draw.inset(picture, small, busy):
                        raise ValueError(f'No room for overview at {n}')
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
        if step['id'] in ('colour-wrist-insert', 'range-wrist-insert'):
            pair = wrist_ends(parts[step['refs'][0]])
            if not draw.inset(picture, pair, np.any(np.asarray(picture) < 252, axis=2)):
                raise ValueError(f'No room to compare the wrist holes at {n}')
        add_leads(picture, n, plan, step).save(dest, quality=91, method=4)
        trim(dest)
        print(n, step['id'], *draw.REPORT.get(n, ()), flush=True)
    draw._p.joints = joints


if __name__ == '__main__':
    plan, _, frames = load(HERE)
    steps = [f.step for f in frames] + plan['batteries']['steps']
    names = {step['id']: i for i, step in enumerate(steps, 1)}
    target = sys.argv[2]
    selection = [0] if target == 'cover' else select_steps(target, len(steps), names) if target != 'sections' else target
    render(Path(sys.argv[1]), selection)
