"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
import re
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import sys
import os
from functools import cache

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / loc) for loc in ('cad', 'cad/variants', 'tools/hole-marks', 'tools')]
import assembly
import step_plan
from lead_tray import add_leads
import draw
import keyed_leads as lead
import pull
import sight

# Use a repeatable 30 degree grid to choose alternative views.
views = sight.views()[::3]
sight.views = lambda: views

plan, rows, frames = step_plan.load(HERE)
parts = {key: (s.split()[-1][:-4], int(s.split()[1]), assembly.reference(s.split())[1])
         for key, s in rows.items()}
draw.PAL[28] = '958a73'
draw.CUPS = True
if os.environ.get('EV3_NATIVE_PIXELS') == '1':
    from project import raster
    draw.raster = raster

OUT = ROOT / 'robots' / HERE.name / 'guide'
CREDIT = ('DroidBot Model C | Sanjay and Arvind Seshan / FLL Tutorials. Redrawn by Brick Studio '
          'with 3-hole motor guides instead of 5, split charging rail and eight cables. '
          'CC BY-NC-SA 4.0. LDraw.org parts CC BY 2.0 and 4.0. '
          'https://flltutorials.com/en/robotgame/building/one%20kit%20build/2018/06/18/DroidBot-Model-C.html')


# When the shaft passes through a row of parts, the first one can hide the rest.
ALIGN = {
    'caster-right-axle', 'caster-left-axle', 'right-caster-end', 'left-caster-end',
    'left-frame-stud', 'right-frame-stud', 'right-head-pins', 'left-head-pins',
    'feet-axle', 'right-shafts', 'left-shafts',
    'bottom-axle', 'switch-axle',
}


def alignment(frame):
    """Look into each receiving hole, from the entry side, in insertion order."""
    global PLACED
    import socket_marks
    ids = frame.before.copy()
    PLACED = len(ids)
    offsets = [[0, 0, 0]] * len(ids)
    for group, vector in frame.pull:
        offsets.extend([vector]*len(group))
        ids.extend(group)
    rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in map(parts.get, ids)]
    direction = np.array(offsets[-1], float)
    direction /= np.linalg.norm(direction)
    up = (0, 0, -1) if abs(direction[1]) > .5 else (0, -1, 0)
    cam = draw.camera(direction, up)
    marks = [(centre, hole) for centre, normal, hole in draw.marks(rows, np.array(offsets))
             if normal @ direction > .99]
    marks.sort(key=lambda item: (round(cam[1] @ item[0]), -round(direction @ item[0])))
    # The part nearest the camera goes first. Show up to four positions per line.
    if not marks:
        raise ValueError(frame.step['id'])
    # Parallel axles have separate insertion paths, each starting at the near face.
    split = frame.step['id'] in ('right-shafts', 'left-shafts')
    if split:
        top = round(cam[1] @ marks[0][0])
        boundary = sum(round(cam[1] @ point) == top for point, _ in marks)
        if boundary == len(marks):
            raise ValueError(frame.step['id'])
        cols = max(boundary, len(marks) - boundary)
    else:
        cols = (len(marks)+1)//2 if len(marks) > 4 else len(marks)
    size, scale = 360, 5.
    panel = Image.new('RGB', (size*cols, size*((len(marks)+cols-1)//cols)), 'white')
    for k, (target, hole) in enumerate(marks):
        row, column = divmod(k, cols)
        if split and k >= boundary:
            row, column = 1, k - boundary
        p = parts[ids[hole.row]]
        centre = (cam @ target)[:2]
        px, _ = draw.raster([(*p, False)], direction, 324, 324,
                            (*(centre-162/scale), scale), 2, up)
        tile = Image.fromarray(px.astype('uint8')).convert('RGBA')
        pen = ImageDraw.Draw(tile)
        if hole.arm is not None:
            pts = socket_marks.cross_outline(target, direction, hole.arm)
            points = [tuple((cam @ (v-target))[:2]*scale+162) for v in pts]
            socket_marks.draw_cross(pen, points, draw.GREEN, 4)
        else:
            pen.ellipse((116, 116, 208, 208), outline='white', width=14)
            pen.ellipse((119, 119, 205, 205), outline=draw.GREEN, width=8)
        pen.rounded_rectangle((0, 0, 63, 63), 9, fill=draw.DARK)
        pen.text((32, 32), str((column if split else k)+1), font=draw.F(35), fill='white', anchor='mm')
        panel.paste(tile, (column*size+18, row*size+18))
    return panel


EXTRA = {'right-wheel', 'left-wheel', 'drives', 'fit-drive', 'left-frame-join', 'right-frame-join', 'right-top-join',
         'left-top-join', 'charge-gap', 'left-middle', 'right-corner', 'left-corner'}


def sliding_lead(x, y):
    from threading_lead import sliding
    key = f'thread-{x}-{y}'
    return lead.solid(draw, key, *sliding(parts, x, y)), plan['routes']['4']['colour'], np.eye(4), True


def assembly_detail(index, frame, *, face=False):
    """Supplement an axial view with the side approach or exposed tips."""
    if index in (21, 29):
        # Looking straight at the outer face of the installed rim, then the reverse.
        rim, tyre = frame.step['join'][1], frame.step['join'][0]
        pair = Image.new('RGB', (1520, 760), 'white')
        for column, sign in enumerate([1, -1]):
            eye = (0, 0, sign * np.sign(parts[rim][2][2, 3]))
            view = draw.straight([(*parts[k], True) for k in (rim, tyre)], eye, 680, 680)
            pair.paste(view, (column*760+40, 40))
        pen = ImageDraw.Draw(pair)
        pen.line([(35, 79), (71, 115), (137, 30)], fill=draw.GREEN, width=19, joint='curve')
        for y in (35, 120):
            pen.line([(807, y), (892, 155-y)], fill='#bd3030', width=18)
        return pair

    if index in (6, 15):
        from threading_lead import between
        lead4 = lead.solid(draw, 'between', *between())
        items = [(lead4, plan['routes']['4']['colour'], np.eye(4), True)]
        for k in ([8, 9] if index == 6 else range(1, 18)):
            name, colour, pose = parts[k]
            if index == 6:
                pose = assembly.shift(0, 0, 45 if k == 9 else -45) @ pose
            items.append(('95646c01' if k == 1 else name, colour, pose, index == 6))
        view = draw.straight(items, (.08, -1, -.23), 1500, 760)
        plaque(view, plan['routes']['4'], '4', frame.step)
        return view

    sign = -1 if index in (94, 95, 96, 124) else 1
    origin = 180*sign
    (group, (dx, dy, dz)), = frame.pull
    if index in (94, 102, 117, 124):
        fixed = {94:[18,19,21,22], 102:[24,25,27,28], 117:[11,130,38], 124:[15,137,30]}[index]
        z = 120*sign
        eye = (1, -.07, -.23*sign)
        y = -65 if index in (94, 102) else -160
        arrows = [((0,y,origin+z), (0,y,origin)), ((0,y,origin), (0,y+42,origin))]
    else:
        z, eye = 0, (0, -.08, sign)
        fixed = {95:[60,30,31,231,32], 103:[63,38,39,40], 96:[33,34], 104:[41,42]}[index]
        holes = {95:[-280,-200,-120,-20], 103:[-280,-200,-20], 96:[60,80], 104:[60,80]}[index]
        arrows = [((x,dy-10,origin), (x,12 if x == -280 else 32,origin)) for x in holes]

    if face:
        # Wheel support at X = 20. Its two upward pegs start where the beam arrives.
        fixed = fixed[:1]
        z, eye = 0, (0, -.08, sign)
        arrows = [((x,-82,origin), (x,-49,origin)) for x in (0,40)]
    items = [(*parts[i], True) for i in fixed]
    items.extend((p,c,assembly.shift(dx,dy,z)@m,True) for p,c,m in map(parts.get,group))
    lo, hi = draw.frame(items, eye)
    w, h = 1380, 740
    scale = min((w-140)/(hi-lo)[0],(h-160)/(hi-lo)[1])
    image = draw.straight(items, eye, w, h, zoom=scale)
    pen = ImageDraw.Draw(image)

    def px(point):
        return ((draw.camera(eye) @ point)[:2] - (lo+hi)/2)*scale + [w/2,h/2]

    for start, end in arrows:
        a, b = px(start), px(end)
        length = np.linalg.norm(b-a)
        along = (a-b)/length
        across = np.array([-along[1],along[0]])
        head = min(length*.65, 36)
        for rim, color in ((4,'white'),(0,draw.GREEN)):
            pen.line([tuple(a),tuple(b+along*head*.8)],color,width=14+2*rim)
            base = b+(head+rim)*along
            pen.polygon([tuple(b-2*rim*along), tuple(base+(.58*head+rim)*across),
                         tuple(base-(.58*head+rim)*across)],color)
    if index in (94, 102) and not face:
        second = assembly_detail(index, frame, face=True)
        pair = Image.new('RGB', (w, 2*h), 'white')
        pair.paste(image)
        pair.paste(second, (0,h))
        return pair
    return image


def reader():
    doc = step_plan.reader(plan, rows)
    for step, target in zip(plan["steps"], doc["steps"], strict=True):
        tag = step["id"]
        if tag in ALIGN | EXTRA:
            target["detail"] = 1
        if tag == "drives":
            target["parts"] += " 11146-0:1"
        elif tag == "plug-touch":
            continue
        elif tag in BENCH or tag in ("cable-1", "cable-3", "cable-b", "cable-c"):
            key = BENCH.get(tag, tag.split("-")[1].upper())
            cable = {25: 11145, 35: 11146, 50: 11147}[plan["routes"][key]["cm"]]
            target["parts"] = f"{cable}-0:1"
    return doc


def tray(ids):
    return [parts[i][:2] for i in ids]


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
    key, shown = detail['shaft'], [i for i in detail['parts'] if i != detail['shaft']]
    m = parts[key][2]
    upright = abs(m[1, 0]) > .5
    eye = detail.get('eye', [0, 0, -1] if abs(m[2, 0]) < .5 else [np.sign(view[0]) or 1, 0, 0])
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


def joints(library, rows, loose=pull.joints):
    """Add moulded pins, so that their holes and arrows are drawn like those of separate pins."""
    # A 3L axle has no internal socket. Only the two red bushes receive it.
    for joint in loose(library, rows):
        if rows[joint[1]][0] != '4519':
            yield joint
    poses = []
    for _, _, centre, turn in rows:
        pose = np.eye(4)
        pose[:3, :3], pose[:3, 3] = np.reshape(turn, (3, 3)), centre
        poses.append(pose)
    for i, row in enumerate(rows):
        for ends in pegs(row[0] + '.dat') if row[0] in ('48989', '55615', '87082') else []:
            a, b = assembly.placed(ends, poses[i])
            axis, length = (b - a) / np.linalg.norm(b - a), np.linalg.norm(b - a)
            for k, other in enumerate(rows):
                if max(i, k) < PLACED or i == k:
                    continue
                for start, end in assembly.placed(np.array(library.holes(other[0] + '.dat')).reshape(-1, 3), poses[k]).reshape(-1, 2, 3):
                    low, high = sorted(((start - a) @ axis, (end - a) @ axis))
                    if k != i and max(i, k) >= PLACED and np.linalg.norm(np.cross(start - a, axis)) < 1 and np.linalg.norm(
                            np.cross(end - a, axis)) < 1 and min(high, length) - max(low, 0) > 3:
                        yield i, k, axis, (a, b), (start, end)


pull.joints = joints


def pulled(library, rows, moves, shifted=pull.pull):
    """Aim arrows only at holes and pins that a moving part really joins, not at others on the same line."""
    way = np.zeros((len(rows), 3))
    for ids, vector in moves:
        way[ids] = vector
    pull.joints = lambda *of: (j for j in joints(*of) if np.any(way[j[0]] != way[j[1]]))
    try:
        return shifted(library, rows, moves)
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

@cache
def tail(key, first=True, count=24):
    """Part of a cable on a module. Keep the plug and the first bend."""
    route = plan['routes'][key]
    centres, rings, plugs = lead.lead(route, parts)
    seen = slice(0, count) if first else slice(-count, None)
    name = f'tail-{key}-{int(first)}-{count}'
    return lead.solid(draw, name, centres[seen], rings[seen], [plugs[0 if first else 1]])


@cache
def wired(key):
    route = plan['routes'][key]
    return lead.solid(draw, 'lead-' + key, *lead.lead(route, parts))


def context(index, frame, render):
    """Include attached leads in pale ink as part of the supporting assembly."""
    shown = set(frame.before) | set(frame.step.get('join', []))
    earlier = {s['id'] for s in plan['steps'][:index-1]}
    extra = []
    for key, route in plan['routes'].items():
        if key == '4' and index == 177:
            extra.append(sliding_lead(0, -20))
            continue
        plugged = any(name in earlier and socket == key for name, socket in BENCH.items())
        connected = 'cable-' + key.lower() in earlier
        device = route['from']
        if connected and device in shown and 1 in shown:
            code = wired(key)
        elif device in shown and (plugged or connected):
            code = tail(key)
        elif connected and 1 in shown:
            code = tail(key, False)
        else:
            continue
        move = next((way for group, way in frame.pull if device in group), (0,0,0))
        extra.append((code, route['colour'], assembly.shift(*move), False))

    def view(items, *args):
        # Do not add wires to a parts-box thumbnail.
        if len(items) > 1:
            items = [('95646c01' if p == '95646' else p,c,m,fresh) for p,c,m,fresh in items] + extra
        image = render(items, *args)
        view.z, view.new = render.z, render.new
        return image
    return view


def tilt(piece, key):
    """Start with the foot forward. The upper pin still lies on its insertion axis."""
    name, colour, pose = piece
    change = assembly.rotation(-10, 'z', [60,-240,0])
    if key in (202, 203):
        change = assembly.shift(*(assembly.placed(np.array([60,-60,0]), change) - [60,-60,0]))
    return name, colour, change @ pose


def approach(image, frame):
    """Side view of the horizontal approach before the last one-hole descent."""
    eye, shift = [0,0,-1], assembly.shift(180, -20, 0)
    items = [(*parts[k], False) for k in frame.before]
    items = [('95646c01' if p == '95646' else p,c,m,fresh) for p,c,m,fresh in items]
    items += [(p,c,shift@m,True) for p,c,m in map(parts.get,frame.step['join'])]
    items += [(tail(k),plan['routes'][k]['colour'], shift,False) for k in ('A','D')]
    items.append(sliding_lead(180, -20))
    items += [(wired(k),plan['routes'][k]['colour'],np.eye(4),False) for k in ('1','2','3')]
    w, h = image.width, 555
    side = draw.straight(items, eye, w, h)
    lo, hi = draw.frame(items,eye)
    scale = min((w-30)/(hi[0]-lo[0]), (h-30)/(hi[1]-lo[1]))
    x, y = (((np.array([160,-140]) - (lo+hi)/2)*scale)+[w/2,h/2]).astype(int)
    pen = ImageDraw.Draw(side)
    pen.line([(x+54,y),(x,y),(x,y+57)],fill=draw.GREEN,width=11)
    pen.polygon([(x-22,y+50),(x+22,y+50),(x,y+84)],fill=draw.GREEN)
    pen.rounded_rectangle((3,3,w-4,h-4),18,outline=(90,169,136),width=5)
    result = Image.new('RGB',(w,image.height+h+20),'white')
    result.paste(image)
    result.paste(side,(0,image.height+20))
    return result


def plate(index, temp):
    global PLACED
    frame = frames[index-1]
    PLACED = len(frame.before)
    # Both the axle beside the tyre and the beam below the leads have short approaches.
    pull.GAP = 0 if index in (94,102,117,124,177) else 3 if frame.step['id'] in ('bottom-axle', 'right-top-join', 'nose-join') else 12
    step = frame.step
    if step.get('routes'):
        return wiring(frame)
    if step['id'].startswith('plug-'):
        return bench(step)
    old = [parts[i] for i in frame.before]
    groups = [([parts[i] for i in ids],shift) for ids,shift in frame.pull]
    if step['id'] == 'battery':
        groups = [([('95646c01', 15, parts[1][2])], [0, 0, 0])]
    # Near views crop the model and add a small picture of the whole. A step drawn alone keeps the full view.
    draw.SMALL = 0 if step.get('alone') else 56
    if step['id'] in ('right-top-fit', 'left-top-fit'):
        groups = [([tilt(parts[i], i) for i in ids], shift) for ids,shift in frame.pull]
    previous = draw.raster
    if index > 80:
        draw.raster = context(index,frame,previous)
    try:
        image = draw.auto(temp/'plate.png', index, old, groups, step['eye'],
                      whole=bool(step.get('join')), view=not step.get('alone'), boxparts=tray(step["refs"]),
                      hand=step.get('arrows', ()),
                      W=1400,H=1120)
    finally:
        draw.raster = previous
    print(index,step['id'],draw.REPORT.get(index),flush=True)
    if step['id'] == 'drives':
        # The lead is picked together with the motors and plugged in later.
        # Append its own counted tray after the motor thumbnails.
        spec = {'leadTrays': {'drives': [plan['routes']['4']['cm'], 1]}}
        label = add_leads(Image.new('RGB', (580, 132), 'white'), index, spec,
                          {'id': 'drives', 'refs': []})
        image.paste(label.crop((110, 0, 580, 132)), (300, 6))
    if step['id'] == 'nose-join':
        return approach(image, frame)
    if 'detail' in step:
        image = section(image, step['detail'], step['eye'])
    return image


BENCH = {'plug-gyro': '2', 'plug-a': 'A', 'plug-d': 'D', 'plug-touch': '4'}


def insert_arrow(image, pose, eye, offset, scale, midpoint):
    """Point into the centre of the socket mouth, along the outgoing plug axis."""
    cam = draw.camera(eye)
    origin = pose[:3, 3] - 4*pose[:3, 1]
    along = pose[:3, 2]

    def point(z):
        return ((cam @ (origin+z*along))[:2]-offset)*scale+midpoint

    tip, tail = point(9), point(31)
    back = (tail-tip) / np.linalg.norm(tail-tip)
    side = np.array([-back[1], back[0]])
    w = min(7, .95*scale)
    pen = ImageDraw.Draw(image)
    for border, colour in ((2, 'white'), (0, draw.GREEN)):
        pen.line([tuple(tail), tuple(tip+back*2*w)], colour, width=round(w+2*border))
        centre = tip+back*(3.6*w+border)
        pen.polygon([tuple(tip-2*border*back), tuple(centre+(1.6*w+border)*side),
                     tuple(centre-(1.6*w+border)*side)], colour)


def bench(step):
    key = BENCH[step['id']]
    route = plan['routes'][key]
    centers, rings, plugs = lead.lead(route, parts)
    code = lead.solid(draw, 'plug-' + key, centers[:24], rings[:24], plugs[:1])
    pose = plugs[0]
    axis, latch = pose[:3,2], pose[:3,1]
    eye = .55*axis - .95*pose[:3,0] + .8*latch
    items = [(*parts[route['from']], False), (code, route['colour'], assembly.shift(*(53*axis)), True)]
    image = draw.straight(items, eye, 1400, 1050)
    a, b = draw.frame(items, eye)
    insert_arrow(image, pose, eye, (a+b)/2, min([1370, 1020]/(b-a)), [700, 525])
    if step["id"] == "plug-touch":
        panel = Image.new("RGB", (image.width, image.height + 84), "white")
        panel.paste(image, (0, 84))
        image = panel
    plaque(image, route, key, step)
    return image


def plaque(image, route, key, step):
    label = ImageDraw.Draw(image)
    index = next(n for n, f in enumerate(frames, 1) if f.step is step)
    label.text((24,60), str(index), font=draw.F(70), fill=draw.DARK, anchor='lm')
    x = 1225 if step['id'] == 'cable-c' else 345
    label.rounded_rectangle((x-155,24,x+155,104),16,fill='#'+draw.PAL[route['colour']])
    label.text((x,64), f"{key}    {route['cm']} cm",font=draw.F(38),fill='white',anchor='mm')


def wiring(frame):
    step = frame.step
    if step['id'] == 'dock':
        return cover()
    leads = cable_parts(step)
    for other in BENCH.values():
        waiting = plan['routes'][other]
        if other not in step['routes'] and waiting['from'] in frame.before:
            leads.append((tail(other), waiting['colour'], np.eye(4), False))
    items = [(*parts[i], False) for i in frame.before]
    items = [('95646c01' if p == '95646' else p,c,m,fresh) for p,c,m,fresh in items]
    image = draw.straight(items+leads,step['eye'],1490,1120)
    key = step['routes'][-1]
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    plate = Image.new('RGB',(1490,1500),'white')
    plate.paste(image,(0,0))
    label = ImageDraw.Draw(plate)
    plaque(plate,route,key,step)
    for j,(i,pose) in enumerate(zip((route['from'],1),lead.ends(route,parts))):
        axis,latch = pose[:3,2],pose[:3,1]
        # Show the real keyed plug just before seating. The large view shows the seated ends.
        eye = .55*axis-.95*pose[:3,0]+.8*latch
        centre = pose[:3,3]+31*axis+4*latch
        x,y = (draw.camera(eye)@centre)[:2]
        scale = 4.6
        code, c = tail(key, j == 0, 18), route['colour']
        seated = key == '4' and j == 0
        free = (code,c,np.eye(4) if seated else assembly.shift(*(53*axis)),True)
        context = [(*parts[i],False)]
        pixels,_ = draw.raster(context+[free],eye,700,330,
                                 (x-350/scale,y-165/scale,scale),2)
        left = 25+j*740
        plate.paste(Image.fromarray(pixels.astype('uint8')),(left,1140))
        if not seated:
            insert_arrow(plate, pose, eye, [x, y], scale, [left+350, 1305])
        label.rounded_rectangle((left,1140,left+700,1470),10,outline=colour,width=5)
        label.rounded_rectangle((left+10,1150,left+82,1222),10,fill=colour)
        label.text((left+46,1186),key,font=draw.F(41),fill='white',anchor='mm')
    return plate


def cover():
    spec = plan['cover']
    items = [(*parts[i],True) for i in spec['refs']]
    items = [('95646c01' if p == '95646' else p,c,m,fresh) for p,c,m,fresh in items]
    return draw.straight(items+cable_parts(spec),spec['eye'],1500,1180)


def generate():
    parser = ArgumentParser()
    parser.add_argument('--only',help='comma-separated step numbers or stable IDs')
    parser.add_argument('--data',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--cover',action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.check:
        if reader() != json.loads((OUT/'model.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate model.json with --data')
        extra = [f'{i}-d' for i, f in enumerate(frames, 1) if f.step['id'] in ALIGN | EXTRA]
        for name in ['cover', *range(1, len(frames)+1), *extra]:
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
    if (not selected and not args.details) or args.cover:
        save(cover(),'cover')
    if args.cover:
        return
    with TemporaryDirectory() as folder:
        for index,frame in enumerate(frames,1):
            if not selected or str(index) in selected or frame.step['id'] in selected:
                if not args.details:
                    save(plate(index, Path(folder)), index)
                if frame.step['id'] in ALIGN:
                    save(alignment(frame), f'{index}-d')
                elif frame.step['id'] in EXTRA:
                    save(assembly_detail(index, frame), f'{index}-d')


if __name__ == '__main__':
    generate()
