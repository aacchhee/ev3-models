"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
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


draw.PAL[25] = "df630b"
OUT = ROOT / "robots" / "twin-ball-collector" / "guide"
CREDIT = ("Twin Ball Collector | Drawn by Brick Studio. Andrey Chesnokov. CC BY-SA 4.0. "
          "Model inspired by FLLCasts. LDraw.org CC BY 2.0 and 4.0. "
          "https://www.fllcasts.com/materials/159-wro-better-robot-for-collecting-ping-pong-balls")

def placement(line):
    fields = line.split()
    design, matrix = assembly.reference(fields)
    return design[:-4], int(fields[1]), matrix

plan, rows, frames = step_plan.load(HERE)
# Resolve service scenes against the complete build. They add no pieces.
plan = dict(plan, steps=plan['steps'] + plan['service'])
frames = step_plan.resolve(plan, set(rows))
parts = {key: placement(line) for key, line in rows.items()}



def tray(ids):
    return [parts[i][:2] for i in ids]


def reader():
    from collections import Counter
    doc = step_plan.reader(plan, rows)
    for step, record in zip(plan['steps'], doc['steps'], strict=True):
        counts = Counter(tray(step['refs']))
        for cable, n in step.get('cables', {}).items():
            counts[(cable, 0)] += n
        if 'chapter' in step and not step.get('optional'):
            record['chapter'] = step['chapter']
        record['parts'] = ' '.join(f'{p}-{c}:{n}' for (p, c), n in counts.items())
    return doc



def inspection(doc):
    """Routine checks compare physical rows. Flexible leads have their own keyed paths."""
    from os.path import relpath
    pages = []
    for i, (record, step) in enumerate(zip(doc['steps'], plan['steps'], strict=True), 1):
        box = {}
        for entry in record['parts'].split():
            key, count = entry.split(':')
            if key.split('-')[0] not in step.get('cables', {}):
                box[key] = int(count)
        pages.append(dict(parts=box, text=record['text'], cables=step.get('cables', {}),
                          pictures=[Path(relpath(OUT / f'{i}.webp', HERE)).as_posix()]))
    return dict(kit='45544', steps=pages)


def service(doc):
    return dict(power=doc['power'], steps=[
        dict(id=step['id'], text=doc['steps'][i-1]['text'], image=f'guide/{i}.webp')
        for i, step in enumerate(plan['steps'], 1) if step.get('optional')])


def sequence():
    """Index rigid placements for the machine family's surface and motion checks."""
    first = 1
    data = []
    joins = {s['id']: s['id'] for s in plan['steps'] if s.get('join')}
    membership = {i: s['id'] for s in plan['steps'] for i in s.get('join', [])}
    for step in plan['steps']:
        if step.get('optional'):
            continue
        last = first + len(step['refs']) - 1
        row = dict(id=step['id'], first=first, last=last)
        if step['refs'] and step['refs'][0] in membership:
            row['unit'] = membership[step['refs'][0]]
        if step['id'] in joins:
            row['join'] = [joins[step['id']]]
        data.append(row)
        first = last + 1
    return data


def check_assembly():
    if set(plan['cover']['refs']) != set(parts):
        raise ValueError('Incomplete cover')
    geometry = [assembly.placed(assembly.lib.triangles(p+'.dat'),m) for p,c,m in parts.values()]
    geometry.append(assembly.placed(assembly.lib.triangles('95656.dat'),parts[1][2]@assembly.shift(0,90,0)))
    view = lead.scene(geometry)
    previous = []
    for key, route in plan['routes'].items():
        rings, plugs = lead.check(key, route, parts, view)
        if previous and lead.gap(lead.scene(previous), rings) <= .5:
            raise ValueError(f'Check clearance at {key}')
        previous.extend(lead.solids(rings, plugs))


def save(image, name):
    # Frame the original CAD raster around all the ink, including the tray.
    ink = ImageChops.difference(image, Image.new("RGB", image.size, "white"))
    l,t,r,b = ink.convert("L").point(lambda x: 255 if x>4 else 0).getbbox()
    image = image.crop((max(l-22,0),max(t-22,0),min(r+22,image.width),min(b+22,image.height)))
    exif = Image.Exif()
    exif[0x8298] = CREDIT
    image.save(OUT / f'{name}.webp', quality=91, method=4, exif=exif)

def cutaway(key, shown, eye, width, rim=None):
    """Cut away the near half of the supports along the shaft. Keep the shaft whole, front to the right."""
    import open3d as o3d
    from ribbon import scene

    m = parts[key][2] if rim is None else rim
    along, eye = m[:3, 0] if rim is None else np.array([-1.,0.,0.]), np.array(eye, float)
    if (np.cross([0, -1, 0], eye) @ along) < 0 and abs(along[1]) < .5:
        along = -along  # The left end of the main picture stays on the left.
    down = np.cross(eye, along)
    if down @ [0, 1, -.5] < 0 and abs(along[1]) < .5:
        down = -down
    line = (assembly.placed(assembly.lib.triangles(parts[key][0] + '.dat').reshape(-1, 3), m) - m[:3, 3]) @ along
    low, high = line.min() - 14, line.max() + 14
    scale, ss = min(4.4, 900 / (high - low)), 2
    if rim is not None:
        low, high, scale = -53, 53, 4.0
    w, h = round((high - low) * scale), round(width * scale)
    y, x = np.mgrid[:h*ss, :w*ss]
    start = m[:3, 3] + ((x[..., None] + .5) / (ss*scale) + low) * along + ((y[..., None] + .5) / (ss*scale) - width/2) * down
    picture = np.full((h*ss, w*ss, 3), 255.)
    light = np.array([-.35, -.55, 0]) @ np.stack([along, down, eye]) + eye
    nearest = np.full(x.shape, np.inf)
    for index in [*shown, key]:
        solid = scene([assembly.placed(assembly.lib.triangles(parts[index][0] + '.dat'), parts[index][2] if rim is None else rim)])
        rays = np.concatenate([start + (30 if index == key and rim is None else .02) * eye, np.broadcast_to(-eye, start.shape)], -1)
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


def section(image, detail, view, flipped):
    """The seated shaft with the near half of its supports cut away, framed below the main picture."""
    key, shown = detail['axis'], [i for i in detail['show'] if i != detail['axis']]
    m = parts[key][2]
    upright = abs(m[1, 0]) > .5
    eye = detail.get('eye', [0, 0, -1] if abs(m[2, 0]) < .5 else [np.sign(view[0]), 0, 0])
    panel = cutaway(key, shown, eye, detail.get('width', 76))
    if upright:
        panel = panel.rotate(-90 if (m[1, 0] > 0) != bool(flipped) else 90, expand=True)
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

def cable_parts(step):
    result = []
    for key in step.get('routes',[]):
        route = plan['routes'][key]
        code = lead.solid(draw,'lead-'+key,*lead.lead(route,parts))
        result.append((code,route['colour'],np.eye(4),key not in step.get('fixedRoutes',[])))
    return result



def plate(index, temp):
    frame = frames[index-1]
    step = frame.step
    name = step['id']
    if name == 'open-back':
        core = parts[1][2]
        old = [('99141c01',15,core)] + [parts[i] for i in frame.before if i != 1]
        pack = ('95656',71,core @ assembly.shift(0,90,0),np.array([0,165,0]))
        return draw.step(temp/'battery.png',index,old,[pack],step['eye'],
                         arrows=[([x,60,-100],[x,170,-100]) for x in (-104,104)],boxparts=[])
    if step.get('routes'):
        return wiring(step)
    up = (0,1,0) if step.get('flip') else (0,-1,0)
    if name == 'test':
        return draw.straight([(*parts[i],True) for i in frame.before],step['eye'],1440,1100)
    moves = plan.get('mates', {}).get(name, step.get('off', frame.pull))
    removed = {i for ids, _ in moves for i in ids}
    old = [parts[i] for i in frame.before if i not in removed]
    groups = [([parts[i] for i in ids],shift) for ids,shift in moves]
    if name == 'remove-bar':
        moving, shift = moves[0]
        arrows = [([x, -20, -230], [x, -20, -337]) for x in (-110, 110)]
        return draw.step(temp/'release.png', index, old,
                         [(*parts[i], np.array(shift)) for i in moving],
                         step['eye'], arrows=arrows, boxparts=[])
    if name == 'restore-bar':
        moving, shift = plan['service'][0]['off'][0]
        old = [parts[i] for i in frame.before if i not in moving]
        pins = (-140, -120, 120, 140)
        from collections import namedtuple
        Seat = namedtuple("Seat", "arm radius x")
        return draw.step(temp/'restore.png', index, old,
                         [(*parts[i], np.array(shift)) for i in moving], step['eye'],
                         arrows=[([x, -20, -366], [x, -20, -245]) for x in (-130,130)],
                         rings=[([x,-20,-230],[0,0,-1],Seat(None,9,x)) for x in pins],boxparts=[])
    hand = []
    if name == 'fit-38':
        hand = [([0,89,-260],[0,53,-260])]
    if name in ('fit-41','fit-42'):
        side = 1 if name == 'fit-41' else -1
        hand = [([side*294,-86,0],[side*215,-86,0])]
    if not groups:
        return draw.straight([(*q,True) for q in old],step['eye'],1440,1100,up=up)
    image = draw.auto(temp/'plate.png', index, old, groups, step['eye'], up=up,
                      whole=bool(step.get('join')) or name in plan.get('mates', {}),
                      boxparts=tray(step['refs']), hand=hand, W=1400,H=1120)
    print(index,name,draw.REPORT.get(index),flush=True)
    if name in ('fit-39','fit-40'):
        # Side elevations of the same rim with the motor on the inboard side.
        # Show the wrong assembly rotated a half turn around the local vertical.
        part, ink, pose = parts[step['refs'][0]]
        side = 1 if name == 'fit-39' else -1
        reverse = pose @ np.diag([-1, 1, -1, 1])
        panel = Image.new('RGB', (1400, 1640), 'white')
        panel.paste(image, (0, 0))
        d = ImageDraw.Draw(panel)
        for i, m in enumerate([pose, reverse]):
            x = 30+690*i
            view = cutaway(step['refs'][0], [], [0,0,1], 100, rim=m)
            panel.paste(view,(x+105,1160))
            c = '#11734d' if i == 0 else '#b33029'
            d.rounded_rectangle((x,1150,x+630,1580),12,outline=c,width=6)
            sx = x + (570 if side==1 else 55)
            if i == 0:
                d.line([(sx-34,1345),(sx-10,1370),(sx+35,1312)],fill=c,width=12)
            else:
                d.line([(sx-27,1317),(sx+27,1371)],fill=c,width=11)
                d.line([(sx-27,1371),(sx+27,1317)],fill=c,width=11)
        image = panel
    if 'detail' in step:
        image = section(image,step['detail'],step['eye'],step.get('flip'))
    return image

def start_pose(index):
    # In the build view the gate already leans 15 degrees from vertical.
    code, colour, pose = parts[index]
    angle = np.deg2rad(120 - 15)
    c, s = np.cos(angle), np.sin(angle)
    if index in (72, 73, *range(76, 83), 85, 86, 87):
        origin = assembly.shift(0, -60, 220)
        spin = [[1, 0, 0], [0, c, -s], [0, s, c]]
    elif index in (97, 98, 99, 100):
        # Equal bevel gears. The driven shaft turns the other way.
        origin = assembly.shift(180, 0, 220)
        spin = [[c, 0, -s], [0, 1, 0], [s, 0, c]]
    else:
        return parts[index]
    rotation = np.eye(4)
    rotation[:3, :3] = spin
    return code, colour, origin @ rotation @ np.linalg.inv(origin) @ pose


def wiring(step):
    leads = cable_parts(step)
    wire = step['id'].startswith('wire-')
    shown = next(f for f in frames if f.step['id'] == step['id']).before
    items = [(*(start_pose(i) if step['id'] == 'ready' else parts[i]), not wire) for i in shown]
    image = draw.straight(items+leads,step['eye'],1490,1120,up=(0,1,0) if step.get('flip') else (0,-1,0))
    if not wire:
        return image
    key = step['routes'][-1]
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    plate = Image.new('RGB',(1490,1500),'white')
    plate.paste(image,(0,0))
    label = ImageDraw.Draw(plate)
    ends = [*zip((route['from'],1),lead.ends(route,parts))]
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
        if key == 'C' and j == 1:
            # Keep only the local cable tail with the actual plug.
            centres, rings, plugs = lead.lead(route, parts)
            code = lead.solid(draw,'detail-c',centres[-6:],rings[-6:],plugs[-1:])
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
    items = [(*parts[i],True) for i in spec['refs']]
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
        if sequence() != json.loads((HERE/'steps.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate steps.json with --data')
        if service(reader()) != json.loads((OUT.parent/'battery.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate battery.json with --data')
        if inspection(reader()) != json.loads((HERE/'reader.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate reader.json with --data')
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
        (OUT.parent/'battery.json').write_text(json.dumps(service(doc),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        (HERE/'steps.json').write_text(json.dumps(sequence(),indent=2)+'\n',encoding='utf8')
        (HERE/'reader.json').write_text(json.dumps(inspection(doc),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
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
