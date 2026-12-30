"""Read this folder's placements and plan. Rebuild the numbered guide and its separate details."""
from argparse import ArgumentParser
from functools import cache, partial
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GUIDE = ROOT / 'robots' / HERE.name / 'guide'
SOURCE = HERE.parent / 'wytch3'
sys.path[:0] = [str(ROOT/'tools/routine-check'), str(ROOT/'tools/hole-marks')]
spec = importlib.util.spec_from_file_location('plates', SOURCE / 'generate.py')
plates = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plates)
sys.path.append(str(SOURCE))
from battery_steps import load, lid_off, unplugged, outwards
from step_plan import reader


def ends(route, key):
    if 'start' in route:
        if key == route['start']:
            return [0]
        if key == route['first']:
            return [1]
    elif key == route['first']:
        return [0, 1]
    return []


def loose_lead(cable, pose):
    """Positions while feeding the free plug through the chassis."""
    import numpy as np
    from leads import wire_end
    first, last = (m.copy() for m in cable[1])
    first[:3, 3] += pose['offset']
    last[:3, 3] += pose['free']
    return np.array([wire_end(first), *pose['points'], wire_end(last)]), (first, last)


def export(plan, parts):
    data = reader(plan, parts)
    for n, (row, step) in enumerate(zip(data['steps'], plan['steps'], strict=True), 1):
        if page := plan['sourcePages'].get(step['id']):
            row['page'] = page
        leads = [r for r in plan['routes'].values() if r.get('start', r['first']) == step['id']]
        if leads:
            for route in leads:
                design = {25: '11145', 35: '11146', 50: '11147'}[route['cm']]
                row['parts'] = (row['parts'] + ' ' + design + '-0:1').strip()
        count = len(plan['sections'].get(step['id'], []))
        count += sum(len(ends(route, step['id'])) for route in plan['routes'].values())
        if step['id'] in ('add-52-0', 'add-54-0', 'add-55-0', 'add-57-0', 'add-190-0'):
            count += 1
        if count:
            row['detail'] = count
    return data


def save(image, path):
    image = plates.trim(image)
    image.save(path, quality=91, method=4)


def section(items, detail):
    """Show the seated connector at full scale through the receiving parts."""
    import numpy as np
    shaft, *seats = detail
    axis = items[shaft][2][:3, 0]
    eye = np.cross(axis, [0, -1, 0])
    if np.linalg.norm(eye) < .3:
        eye = np.cross(axis, [1, 0, 0])
    eye = eye / np.linalg.norm(eye)
    if shaft == 156:
        import draw
        return draw.straight([(*items[i], True) for i in (145, 156)], [.28, -.08, 1], 620, 830)
    if shaft in (196, 203):
        eye = np.array([.1, -.995, 0])
    from assembly import lib
    extent = np.ptp(lib.triangles(items[shaft][0]+'.dat')[:, :, 0])
    # Slice a thin strip around the shaft. This keeps the motor shell and
    # the next row of holes from hiding the wall at the far end of a bore.
    import draw
    from assembly import placed
    centre = items[shaft][2][:3, 3]
    pieces = dict(items)
    for seat in seats:
        design, colour, m = items[seat]
        mesh, codes = draw.coloured(design + '.dat')
        mesh = placed(mesh, m)
        for side in (eye, -eye):
            distance = (mesh - centre) @ side - 10.4
            keep = distance <= 0
            inside = keep.all(axis=1)
            cut = keep.any(axis=1) & ~inside
            strips, inks = [mesh[inside]], [codes[inside]]
            for number in (1, 2):
                pick = cut & (keep.sum(axis=1) == number)
                single = (keep[pick] == (number == 1)).argmax(axis=1)
                slot = np.arange(len(single))
                a, b, c = [mesh[pick][slot, (single + i) % 3] for i in range(3)]
                x, y, z = [distance[pick][slot, (single + i) % 3, None] for i in range(3)]
                u = a + x / (x - y) * (b - a)
                v = a + x / (x - z) * (c - a)
                for triangle in ([(a, u, v)] if number == 1 else [(u, b, c), (u, c, v)]):
                    strips.append(np.stack(triangle, axis=1))
                    inks.append(codes[pick])
            mesh, codes = np.concatenate(strips), np.concatenate(inks)
        label = f'section-{shaft}-{seat}'
        draw.TUBE[label + '.dat'] = mesh, codes
        pieces[seat] = label, colour, np.eye(4)
    return plates.detail_picture(pieces, dict(kind='cutaway', axle=shaft, eye=eye, size=([520, 820] if abs(axis[1]) > .7 or shaft in (196, 203) else [900, 420]),
                                              scale=(740 if abs(axis[1]) > .7 or shaft in (196, 203) else 800)/(extent+32), offset=[0, 0], parts=seats,
                                              hub=None, pins=[]))


def grips(library, rows, moulded=True, through=False):
    if through:
        # The outer bracket guides the axle but lies just past its seated end.
        import numpy as np
        entry = next(i for i, r in enumerate(rows) if r[0] == '32526' and r[2] == [180, 0, 60])
        axis = np.array([0., 0., 1.])
        bore = np.array([[160., 0., 50.], [160., 0., 70.]])
        yield len(rows)-1, entry, axis, (bore[0] - 100*axis, bore[1]), bore

    # The 2L axle goes into the hollow bush of a 32054. Its own
    # grooves are not sockets for a second pin in the reverse direction.
    for joint in plates.grips(library, rows, moulded):
        if rows[joint[0]][0] == '32054' and rows[joint[1]][0] == '32062':
            continue
        yield joint


def render(plan, parts, frames, dest, numbers, cover):
    import numpy as np
    import draw
    import leads
    import pull
    leads.BRICK = plan['brick']
    plates.local_parts = lambda: None  # No rubber belt or one-piece tracks on this build.
    items = {key: plates.row(line) for key, line in parts.items()}
    draw.PAL[28] = '897d62'
    draw.thumb = cache(draw.thumb)
    threshold = draw.SMALL
    mark_holes = draw.marks
    with plates.drawing_views(), TemporaryDirectory(dir=dest) as folder:
        draw.marks = mark_holes  # Use the current step’s grip list for the rings as well.
        routes = {key: (leads.lead(route, items), route['colour']) for key, route in plan['routes'].items()}
        if cover:
            scene = [(*items[i], True) for i in plan['cover']['refs']]
            scene += [(draw.tube('all-'+key, cable), colour, np.eye(4), True)
                      for key, (cable, colour) in routes.items()]
            save(draw.straight(scene, plan['cover']['eye'], 1300, 1300), dest/'cover.webp')
        for n in numbers:
            frame = frames[n-1]
            step = frame.step
            key = step['id']
            before = [items[i] for i in frame.before]
            groups, opening = lid_off(step, [([items[i] for i in ids], shift) for ids, shift in frame.pull])
            names = step.get('routes', [])
            live = dict(routes)
            for port, pose in plan.get('servicePose', {}).get(key, {}).items():
                cable, color = live[port]
                live[port] = loose_lead(cable, pose), color
                if step.get('hand'):
                    from assembly import shift
                    before = [(n, c, shift(*pose['free']) @ m) for n, c, m in before]
                    groups = [(parts, pose['free']) for parts, _ in groups]
            fresh = [k for k in names if plan['routes'][k]['first'] == key]
            hand = [*step.get('arrows', []), *unplugged(step, live), *opening]
            options = dict(boxparts=[], tags=step.get('tags', []), W=1130, H=904,
                           fixed_count=len(step.get('fixed', [])),
                           cables=[(*live[k], k in fresh or k in step.get('unplug', {}) or (key == 'lift' and k == 'B'))
                                   for k in names])
            for k, route in plan['routes'].items():
                if pose := route.get('feeding', {}).get(key):
                    options['cables'].append((loose_lead(routes[k][0], pose), route['colour'], key == route['start']))
            file = Path(folder) / 'view.png'
            print(n, key, flush=True)
            if key in ('release-b', 'release-4'):
                (port, sides), = step['unplug'].items()
                pose = live[port][0][1][sides[0]]
                origin = pose[:3, 3]
                direction = pose[:3, 2]
                above = np.array([0, -27, 0]) if port == 'B' else 0  # beside the cable, which runs straight on
                hand = [(origin + above + direction * 15, origin + above + direction * 121)]
                pivot = (draw.camera(step['eye']) @ (origin + direction*32))[:2]
                options['focus'] = ((pivot - [145, 102]).tolist(), (pivot + [145, 102]).tolist())
            if key in plan.get('servicePose', {}) and step.get('hand'):
                pieces = [(*part, shift) for group, shift in groups for part in group]
                picture = draw.step(file, n, before, pieces, step['eye'], arrows=hand, **options)
            elif groups:
                draw.SMALL = 0 if key == 'join-motors' else threshold
                pull.joints = partial(grips, moulded=not hand, through=key == 'add-139-0')
                with outwards(step):
                    picture = draw.auto(file, n, before, groups, step['eye'], hand=hand,
                                        whole=step.get('whole', False), view=not step.get('alone'),
                                        reserved=({'at': (835, 685), 'size': (288, 205)} if n in (107, 108) else None),
                                        arrow_gap=4, **options)
                print('Visibility', n, *draw.REPORT[n], flush=True)
            else:
                picture = draw.step(file, n, before, [], step['eye'], arrows=hand, **options)
            details = [section(items, detail) for detail in plan['sections'].get(key, [])]
            for route in plan['routes'].values():
                if not ends(route, key):
                    continue
                if route.get('start', route['first']) == key:
                    plates.lead_tray(picture, [route])
                panel = plates.connector_detail(route, items)
                for side in ends(route, key):
                    details.append(panel.crop((side*panel.width//2, 0, (1+side)*panel.width//2, panel.height)))
            if key in ('add-52-0', 'add-54-0', 'add-55-0', 'add-57-0'):
                from PIL import Image
                from assembly import rotation
                gear = step['refs'][0]
                design, colour, at = items[gear]
                eye = [0, 0, -1 if gear < 55 else 1]
                panel = Image.new('RGB', (936, 476), 'white')
                for example in (0, 1):
                    turn = rotation(90 * example, 'z', at[:3, 3])
                    face = draw.straight([(design, colour, turn @ at, True)], eye, 454, 454)
                    draw.tick(face, not example, xy=(2, 2))
                    panel.paste(face, (468 * example + 7, 10))
                details.insert(0, panel)
            if key == 'add-190-0':
                from PIL import Image
                panel = Image.new('RGB', (972, 650), 'white')
                for side, i in enumerate((174, 141, 173)):
                    scene = [(*items[i], True)]
                    axis = items[i][2][2, 3]
                    point = (180, -120, axis + 11)
                    view = draw.straight(scene, [0, 0, 1], 316, 644,
                                         [(point, 'cross' if i == 141 else 'ring')])
                    panel.paste(view, (324 * side, 0))
                details.append(panel)
            save(picture, dest/f'{n}.webp')
            for j, detail in enumerate(details, 1):
                save(detail, dest/f'{n}-d{j if j > 1 else ""}.webp')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--images', action='store_true')
    parser.add_argument('--output', type=Path, default=GUIDE)
    parser.add_argument('--only')
    parser.add_argument('--raster', type=Path, help='Optional compiled quick.cpp library')
    args = parser.parse_args()
    plan, parts, frames = load(HERE)
    data = export(plan, parts)
    dest = args.output
    dest.mkdir(exist_ok=True, parents=True)
    model = dest / 'model.json'
    content = json.dumps(data, indent=1, ensure_ascii=False) + '\n'
    if args.images or args.only:
        if args.raster:
            import quick
            quick.install(args.raster)
        numbers = (plates.select_steps(args.only, len(frames), {s['id']: n for n, s in enumerate(plan['steps'], 1)})
                   if args.only else range(1, len(frames)+1))
        render(plan, parts, frames, dest, numbers, args.images)
    if args.check:
        from PIL import Image
        if model.read_text(encoding='utf8') != content:
            raise ValueError('Reader data is out of date')
        files = {'cover.webp'}
        for i, row in enumerate(data['steps'], 1):
            files.add(f'{i}.webp')
            for j in range(1, row.get('detail', 0)+1):
                files.add(f'{i}-d{j if j>1 else ""}.webp')
        if files != {p.name for p in dest.glob('*.webp')}:
            raise ValueError('Check drawings and details')
        for file in files:
            with Image.open(dest/file) as picture:
                picture.load()
    elif not args.only:
        model.write_text(content, encoding='utf8')
    print(len(frames), 'steps,', len(parts), 'placements')


if __name__ == '__main__':
    main()
