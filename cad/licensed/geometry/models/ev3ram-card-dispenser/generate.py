"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
import re
from functools import cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from parts import HERE, ROOT, assembly, plan, frames, parts, reader, tray, check_assembly
import draw
import keyed_leads as lead
import pull

OUT = ROOT / 'robots' / HERE.name / 'guide'
CREDIT = ('EV3 Card Dispenser | EV3 Robots and More. Redrawn by Brick Studio with a raised '
          'sensor, open bore and new wiring. CC BY-NC-SA 4.0. LDraw.org parts CC BY 2.0 and 4.0. '
          'https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-card-dispenser/')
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
    yield from loose(library, rows)
    poses = []
    for _, _, centre, turn in rows:
        pose = np.eye(4)
        pose[:3, :3], pose[:3, 3] = np.reshape(turn, (3, 3)), centre
        poses.append(pose)
    for i, row in enumerate(rows):
        for ends in pegs(row[0] + '.dat') if row[0] in ('48989', '55615', '87082', '63869') else []:
            a, b = assembly.placed(ends, poses[i])
            axis, length = (b - a) / np.linalg.norm(b - a), np.linalg.norm(b - a)
            for k, other in enumerate(rows):
                if max(i, k) < PLACED:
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


@cache
def cable_part(key):
    route = plan['routes'][key]
    return lead.solid(draw, 'lead-'+key, *lead.lead(route, parts))


def cable_parts(step):
    result = []
    for key in step.get('routes',[]):
        route = plan['routes'][key]
        code = cable_part(key)
        result.append((code,route['colour'],np.eye(4),key not in step.get('fixedRoutes',[])))
    return result


def installed(i):
    d, c, t = parts[i]
    return ('95646c01' if i == 80 else d, c, t)


def heading(image, number, ports=(), count=False):
    # Leave space for the number and the cable length in a small parts box.
    sheet = Image.new('RGB', (image.width, image.height + 109), 'white')
    sheet.paste(image, (0, 109))
    canvas = ImageDraw.Draw(sheet)
    canvas.text((10, 58), str(number), font=draw.F(74), fill=draw.DARK, anchor='lm')
    start = 183
    for port in ports:
        route = plan['routes'][port]
        colour = '#' + draw.PAL[route['colour']]
        width = 315 if count else 240
        canvas.rounded_rectangle((start, 18, start+width, 98), 14, fill=colour)
        label = f"{port[0]}   {route['cm']} cm"
        canvas.text((start+width//2, 58), ('1×  ' if count else '') + label, font=draw.F(39),
                    fill='black' if route['colour'] == 14 else 'white', anchor='mm')
        start += width+9
    return sheet


def arrow(canvas, a, b):
    a, b = np.array(a), np.array(b)
    v = (b-a)/np.linalg.norm(b-a)
    side = np.array([-v[1], v[0]])
    for extra, ink in ((3, 'white'), (0, draw.GREEN)):
        tip = b + 2*extra*v
        canvas.line([tuple(a), tuple(b-8*v)], fill=ink, width=10+2*extra)
        canvas.polygon([tuple(tip), tuple(b-24*v+(13+extra)*side),
                        tuple(b-24*v-(13+extra)*side)], fill=ink)


def wiring(step, frame, index):
    key = step['id']
    if step.get('optional'):
        return service(step,index)
    plugging = key.startswith(('plug','connect'))
    leads = cable_parts(step)
    ids = frame.before if 'only' in step else frame.assembled
    items = [(*installed(i), not plugging) for i in ids]
    image = draw.straight(items + leads, step['eye'], 1200, 900)
    if not plugging:
        return heading(image, index, step['routes'])
    port = step['routes'][-1]
    q = plan['routes'][port]
    i = q.get('to', [q['from']])[0]
    pose = lead.ends(q,parts)[1 if 'to' in q else 0]
    axis, latch = pose[:3,2], pose[:3,1]
    eye = .55*axis-.95*pose[:3,0]+.8*latch
    centre = pose[:3,3]+35*axis+4*latch
    camera = draw.camera(eye)
    x,y = (camera @ centre)[:2]
    scale = 4.6
    code,c,_,_ = leads[-1]
    free = (code,c,assembly.shift(*(67*axis)),True)
    pixels,_ = draw.raster([(*installed(i),False),free],eye,790,460,
                            (x-395/scale,y-230/scale,scale),2)
    detail = Image.fromarray(pixels.astype('uint8'))
    label = ImageDraw.Draw(detail)
    colour = '#'+draw.PAL[q['colour']]
    label.rounded_rectangle((8,8,782,452),16,outline=colour,width=5)

    def along(distance):
        return (camera @ (pose[:3,3] + axis*distance-centre))[:2]*scale + [395,230]

    arrow(label, along(58), along(8))
    label.rounded_rectangle((20,20,253,82),12,fill=colour)
    label.text((136,52),f"{port[0]}   {q['cm']} cm",font=draw.F(36),fill='black' if c==14 else 'white',anchor='mm')
    save(detail, f'{index}-d')
    return heading(image, index, [port], key.startswith('plug'))


def service(step,index):
    from motion import lifted
    ids = plan['cover']['refs']
    offset = -130 if not step['id'].startswith('return') else 0
    brick = set(range(80,89))
    pieces = []
    for i in ids:
        d,c,m = parts[i]
        if i in brick:
            m = assembly.shift(0,offset,0) @ m
            if i==80 and step['id'].startswith('lid'):
                d = '99141c01'
                pieces.append(('99143',71,assembly.shift(0,155,0)@m,True))
        pieces.append((d,c,m,i in brick))
    for key in step['routes']:
        wire = lead.solid(draw,'service-'+key+str(offset),*lifted(key,offset))
        pieces.append((wire,plan['routes'][key]['colour'],np.eye(4),False))
    image = draw.straight(pieces,step['eye'],1200,930)
    lo,hi = draw.frame(pieces, step['eye'], 0, (0,-1,0))
    scale = min(1170/(hi[0]-lo[0]),900/(hi[1]-lo[1]))

    def project(point):
        return ((draw.camera(step['eye']) @ point)[:2]-(lo+hi)/2)*scale + [600,465]

    if step['id'].startswith('lid'):
        ends = [[150,-160,10],[150,-98,10]]
    else:
        ends = [[150,-52,10],[150,-147,10]]
        if not offset:
            ends = ends[::-1]
    arrow(ImageDraw.Draw(image), *map(project, ends))
    if step['id'].startswith('lid'):
        from battery_detail import cells
        inset = cells()
        width, height = image.size
        plate = Image.new('RGB', (width + inset.width + 24, height), 'white')
        plate.paste(image)
        plate.paste(inset, (width + 24, (height - inset.height) // 2))
        image = plate
    return heading(image,index)


def sockets(old, groups, detail, temp):
    """Look directly at the receiving face before the two units meet."""
    rows, shift = [], []
    for pieces, v in [(old, [0,0,0]), *groups]:
        for d,c,m in pieces:
            rows.append([d, c, m[:3,3].tolist(), m[:3,:3].ravel().tolist()])
            shift.append(v)
    marks = [ring for ring in draw.marks(rows, np.array(shift)) if ring[2].row < len(old)]
    eye = detail['eye']
    centre = (draw.camera(eye) @ detail['centre'])[:2]
    half = detail['side'] / 2
    face = draw.step(temp/'sockets.png', None, old, [], eye,
                     focus=(centre-half, centre+half), rings=marks, W=820, H=820)
    if 'axle' not in detail:
        return face
    shaft = cutaway(detail['axle'], detail['parts'], [0,0,-1], 76)
    sheet = Image.new('RGB', (840, 840+shaft.height), 'white')
    sheet.paste(face, (10,0))
    sheet.paste(shaft, ((840-shaft.width)//2,840))
    return sheet


def section(detail):
    """One through-axis section at final depth. Preserve the insertion side."""
    ax = detail['axle']
    vertical = abs(parts[ax][2][1, 0]) > .9
    pic = cutaway(ax, detail['parts'], [0,0,-1], 44)
    if vertical:
        pic = pic.rotate(-90 if parts[ax][2][1,0] > 0 else 90, expand=True)
    pic = pic.resize((pic.width*2, pic.height*2), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (pic.width+26,pic.height+26), 'white')
    canvas.paste(pic,(13,13))
    ImageDraw.Draw(canvas).rounded_rectangle((3,3,canvas.width-4,canvas.height-4),14,outline='#849caa',width=4)
    return canvas


def compare(detail):
    """Two views of the same piece. The right-hand view shows a common error."""
    key = detail['compare']
    ids, eye = detail['parts'], np.array(detail['eye'])
    out = Image.new('RGB',(920,596),'white')
    for wrong in (False,True):
        items=[]
        for i in ids:
            d,c,m = installed(i)
            if wrong and i == ids[-1]:
                axis, deg = ('y',180) if key=='rim' else ('x',90 if key=='tooth' else 180)
                m = assembly.rotation(deg,axis,m[:3,3]) @ m
            items.append((d,c,m,i==ids[-1] or key=='tooth' and d=='41669'))
        pic = draw.straight(items,eye,432,474)
        if key=='cam':
            # The shaft goes through the centre of the cam, not the hole near the point.
            pen=ImageDraw.Draw(pic)
            for width,colour in [(32,'white'),(20,draw.GREEN)]:
                for x,y in [(38,0),(0,38)]:
                    pen.line((216-x,237-y,216+x,237+y),fill=colour,width=width)
        x=460*int(wrong)
        out.paste(pic,(x+14,16))
        ImageDraw.Draw(out).rounded_rectangle((x+6,6,x+453,589),18,outline='#b9cbd6',width=4)
        draw.tick(out,not wrong,(x+200,504))
    return out


def plate(index, temp):
    global PLACED
    frame = frames[index-1]
    PLACED = len(frame.before)
    step = frame.step
    if step.get('routes'):
        return wiring(step,frame,index)
    old = [installed(i) for i in frame.before]
    groups = [([installed(i) for i in ids],shift) for ids,shift in frame.pull]
    draw.SMALL = 50
    # Show the loose leads on the unit being handled. Add them at raster time
    # so that the far ends do not force a distant camera on a small fitting.
    faded = []
    for key in ('C-loose','2-loose','1-loose','D-loose'):
        route = plan['routes'][key]
        device = route['from']
        if device in frame.before or device in step.get('join',[]):
            off = next((v for ids,v in frame.pull if device in ids), [0,0,0])
            faded.append((cable_part(key), route['colour'], assembly.shift(*off), False))
    raster = draw.raster

    def wired(items, *args, **kwargs):
        if step.get('fixed') and len(items) == len(frame.assembled):
            # A newly supplied support stays still but keeps its full colour.
            for fixed in step['fixed']:
                index = frame.before.index(fixed)
                items[index] = (*items[index][:3], True)
        picture = raster(items + faded if len(items)>1 else items, *args, **kwargs)
        return picture

    draw.raster = wired
    try:
        image = draw.auto(temp/'plate.png', index, old, groups, step['eye'],
                      full_inset=step['id'] == 'centre-90',
                      whole=bool(step.get('join')), view='side' not in step.get('detail', {}), boxparts=tray(step["refs"]),
                      hand=step.get('arrows',()), W=1240,H=960)
    finally:
        draw.raster = raster
    print(index,step['id'],draw.REPORT.get(index),flush=True)
    if 'detail' in step:
        detail = step['detail']
        if 'compare' in detail:
            save(compare(detail),f'{index}-d')
            return image
        if detail.get('section'):
            save(section(detail),f'{index}-d')
            return image
        if 'side' in detail:
            save(sockets(old,groups,detail,temp),f'{index}-d')
            return image
        shaft = detail['axle']
        others = [i for i in detail['parts'] if i != shaft]
        save(cutaway(shaft,others,[0,0,-1] if shaft!=212 else [1,0,0],76),f'{index}-d')
    return image


def cover():
    spec = plan['cover']
    return draw.straight([(*installed(i),True) for i in spec['refs']] + cable_parts(spec),
                         spec['eye'],1500,1180)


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
        names = ['cover', *range(1, len(frames)+1)]
        names += [f'{i}-d' for i,row in enumerate(reader()['steps'], 1) if row.get('detail')]
        if {path.stem for path in OUT.glob('*.webp')} != set(map(str,names)):
            raise SystemExit('The drawings and step plan differ')
        for name in names:
            with Image.open(OUT/f'{name}.webp') as page:
                page.load()
                if page.getexif().get(0x8298) != CREDIT:
                    raise SystemExit(f'Check the credit on {name}')
        print(f'{len(parts)} pieces and 4 cables, {len(frames)} steps. Reader and all {len(names)} drawings match.')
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
