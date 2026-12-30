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
OUT = ROOT / "robots" / "desert-walker" / "guide"
CREDIT = ("Desert Walker | Drawn by Brick Studio. Andrey Chesnokov. CC BY-SA 4.0. "
          "Model inspired by FLLCasts. LDraw.org CC BY 2.0 and 4.0. "
          "https://www.fllcasts.com/materials/416-camel-built-from-lego-ev3-mindstorms")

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
    """Index rigid placements for the animal family's surface and motion checks."""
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
    if key == 51 and 53 in shown:
        # The far end of the joiner belongs to the other half of the shaft.
        axis = assembly.placed(assembly.lib.triangles(parts[53][0] + '.dat').reshape(-1, 3), parts[53][2])
        tips = (axis - m[:3, 3]) @ along
        low, high = min(low, tips.min() - 14), max(high, tips.max() + 14)
    scale, ss = min(4.4, 900 / (high - low)), 2
    w, h = round((high - low) * scale), round(width * scale)
    y, x = np.mgrid[:h*ss, :w*ss]
    start = m[:3, 3] + ((x[..., None] + .5) / (ss*scale) + low) * along + ((y[..., None] + .5) / (ss*scale) - width/2) * down
    picture = np.full((h*ss, w*ss, 3), 255.)
    light = np.array([-.35, -.55, 0]) @ np.stack([along, down, eye]) + eye
    nearest = np.full(x.shape, np.inf)
    shafts = [key, 53] if key == 51 and 53 in shown else [key]
    for index in [i for i in shown if i not in shafts] + shafts:
        solid = scene([assembly.placed(assembly.lib.triangles(parts[index][0] + '.dat'), parts[index][2])])
        rays = np.concatenate([start + (30 if index in shafts else .02) * eye, np.broadcast_to(-eye, start.shape)], -1)
        hit = solid.cast_rays(o3d.core.Tensor(rays.astype(np.float32)))
        depth, normal = hit['t_hit'].numpy(), hit['primitive_normals'].numpy()
        mask = np.isfinite(depth) if index in shafts else depth < nearest
        if index not in shafts:
            nearest = np.where(mask, depth, nearest)
        shade = .8 + .22 * np.maximum(0, np.abs(normal @ eye) * .6 + (np.sign(normal @ eye)[..., None] * normal) @ light * .5)
        ink = draw.rgb(parts[index][1])
        if index not in shafts:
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
    if step.get('routes'):
        return wiring(step)
    up = (0,1,0) if step.get('flip') else (0,-1,0)
    if name == 'test':
        return draw.straight([(*parts[i],True) for i in frame.before],step['eye'],1440,1100)
    moves = plan.get('mates', {}).get(name, step.get('off', frame.pull))
    removed = {i for ids, _ in moves for i in ids}
    old = [parts[i] for i in frame.before if i not in removed]
    groups = [([parts[i] for i in ids],shift) for ids,shift in moves]
    if name.endswith(('-gears', '-driver')):
        from collections import namedtuple
        Cross = namedtuple('Cross', 'arm')
        normal = np.array([1 if name.startswith('left') else -1,0,0])
        marks = [(parts[i][2][:3,3] + 95*normal, normal, Cross(tuple(parts[i][2][:3,0]))) for i in step['refs']]
        new = [(*p, np.array(v, float)) for group,v in groups for p in group]
        image = draw.step(temp/'gears.png',index,old,new,step['eye'],arrows=[(parts[i][2][:3,3]+normal*74,parts[i][2][:3,3]+normal*12) for i in step['refs']],rings=marks)
        return section(image,step['detail'],step['eye'],False)
    if 'off' in step:
        # Service views point out from the seated part.
        new = [(*p, np.array(v, float)) for group,v in groups for p in group]
        arrows = [(parts[i][2][:3,3] - np.array(v)*(.12 if name == 'lift-side' else 0), parts[i][2][:3,3] + np.array(v)*(.122 if name == 'lift-side' else .38))
                  for ids,v in moves for i in ([2,4,53,210] if name == 'lift-side' else ids[:1])]
        return draw.step(temp/'take.png',index,old,new,step['eye'],up=up,arrows=arrows,boxparts=[])
    if name.endswith('-align'):
        side = 1 if name.startswith('left') else -1
        ids = [74,75,76] if side == 1 else [77,78,79]
        return draw.straight([(*parts[i],True) for i in ids],[side,-.02,-.04],1450,770)
    if name == 'left-seat':
        # Two chest pins, four EV3 pins and the common shaft join the halves.
        new = [(*p, np.array(v, float)) for group,v in groups for p in group]
        arrows = [([275,y,z],[92,y,z]) for y in (-200,-160) for z in (-100,60)]
        arrows += [([275,y,-220],[92,y,-220]) for y in (-80,-40)]
        arrows += [([215.5,0,0],[32,0,0])]
        inputs = [*old,*[(p,c,m) for p,c,m,v in new]]
        placements = [[p,c,m[:3,3].tolist(),m[:3,:3].ravel().tolist()] for p,c,m in inputs]
        shift = np.array([[0,0,0]]*len(old)+[v for p,c,m,v in new])
        image = draw.step(temp/'left.png',index,old,new,step['eye'],arrows=arrows,
                          rings=draw.marks(placements,shift),boxparts=[])
        return section(image,step['detail'],step['eye'],False)
    image = draw.auto(temp/'plate.png', index, old, groups, step['eye'], up=up,
                      whole=bool(step.get('join')) or name in plan.get('mates', {}),
                      boxparts=tray(step['refs']), hand=step.get('arrows', ()), W=1400,H=1120)
    print(index,name,draw.REPORT.get(index),flush=True)
    if 'detail' in step:
        image = section(image,step['detail'],step['eye'],step.get('flip'))
    if name.endswith('-cranks'):
        # Look squarely into the working face. Both cranks share one phase.
        side = 1 if name.startswith('left') else -1
        pair = [i for i in frame.step['refs']]
        gears = [74,75,76] if side == 1 else [77,78,79]
        out = Image.new('RGB',(max(1460,image.width),image.height+360),'white')
        out.paste(image,((out.width-image.width)//2,0))
        for column, angle in enumerate((0, 15, -15)):
            axis = parts[gears[-1]][2][:3,3]
            shift = assembly.rotation(angle,'x',axis)
            view = []
            for key in gears+pair:
                p,c,m = parts[key]
                if key in (gears[-1],pair[-1]):
                    m = shift @ m
                view.append((p,c,m,True))
            shot = draw.straight(view,[side,-.02,-.04],458,311)
            out.paste(draw.tick(shot,column==0),(out.width//2-705+column*475,image.height+18))
        return out
    return image


def wiring(step):
    leads = cable_parts(step)
    wire = step['id'].startswith('wire-')
    items = [(*parts[i],not wire) for i in plan['cover']['refs']]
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
