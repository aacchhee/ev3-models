"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from functools import cache
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
import re
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / d) for d in ('cad','cad/variants','tools/hole-marks','tools')]
import assembly
import step_plan
import draw
import keyed_leads as lead
import pull

draw.PAL[28] = "958a73"  # Dark tan, the axle with a stud.

OUT = ROOT / 'robots' / HERE.name / 'guide'
CREDIT = ('EV3 Candy Machine | EV3 Robots and More. Adapted and redrawn by Brick Studio. '
          'CC BY-NC-SA 4.0. LDraw.org parts CC BY 2.0 and 4.0. '
          'https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-sweet-machine/')

def placement(line):
    fields = line.split()
    design, matrix = assembly.reference(fields)
    return design[:-4], int(fields[1]), matrix

plan, rows, frames = step_plan.load(HERE)
parts = {key: placement(line) for key, line in rows.items()}


def crank_pose(angle):
    """Close the slider linkage measured from the LDraw assembly position."""
    from scipy.spatial.transform import Rotation

    centre = {i: parts[i][2][:3, 3] for i in (27, 123, 129, 133)}
    along = centre[123] - centre[129]
    along /= np.linalg.norm(along)
    shaft = np.cross(parts[26][2][:3, 1], along)
    shaft /= np.linalg.norm(shaft)

    def turn(pivot, radians):
        matrix = np.eye(4)
        matrix[:3, :3] = Rotation.from_rotvec(shaft * radians).as_matrix()
        matrix[:3, 3] = pivot - matrix[:3, :3] @ pivot
        return matrix

    crank = turn(centre[27], np.radians(angle))
    hinge = (crank @ parts[133][2])[:3, 3]
    before = centre[129] - centre[133]
    offset = hinge - centre[129]
    cross = offset - along * (along @ offset)
    span = before @ before - cross @ cross
    if span <= 0:
        raise ValueError("Crank is beyond the reach of the link")
    advance = along * (along @ offset + np.sqrt(span))
    after = advance - offset
    swing = np.arctan2(shaft @ np.cross(before, after), before @ after)
    slide = assembly.shift(*advance)
    transforms = {**dict.fromkeys([27, 121, 122, *range(133, 142)], crank),
                  **dict.fromkeys(range(123, 133), slide),
                  130: slide @ turn(centre[129], swing)}
    return {i: (p, c, transforms[i] @ matrix if i in transforms else matrix)
            for i, (p, c, matrix) in parts.items()}


def tray(ids):
    """A rotating LDraw hub and its case are supplied as one motor."""
    if (26 in ids) != (27 in ids):
        raise ValueError('Insert the complete large motor together')
    return [('95658', 15) if i == 26 else parts[i][:2] for i in ids if i != 27]


def reader():
    from collections import Counter
    doc = step_plan.reader(plan, rows)
    for step, record in zip(plan['steps'], doc['steps'], strict=True):
        counts = Counter(tray(step['refs']))
        for cable, n in step.get('cables', {}).items():
            counts[(cable, 0)] += n
        if 'chapter' in step:
            record['chapter'] = step['chapter']
        record['parts'] = ' '.join(f'{p}-{c}:{n}' for (p, c), n in counts.items())
    return doc


def check_assembly():
    if len(tray(parts)) != 315:
        raise ValueError("Unexpected piece count")
    geometry = [assembly.placed(assembly.lib.triangles(p+'.dat'),m) for p,c,m in parts.values()]
    geometry.append(assembly.placed(assembly.lib.triangles('95656.dat'),parts[307][2]@assembly.shift(0,90,0)))
    view = lead.scene(geometry)
    lead.check('4 loose', loose_cable(), parts, view)
    previous = []
    for name,route in plan['routes'].items():
        rings,plugs = lead.check(name, route, parts, view)
        if previous:
            d = lead.gap(lead.scene(previous),rings)
            print(f"{name}: {d:.2f} mm from earlier cables")
            if d <= .5:
                raise ValueError("Cables too close")
        previous.extend(lead.solids(rings,plugs))


def save(image, name):
    # Frame the original CAD raster around all the ink, including the tray.
    ink = ImageChops.difference(image, Image.new("RGB", image.size, "white"))
    l,t,r,b = ink.convert("L").point(lambda x: 255 if x>4 else 0).getbbox()
    image = image.crop((max(l-22,0),max(t-22,0),min(r+22,image.width),min(b+22,image.height)))
    exif = Image.Exif()
    exif[0x8298] = CREDIT
    image.save(OUT / f'{name}.webp', quality=91, method=4, exif=exif)

def cutaway(key, shown, eye, width):
    """Cut away the near half of the supports along the shaft. Keep the shaft whole, front to the right."""
    import open3d as o3d
    from ribbon import scene

    m = parts[key][2]
    along, eye = m[:3, 0], np.array(eye, float)
    if (np.cross([0, -1, 0], eye) @ along) < 0 and abs(along[1]) < .5:
        along = -along  # The left end of the main picture stays on the left.
    down = np.cross(eye, along)
    if down @ [0, 1, -.5] < 0 and abs(along[1]) < .5:
        down = -down
    line = (assembly.placed(assembly.lib.triangles(parts[key][0] + '.dat').reshape(-1, 3), m) - m[:3, 3]) @ along
    low, high = line.min() - 14, line.max() + 14
    scale, ss = min(4.4, 900 / (high - low)), 2
    w, h = round((high - low) * scale), round(width * scale)
    y, x = np.mgrid[:h*ss, :w*ss]
    start = m[:3, 3] + ((x[..., None] + .5) / (ss*scale) + low) * along + ((y[..., None] + .5) / (ss*scale) - width/2) * down
    picture = np.full((h*ss, w*ss, 3), 255.)
    light = np.array([-.35, -.55, 0]) @ np.stack([along, down, eye]) + eye
    nearest = np.full(x.shape, np.inf)
    for index in [*shown, key]:
        solid = scene([assembly.placed(assembly.lib.triangles(parts[index][0] + '.dat'), parts[index][2])])
        rays = np.concatenate([start + (30 if index == key else .02) * eye, np.broadcast_to(-eye, start.shape)], -1)
        hit = solid.cast_rays(o3d.core.Tensor(rays.astype(np.float32)))
        depth, normal = hit['t_hit'].numpy(), hit['primitive_normals'].numpy()
        mask = np.isfinite(depth) if index == key else depth < nearest
        if index != key:
            nearest = np.where(mask, depth, nearest)
        shade = .8 + .22 * np.maximum(0, np.abs(normal @ eye) * .6 + (np.sign(normal @ eye)[..., None] * normal) @ light * .5)
        ink = draw.rgb(parts[index][1])
        if index != key:
            ink = .45 * ink + .55 * np.array([236, 241, 246])
        picture[mask] = np.clip(ink * shade[mask][:, None], 0, 252)
        solid_mask = Image.fromarray(mask.astype('uint8') * 255)
        edge = mask & ~np.asarray(solid_mask.filter(ImageFilter.MinFilter(7)), bool)
        picture[edge] = [62, 75, 86]
    return Image.fromarray(picture.astype('uint8')).resize((w, h), Image.Resampling.LANCZOS)


def section(image, detail, view):
    """The seated shaft with the near half of its supports cut away, framed below the main picture."""
    key, shown = detail['axis'], [i for i in detail['show'] if i != detail['axis']]
    m = parts[key][2]
    upright = abs(m[1, 0]) > .5
    eye = detail.get('eye', [0, 0, -1] if abs(m[2, 0]) < .5 else [np.sign(view[0]), 0, 0])
    panel = cutaway(key, shown, eye, detail.get('width', 76))
    if upright:
        panel = panel.rotate(-90 if m[1, 0] > 0 else 90, expand=True)
    pad = 18
    framed = Image.new('RGB', (panel.width + 2*pad, panel.height + 2*pad), 'white')
    framed.paste(panel, (pad, pad))
    ImageDraw.Draw(framed).rounded_rectangle((2, 2, framed.width-3, framed.height-3), 14, outline=(90, 169, 136), width=5)
    ink = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()
    if upright:
        result = Image.new('RGB', (ink[2] + framed.width + 60, max(image.height, framed.height)), 'white')
        result.paste(image)
        result.paste(framed, (ink[2] + 60, (result.height - framed.height) // 2))
    else:
        result = Image.new('RGB', (image.width, ink[3] + 20 + framed.height), 'white')
        result.paste(image)
        result.paste(framed, ((image.width - framed.width) // 2, ink[3] + 20))
    return result

@cache
def pegs(design):
    """Ends of the pins moulded on a connector."""
    result, stack = [], [(design, np.eye(4))]
    while stack:
        name, base = stack.pop()
        for child, m in assembly.lib.refs(name):
            if re.match(r'con(nect|fric)\d*\.dat', str(child).split('/')[-1]):
                heights = assembly.lib.triangles(child)[..., 1]
                result.append(assembly.placed(np.array([[0, heights.min(), 0], [0, heights.max(), 0]]), base @ m))
            elif str(child).startswith('s/'):
                stack.append((child, base @ m))
    return result


PLACED = 0  # The first rows of a step are parts from earlier steps.
# Here a hole or a pin end would cover an arrowhead, so the plan places the arrows in the open gaps.
OPEN_GAPS = {'fit-1', 'fit-4', 'fit-20', 'fit-30', 'fit-108', 'fit-136', 'fit-209', 'fit-229', 'fit-238', 'fit-247', 'fit-256', 'fit-268', 'fit-277'}
PLANNED = False


def joints(library, rows, loose=pull.joints):
    """Add moulded pins, so that their holes and arrows are drawn like those of separate pins."""
    yield from loose(library, rows)
    poses = []
    for _, _, centre, turn in rows:
        pose = np.eye(4)
        pose[:3, :3], pose[:3, 3] = np.reshape(turn, (3, 3)), centre
        poses.append(pose)
    # The link's socket snaps onto the ball, which is ten units from the pin's collar.
    for i, row in enumerate(rows[PLACED:], PLACED):
        if row[0] != '6628':
            continue
        axis = poses[i][:3, 0]
        ball = poses[i][:3, 3] - 10*axis
        for k, other in enumerate(rows[PLACED:], PLACED):
            if other[0] != '32005':
                continue
            end = poses[k][:3, 3] + 100*poses[k][:3, 2]
            if np.linalg.norm(ball-end) < 1:
                yield i, k, axis, (ball-8*axis, ball+8*axis), (end-6*axis, end+6*axis)
    for i, row in enumerate(rows):
        for ends in pegs(row[0] + '.dat') if row[0] in ('48989', '55615', '87082') else []:
            a, b = assembly.placed(ends, poses[i])
            axis, length = (b - a) / np.linalg.norm(b - a), np.linalg.norm(b - a)
            earlier = PLACED if i < PLACED else 0
            for k, other in enumerate(rows[earlier:], earlier):
                for start, end in assembly.placed(np.array(library.holes(other[0] + '.dat')).reshape(-1, 3), poses[k]).reshape(-1, 2, 3):
                    low, high = sorted(((start - a) @ axis, (end - a) @ axis))
                    if k != i and max(i, k) >= PLACED and np.linalg.norm(np.cross(start - a, axis)) < 1 and np.linalg.norm(
                            np.cross(end - a, axis)) < 1 and min(high, length) - max(low, 0) > 3:
                        yield i, k, axis, (a, b), (start, end)


pull.joints = joints


def one_way(library, rows, way, arrows):
    """Where a loose pin goes into a loose beam, keep only the arrow from the pin to the hole."""
    tips = [end + way[i] for i, k, _, ends, _ in joints(library, rows) if way[i].any() and way[k].any() for end in ends]
    kept = []
    for n, arrow in enumerate(arrows):
        a, b = np.array(arrow, float)
        back = any(np.allclose([a, b], other[::-1], atol=5) for m, other in enumerate(arrows) if m != n)
        if not back or any(np.linalg.norm(a - tip) < 5 for tip in tips):
            kept.append(arrow)
    return kept


def pulled(library, rows, moves, shifted=pull.pull):
    """Aim arrows only at holes and pins that a moving part really joins, not at others on the same line."""
    way = np.zeros((len(rows), 3))
    for ids, vector in moves:
        way[ids] = vector
    pull.joints = lambda *of: (j for j in joints(*of) if np.any(way[j[0]] != way[j[1]]))
    try:
        # The loose pair at the coin slot first drops between the rails,
        # then slides sideways. The two explicit arrows trace that elbow.
        if len(rows) == 12 and rows[9][0] == '6558' and rows[0][0] == '64178':
            return rows, []
        # The second ball pin has only three units of air after clearing
        # the socket. A longer pull would hit the ball on the opposite wall.
        if len(rows) == 12 and rows[-1][0] == rows[-2][0] == '6628':
            point = np.array(rows[-1][2])
            direction = np.reshape(rows[-1][3], (3, 3))[:, 0]
            return rows, [[(point - 14*direction).tolist(), point.tolist()]]
        moved, arrows = shifted(library, rows, moves)
        return moved, [] if PLANNED else one_way(library, rows, way, arrows)
    finally:
        pull.joints = joints


pull.pull = pulled


def cable_parts(step):
    result = []
    for key in step.get('routes',[]):
        route = plan['routes'][key]
        code = lead.solid(draw,'lead-'+key,*lead.lead(route,parts))
        result.append((code,route['colour'],np.eye(4),key not in step.get('fixedRoutes',[])))
    return result


def loose_cable():
    """The free end of the colour sensor lead stays off to one side until step 169."""
    route = plan['routes']['4'].copy()
    route.pop('to')
    route.update(level=[0, 0, -1], points=route['points'][:5] + [
        [360, -85, -85], [488, -70, -130], [700, -70, -86], [765, -70, -45]])
    return route


@cache
def tail():
    route = loose_cable()
    return lead.solid(draw, 'loose-4', *lead.lead(route, parts)), route['colour']


def plate(index, temp):
    # Only the free end extends outside the assembly. Keep the same close-up
    # on the connection, drawing the loose wire in pale grey wherever visible.
    render = draw.raster

    def include_wire(items, *args, **kw):
        for design, _, pose, _ in items:
            if design == '95650':
                move = assembly.shift(*(pose[:3, 3] - parts[298][2][:3, 3]))
                items = [*items, (*tail(), move, False)]
                break
        return render(items, *args, **kw)

    if 156 < index < 169:
        draw.raster = include_wire
    try:
        return assembly_step(index, temp)
    finally:
        draw.raster = render


def assembly_step(index, temp):
    global PLACED, PLANNED
    frame = frames[index-1]
    PLACED = len(frame.before)
    step = frame.step
    PLANNED = step['id'] in OPEN_GAPS
    if step.get('routes'):
        return wiring(step)
    if step['id'] == 'fit-152':
        return ball_pins(index, frame, temp)
    old = [parts[i] for i in frame.before]
    groups = [([parts[i] for i in ids],shift) for ids,shift in frame.pull]
    # Near views crop the model and add a small picture of the whole. A step drawn alone keeps the full view.
    draw.SMALL = 0 if step.get('alone') else 56
    image = draw.auto(temp/'plate.png', index, old, groups, step['eye'],
                      whole=bool(step.get('join')), view=not step.get('alone'), boxparts=tray(step["refs"]),
                      hand=step.get('arrows', ()),
                      W=1400,H=1120)
    print(index,step['id'],draw.REPORT.get(index),flush=True)
    if step['id'] in INNER_HOLES:
        image = inner_holes(image, frame, temp)
    if 'detail' in step:
        image = section(image, step['detail'], step['eye'])
    if 'cables' in step:
        key, = [key for key, route in plan['routes'].items() if route['from'] in step['refs']]
        image = socket_panel(image, key)
    if step['id'] == 'join-229':
        image = connection_panel(image, temp)
    return image


def ball_pins(index, frame, temp):
    """Two separate views. Each pin enters from inside the frame."""
    context = [parts[i] for i in frame.before]
    result = Image.new('RGB', (1400, 1480), 'white')
    for j, (ids, shift) in enumerate(frame.pull):
        group = [([parts[i] for i in ids], shift)]
        eye = [.85, -.38, -.58 if not j else .58]
        image = draw.auto(temp/'ball.png', index, context, group, eye,
                          boxparts=tray(ids), W=1400, H=730)
        result.paste(image, (0, j*750))
        context.extend(parts[i] for i in ids)
    return result


def beneath(image, height=380):
    ink = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()
    result = Image.new('RGB', (max(image.width, 1400), ink[3] + height + 40), 'white')
    result.paste(image)
    return result, ink[3]+20


def socket_panel(image, key):
    """Device end, before the assembly goes onto the robot."""
    result, top = beneath(image)
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    label = ImageDraw.Draw(result)
    code, ink, _, _ = cable_parts({'routes': [key]})[0]
    pose = lead.ends(route, parts)[0]
    axis, latch = pose[:3,2], pose[:3,1]
    eye = .55*axis-.95*pose[:3,0]+.8*latch
    for j, pullback in enumerate([53, 0]):
        centre = pose[:3,3] + (31-j*20)*axis + 4*latch
        x, y = (draw.camera(eye)@centre)[:2]
        scale = 4.6
        cable = (code, ink, assembly.shift(*(pullback*axis)), True)
        context = [(*parts[route['from']], False)]
        pixels, _ = draw.raster(context+[cable], eye, 670, 380,
                                (x-335/scale, y-190/scale, scale), 2)
        left = 14+j*700
        result.paste(Image.fromarray(pixels.astype('uint8')), (left, top))
        label.rounded_rectangle((left, top, left+670, top+380), 12, outline=colour, width=5)
        text = key if j else f"1 × {route['cm']} cm"
        width = 74 if j else 226
        label.rounded_rectangle((left+9, top+9, left+9+width, top+70), 10, fill=colour)
        label.text((left+9+width/2, top+40), text, font=draw.F(35), fill='white', anchor='mm')
    return result


def stop_panel(image, pose):
    """Paired stops at home, looking straight down the two axles.

    The small L-beam in front hides the bush behind it, so it is drawn as a faint shape only.
    """
    result, top = beneath(image, 390)
    for j, ids in enumerate(((110, 132), (120, 124))):
        eye = [0, 0, -1 if not j else 1]
        ends = np.array([(draw.camera(eye)@pose[i][2][:3, 3])[:2] for i in ids])
        scale, middle = 10, np.array([340, 225])
        origin = ends.mean(0) - middle/scale
        cover, behind = ([108], [109, 123, 125]) if not j else ([118], [119, 123, 131])
        views = [draw.raster([(*pose[i], i in ids) for i in [*hidden, *behind, *ids]], eye, 680, 390, (*origin, scale), 2)[0]
                 for hidden in ([], cover)]
        picture = Image.fromarray((.8*views[0] + .2*views[1]).astype('uint8'))
        gap(ImageDraw.Draw(picture), (ends - origin)*scale, 9*scale)
        left = 24+j*735
        result.paste(picture, (left, top))
        ImageDraw.Draw(result).rounded_rectangle((left, top, left+680, top+390), 12, outline=draw.GREEN, width=5)
    return result


def supplies(image):
    """Backing template and a side elevation of the separate catch strip."""
    result, top = beneath(image, 550)
    p = ImageDraw.Draw(result)
    ink, card, blue = '#243f50', '#f4d298', '#9cd6ee'
    for a, b in [(24, 557), (585, 1439)]:
        p.rounded_rectangle((a, top, b, top+540), 12, outline=draw.GREEN, width=5)

    def label(x, y, text, size=34):
        p.text((x, top+y), text, font=draw.F(size), fill=ink, anchor='mm')

    def polygon(points, colour):
        p.polygon([(x, top+y) for x, y in points], fill=colour, outline=ink, width=4)

    def line(points, colour=ink, width=4):
        p.line([(x, top+y) for x, y in points], fill=colour, width=width)

    # 72 by 50, notch 44 by 10. Dimensions include the thickness of the tape.
    label(290, 53, '72 × 50 × 4 mm')
    polygon([(75, 111), (507, 111), (507, 411), (423, 411), (423, 351),
             (159, 351), (159, 411), (75, 411)], card)
    line([(159, 424), (159, 460), (423, 460), (423, 424)])
    label(291, 500, '44 × 10 mm')
    # Enlarged leading edge. The strip sits below the bed, clear of all wires.
    x0, y0, scale = 946, 180, 4.2

    def bed(x, y):
        return x0+scale*(.938*x-.345*y), y0-scale*(.345*x+.938*y)

    def block(x, y, l, h, colour):
        polygon([bed(x, y), bed(x+l, y), bed(x+l, y+h), bed(x, y+h)], colour)

    block(-77, -7, 77, 7, '#bac6cd')
    block(-48, 0, 4, 50, card)
    for i, colour in enumerate(('#f29f89', '#ffd574', '#b2d99a')):
        block(-44, i*13.25, 31, 13.25, colour)
    block(-1, 19.6, 8, 18, '#c9d2d9')
    label(1180, 50, '300 × 96 mm')
    def strip(x):
        return x0+scale*x, y0+scale*(40+.18*x)
    polygon([strip(-15), strip(108), (strip(108)[0], strip(108)[1]+10),
             (strip(-15)[0], strip(-15)[1]+10)], blue)
    line([(x0+12, y0), (x0+48, y0), (x0+48, strip(0)[1]), (x0+12, strip(0)[1])])
    label(1075, 261, '40 mm')
    line([(strip(-15)[0], 368), (strip(-15)[0], 390), (x0, 390), (x0, 368)])
    label(913, 430, '15 mm')
    line([(1110, 320), (1360, 365), (1360, 320), (1110, 320)], draw.GREEN)
    label(1240, 290, '100')
    label(1390, 340, '18', 29)
    return result


def gap(pen, centres, radius):
    """Mark the distance between two round parts above them."""
    along = (centres[1]-centres[0]) / np.linalg.norm(centres[1]-centres[0])
    up = np.array([along[1], -along[0]])
    if up[1] > 0:
        up = -up
    edges = centres[0] + radius*along, centres[1] - radius*along
    for edge, way in zip(edges, (-along, along), strict=True):
        pen.line([tuple(edge - 25*up), tuple(edge + 135*up)], fill=draw.GREEN, width=4)
        tip = edge + 115*up
        pen.line([tuple(tip + 20*way), tuple(tip + 75*way)], fill=draw.GREEN, width=8)
        pen.polygon([tuple(tip), tuple(tip + 30*way + 13*up), tuple(tip + 30*way - 13*up)], fill=draw.GREEN)
    pen.text(tuple(np.mean(edges, 0) + 165*up), '3 mm', font=draw.F(35), fill=draw.GREEN, anchor='mm')


INNER_HOLES = {'fit-261': [260, 262, 261], 'fit-265': [260, 261], 'fit-272': [270, 269, 271],
               'join-279': [279, 289, 292], 'join-298': [277, 278], 'join-259': [10, 7]}


def inner_holes(image, frame, temp):
    """Look straight through each beam that the frame will hide."""
    keys = [*frame.before, *(i for ids, _ in frame.pull for i in ids)]
    rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in map(parts.get, keys)]
    changes = np.zeros((len(keys), 3))
    for ids, offset in frame.pull:
        for i in ids:
            changes[keys.index(i)] = offset
    rings = draw.marks(rows, changes)
    result, top = beneath(image, 245)
    inside = INNER_HOLES[frame.step['id']]
    left = 700 - 210*len(inside)
    for key in inside:
        visible = [r for r in rings if keys[r[2].row] == key]
        if not visible:
            raise ValueError(f'Missing inner hole on {key}')
        old = [parts[key]] if key in frame.before else []
        new = [] if old else [(*parts[key], changes[keys.index(key)])]
        eye = [0, 0, -1 if key in (7, 10, 279, 289, 292) else 1]
        focus = None
        if 'join' in frame.step:
            x, y = (draw.camera(eye)@np.array(visible[0][0]))[:2]
            focus = ([x-49, y-29], [x+49, y+29])
        panel = draw.step(temp/'detail.png', None, old, new, eye, focus=focus, rings=visible,
                          W=404, H=245, boxparts=[])
        if draw.step.hidden:
            raise ValueError(f'Hidden inner hole on {key}')
        result.paste(panel, (left, top))
        ImageDraw.Draw(result).rounded_rectangle((left, top, left+404, top+245), 12,
                                                 outline=(90, 169, 136), width=5)
        left += 420
    return result


def connection_panel(image, temp):
    """Look into both sockets from inside the frame, one side at a time."""
    result, top = beneath(image, 395)
    for j, (ball, link) in enumerate(((152, 255), (153, 258))):
        old = [parts[151], parts[ball]]
        new = [(*parts[link], np.zeros(3))]
        m = parts[link][2]
        centre = m[:3, 3]
        normal = m[:3, 1] * (-1 if j == 0 else 1)
        eye = normal + np.array([.6, -.48, 0])
        mark = draw.socket_marks.Socket(2, '32005', tuple(centre.tolist()), None)
        rings = [(centre + 7*normal, normal, mark)]
        x, y = (draw.camera(eye)@centre)[:2]
        focus = ([x-43, y-24], [x+43, y+24])
        detail = draw.step(temp/'link.png', None, old, new, eye, rings=rings, W=672, H=395,
                           focus=focus, boxparts=[])
        if draw.step.hidden:
            raise ValueError(f'Hidden socket on link {link}')
        left = 15 + j*700
        result.paste(detail, (left, top))
        ImageDraw.Draw(result).rounded_rectangle((left, top, left+672, top+395), 12,
                                                 outline=(90, 169, 136), width=5)
    return result


def wiring(step):
    leads = cable_parts(step)
    wire = step['id'].startswith('wire-')
    pose = parts if wire else crank_pose(plan['homeAdvance'])
    items = [(*pose[i],not wire) for i in plan['cover']['refs']]
    image = draw.straight(items+leads,step['eye'],1490,1120)
    if not wire:
        return supplies(stop_panel(image, pose))
    key = step['routes'][-1]
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    plate = Image.new('RGB',(1490,1500),'white')
    plate.paste(image,(0,0))
    label = ImageDraw.Draw(plate)
    ends = [*zip((route['from'],307),lead.ends(route,parts))]
    if step.get('cables'):
        label.rounded_rectangle((28,24,315,104),16,fill=colour)
        label.text((172,64),f"1 × {route['cm']} cm",font=draw.F(38),fill='white',anchor='mm')
    else:
        ends = ends[1:]  # An earlier step took this cable and plugged in the other end.
    for j,(i,pose) in enumerate(ends):
        axis,latch = pose[:3,2],pose[:3,1]
        # Show the real keyed plug just before seating. The large view shows the seated ends.
        eye = .55*axis-.95*pose[:3,0]+.8*latch
        centre = pose[:3,3]+31*axis+4*latch
        x,y = (draw.camera(eye)@centre)[:2]
        scale = 4.6
        code,c,_,_ = leads[-1]
        free = (code,c,assembly.shift(*(53*axis)),True)
        context = [(*parts[i],False)]
        pixels,_ = draw.raster(context+[free],eye,700,330,
                                 (x-350/scale,y-165/scale,scale),2)
        left = 25+j*740 if len(ends) > 1 else 395
        plate.paste(Image.fromarray(pixels.astype('uint8')),(left,1140))
        label.rounded_rectangle((left,1140,left+700,1470),10,outline=colour,width=5)
        label.rounded_rectangle((left+10,1150,left+82,1222),10,fill=colour)
        label.text((left+46,1186),key,font=draw.F(41),fill='white',anchor='mm')
    return plate


def cover():
    spec = plan['cover']
    pose = crank_pose(plan['homeAdvance'])
    items = [(*pose[i], True) for i in spec['refs']]
    return draw.straight(items+cable_parts(spec),spec['eye'],1500,1180)


def generate():
    parser = ArgumentParser()
    parser.add_argument('--only',help='comma-separated step numbers or stable IDs')
    parser.add_argument('--data',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--cover',action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.check:
        check_assembly()
        if reader() != json.loads((OUT/'model.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate model.json with --data')
        for name in ['cover', *range(1, len(frames)+1)]:
            with Image.open(OUT/f'{name}.webp') as page:
                page.load()
                if page.getexif().get(0x8298) != CREDIT:
                    raise SystemExit(f'Check the credit on {name}')
        print(f'{len(tray(parts))} pieces, {len(frames)} steps plus cover. Reader and image credits match.')
        return
    if args.data:
        doc = reader()
        (OUT/'model.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        return
    selected = args.only.split(',') if args.only else []
    if not selected or args.cover:
        save(cover(),'cover')
    if args.cover:
        return
    with TemporaryDirectory() as folder:
        for index,frame in enumerate(frames,1):
            if not selected or str(index) in selected or frame.step['id'] in selected:
                save(plate(index,Path(folder)),index)

if __name__=='__main__':
    generate()
