"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
import re
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from parts import HERE, ROOT, assembly, plan, frames, parts, reader, tray, check_assembly
import draw
import keyed_leads as lead
import pull

OUT = ROOT / 'robots' / HERE.name / 'guide'
CREDIT = ('Egg Decorator Core | Filipp Sudanov after RoboCamp. Adapted and redrawn by '
          'Brick Studio, CC BY-SA 4.0. LDraw.org parts CC BY 2.0 and 4.0. '
          'https://www.youtube.com/watch?v=1yc62Ku6-4I')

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
    key, shown = detail['axle'], [i for i in detail['parts'] if i != detail['axle']]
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
    yield from loose(library, rows)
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

def plate(index, temp):
    global PLACED
    frame = frames[index-1]
    PLACED = len(frame.before)
    step = frame.step
    if step.get('routes'):
        return wiring(step)
    old = [parts[i] for i in frame.before]
    groups = [([parts[i] for i in ids],shift) for ids,shift in frame.pull]
    # Near views crop the model and add a small picture of the whole. A step drawn alone keeps the full view.
    draw.SMALL = 0 if step.get('alone') or step['id'] == 'brick-seat' else 56
    image = draw.auto(temp/'plate.png', index, old, groups, step['eye'],
                      whole=bool(step.get('join')), view='detail' not in step and not step.get('alone'), boxparts=tray(step["refs"]),
                      hand=step.get('arrows', ()),
                      W=1400,H=1120)
    print(index,step['id'],draw.REPORT.get(index),flush=True)
    if 'detail' in step:
        image = section(image, step['detail'], step['eye'])
    if step['id'] in ('motor-join', 'brick-seat'):
        # Remove the outline along the cut of the second view.
        for left, top, right, low in ((542, 6, 558, 565), (6, 548, 558, 565), (80, 6, 558, 20), (6, 80, 20, 565)):
            image.paste('white', (left + 818, top + 274, right + 818, low + 274))
    if step['id'] == 'brick-seat':
        # The whole robot is wide, so the second view stands below it.
        detail = image.crop((818, 274, 1382, 846))
        wide = draw.auto(temp/'plate.png', index, old, groups, step['eye'], whole=True, view=False, boxparts=[], W=1400, H=1120)
        number = wide.crop((0, 0, 170, 120))
        wide.paste('white', (0, 0, 170, 120))
        drawn = np.asarray(wide).min(axis=2) < 250
        top, low = np.flatnonzero(drawn.any(axis=1))[0] - 20, np.flatnonzero(drawn[:, 800:].any(axis=1))[-1] + 20
        image = Image.new('RGB', (1400, low - top + detail.height), 'white')
        image.paste(wide, (0, -top))
        image.paste(number, (0, 0))
        image.paste(detail, (820, low - top))
    return image

def prop(name, rings, colour):
    rings = np.asarray(rings)
    following = np.roll(rings,-1,axis=1)
    faces = np.concatenate([np.stack([rings[:-1],following[:-1],rings[1:]],axis=2),
                            np.stack([following[:-1],following[1:],rings[1:]],axis=2)]).reshape(-1,3,3)
    draw.TUBE[name+'.dat'] = (faces,np.full(len(faces),16))
    return (name,colour,np.eye(4),True)

# A 56 x 43 mm egg between the cups and a 10 mm pen in its holder, with the arm in the middle.
EGG = dict(centre=(-57, -20, 0), half=70, radius=53.75)
PEN = dict(at=(-60, 1.5), radius=12.5, tip=EGG['centre'][1] - EGG['radius'] - .5)
BANDS = (-158, -182)
SCREEN = (205, 228)


def supplies(marker=True, egg=True):
    """The egg, felt pen and rubber bands are reference shapes, outside the LEGO count."""
    a = np.linspace(0, 2*np.pi, 64, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    items = []
    if egg:
        x, y, z = EGG['centre']
        items.append(prop('egg', [np.column_stack((np.full_like(c, x + EGG['half']*np.sin(u)),
                     y + EGG['radius']*np.cos(u)*c, z + EGG['radius']*np.cos(u)*s))
                     for u in np.linspace(-np.pi/2, np.pi/2, 45)], 15))
    if marker:
        from scipy.spatial import ConvexHull
        (x0, z0), r, tip = PEN['at'], PEN['radius'], PEN['tip']
        ring = lambda y, q: np.column_stack((x0+q*c, np.full_like(s, y), z0+q*s))
        items.append(prop('pen', [ring(tip-250, 0), ring(tip-250, r-2), ring(tip-240, r), ring(tip-30, r),
                                  ring(tip-12, 4), ring(tip-10, 2), ring(tip, 1.2), ring(tip, 0)], 901))
        # Each band goes around the front of the pen and the back of both upright beams.
        outline = np.vstack([np.column_stack((x+q*c, z+q*s)) for x, z, q in
                             [(x0, z0, r+1.2), (-60, 100, 12)]] + [np.array([[-71.5, 50], [-48.5, 50]])])
        x, z = outline[ConvexHull(outline).vertices].T
        for y in BANDS:
            items.append(prop(f'band{-y}', [np.column_stack((x, np.full_like(x, y+d), z)) for d in (-3, 3)], 4))
    return items


def arc(centre, radius, start, stop):
    """An arrow around an upright shaft, seen from above."""
    x, y, z = centre
    return [(x + radius*np.sin(u), y, z - radius*np.cos(u)) for u in np.linspace(np.radians(start), np.radians(stop), 40)]


# Near views of the handling steps: view, middle, width in LDU and the movements to show. True adds an arrow head at the start.
KNOB = (160, -47, -20)
NEAR = {
    'open-cups': ((.5, -.55, -1), (118, -20, 0), 360, [(arc(KNOB, 36, -80, 150), True), ([(-12, -20, -62), (40, -20, -62)], False)]),
    'practice-egg': ((.5, -.55, -1), (55, -20, 0), 460, [(arc(KNOB, 36, -80, 150), True), ([(62, -20, -62), (16, -20, -62)], False)]),
    'pen': ((.95, -.4, -1), (-50, -140, 30), 330, []),
    'pen-height': ((.45, -.12, -1), (-55, -80, 0), 300, [([(-95, -190, 0), (-95, -110, 0)], False)]),
}


def near(items, eye, centre, width, moves, W=1400, H=1000):
    """A close view of the handling, with green arrows and a small picture of the whole robot."""
    # Seen from a little higher, so that the flat top of the EV3 stays light in the small picture.
    whole = draw.straight(items, (eye[0], min(eye[1], -.55), eye[2]), 380, 300)
    scale, cam = W / width, draw.camera(eye)
    middle = (cam @ np.array(centre, float))[:2]
    # The renderer outlines whatever touches its edge, so draw a margin and cut it off.
    pixels, _ = draw.raster(items, eye, W + 40, H + 40, (middle[0] - (W/2 + 20)/scale, middle[1] - (H/2 + 20)/scale, scale), 2)
    image, k = Image.fromarray(pixels.astype('uint8')).crop((20, 20, W + 20, H + 20)), 3
    sheet = Image.new('RGBA', (W*k, H*k), (0, 0, 0, 0))
    pen = ImageDraw.Draw(sheet)
    for points, both in moves:
        line = (np.array([(cam @ np.array(p, float))[:2] for p in points]) - middle) * scale * k + [W*k/2, H*k/2]
        ends = [(line[-1], line[-1] - line[-2])] + ([(line[0], line[0] - line[1])] if both else [])
        for colour, extra in (((255, 255, 255, 255), 5), (draw.GREEN + (255,), 0)):
            pen.line([tuple(p) for p in line], fill=colour, width=(12 + 2*extra)*k, joint='curve')
            for tip, way in ends:
                way = way / np.linalg.norm(way)
                side = np.array([-way[1], way[0]])
                pen.polygon([tuple(p) for p in (tip + way*(26 + 1.6*extra)*k, tip + (side*(22 + 1.6*extra) - way*(12 + extra))*k,
                                                tip - (side*(22 + 1.6*extra) + way*(12 + extra))*k)], fill=colour)
    sheet = sheet.resize((W, H), Image.Resampling.LANCZOS)
    image.paste(sheet, (0, 0), sheet)
    result = Image.new('RGB', (W + 420, H), 'white')
    result.paste(image)
    result.paste(whole, (W + 25, 25))
    ImageDraw.Draw(result).rounded_rectangle((W + 15, 15, W + 415, 335), 14, outline=(120, 200, 165), width=4)
    return result


def pattern_eggs(size=330):
    """One turn of each pattern as seen from the side, with the name that the screen shows."""
    k, half, deep = 3, 28, 21.5
    turn = np.linspace(-90, 90, 361)
    curves = {
        'Stripes': [(np.full_like(turn, 3.9*i), turn) for i in range(-2, 3)],
        'Waves': [(7.8*np.sin(np.radians(4*turn)), turn)],
        'Zigzag': [(np.abs(turn % 60 - 30)*.52 - 7.8, turn)],
        'Dots': [(np.array([5.2*i]), np.array([a])) for i in (-1, 0, 1) for a in range(-75 if i else -60, 76, 30)],
    }
    sheet = Image.new('RGB', (2*size, 2*size), 'white')
    for n, (name, lines) in enumerate(curves.items()):
        egg = Image.new('RGB', (size*k, size*k), 'white')
        pen, scale, middle = ImageDraw.Draw(egg), size*k/64, (size*k/2, size*k*.43)
        pen.ellipse((middle[0]-half*scale, middle[1]-deep*scale, middle[0]+half*scale, middle[1]+deep*scale),
                    fill=(250, 250, 247), outline=(120, 130, 138), width=3*k)
        for along, angle in lines:
            around = deep * np.sqrt(1 - (along/half)**2) * np.sin(np.radians(angle))
            points = [(middle[0] + x*scale, middle[1] + y*scale) for x, y in zip(along, around)]
            if len(points) > 1:
                pen.line(points, fill=(18, 97, 196), width=6*k, joint='curve')
            else:
                x, y = points[0]
                pen.ellipse((x-6*k, y-6*k, x+6*k, y+6*k), fill=(18, 97, 196))
        egg = egg.resize((size, size), Image.Resampling.LANCZOS)
        ImageDraw.Draw(egg).text((size/2, size*.9), name, font=draw.F(34), fill=(24, 48, 43), anchor='mm')
        sheet.paste(egg, (n % 2 * size, n // 2 * size))
    return sheet


def menu():
    """The EV3 from above with its screen and buttons, beside the four patterns."""
    up, k = (1, 0, 0), 3.2
    middle = (draw.camera((0, -1, 0), up) @ parts[1][2][:3, 3])[:2]
    pixels, _ = draw.raster([(*parts[1], True)], (0, -1, 0), 780, 1140, (middle[0] - 390/k, middle[1] - 570/k, k), 2, up)
    sheet = Image.new('RGB', (1560, 1140), 'white')
    sheet.paste(Image.fromarray(pixels.astype('uint8')), (0, 0))
    pen = ImageDraw.Draw(sheet)
    # The screen as the program shows it. The words are the same in every language.
    x, y = SCREEN
    for row, words in ((0, '<   Pattern   >'), (2, 'Waves'), (4, 'Centre: draw'), (6, 'Back: finish')):
        pen.text((x, y + row*32), words, font=draw.F(32, row == 2), fill=(24, 48, 43), anchor='lm')
    eggs = pattern_eggs(380)
    sheet.paste(eggs, (800, 190))
    return sheet


def clamped():
    """Placements with the reference egg between the cups. The model stores the cup 12.3 LDU further in."""
    slide, lever, worm = range(127, 137), range(97, 105), range(91, 97)
    shift = np.eye(4)
    shift[0, 3] = 12.3
    moves = [(slide, shift), (lever, turn((0, 0, 1), (200, 40, 0), 11.5)), (worm, turn((0, 1, 0), (160, 0, -20), 24*11.5))]
    result = dict(parts)
    for ids, move in moves:
        for i in ids:
            result[i] = (*parts[i][:2], move @ parts[i][2])
    return result


def turn(axis, centre, degrees):
    """Rotation about an axis through a point."""
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)
    a = np.radians(degrees)
    m = np.eye(4)
    m[:3, :3] += np.sin(a)*k + (1 - np.cos(a))*k@k
    m[:3, 3] = centre - m[:3, :3] @ np.array(centre, float)
    return m


def wiring(step):
    leads = cable_parts(step)
    k = step['id']
    if k == 'pattern-menu':
        return menu()
    wire = k.startswith('cable-')
    placed = parts if wire or k == 'open-cups' else clamped()
    items = [(*placed[i],not wire) for i in plan['cover']['refs']]
    if not wire:
        items.extend(supplies(k not in ('open-cups', 'practice-egg'), k!='open-cups'))
        if k=='start-program':
            leads = [(*item[:3],True) for item in leads]
        if k in NEAR:
            return near(items+leads, *NEAR[k])
    image = draw.straight(items+leads,step['eye'],1490,1120)
    if not wire:
        return image
    key = step['routes'][-1]
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    plate = Image.new('RGB',(1490,1500),'white')
    plate.paste(image,(0,0))
    label = ImageDraw.Draw(plate)
    label.rounded_rectangle((28,24,315,104),16,fill=colour)
    label.text((172,64),f"1 × {route['cm']} cm",font=draw.F(38),fill='white',anchor='mm')
    for j,(i,pose) in enumerate(zip((route['from'],1),lead.ends(route,parts))):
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
        left = 25+j*740
        plate.paste(Image.fromarray(pixels.astype('uint8')),(left,1140))
        label.rounded_rectangle((left,1140,left+700,1470),10,outline=colour,width=5)
        label.rounded_rectangle((left+10,1150,left+82,1222),10,fill=colour)
        label.text((left+46,1186),key,font=draw.F(41),fill='white',anchor='mm')
    return plate


def cover():
    spec = plan['cover']
    placed = clamped()
    items = [(*placed[i],True) for i in spec['refs']]
    return draw.straight(items+cable_parts(spec)+supplies(),spec['eye'],1500,1180)

def generate():
    check_assembly()
    parser = ArgumentParser()
    parser.add_argument('--only',help='comma-separated step numbers or stable IDs')
    parser.add_argument('--data',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--cover',action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.check:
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
