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
        # The separate red hub turns with the legs. The set supplies a complete motor.
        row['parts'] = row['parts'].replace('99550c01-15:1 99617c01-4:1', '95658-15:1')
        leads = [r for r in plan['routes'].values() if r.get('start', r['first']) == step['id']]
        if leads:
            for route in leads:
                design = {25: '11145', 35: '11146', 50: '11147'}[route['cm']]
                row['parts'] = (row['parts'] + ' ' + design + '-0:1').strip()
        count = len(plan['sections'].get(step['id'], []))
        count += sum(len(ends(route, step['id'])) for route in plan['routes'].values())
        if step['id'] == 'thread':
            count += 1
        if count:
            row['detail'] = count
    return data


def save(image, path):
    image = plates.trim(image)
    image.save(path, quality=91, method=4)


def section(items, detail):
    import draw
    from PIL import Image
    from assembly import shift
    if detail not in ([255, 1, 253], [37, 29, 254]):
        return depth(items, detail)
    # Compare the operating position with the gear pushed out to the stop.
    canvas = Image.new('RGB', (1020, 388), 'white')
    for wrong in (False, True):
        scene = dict(items)
        key = detail[-1]
        name, colour, matrix = items[key]
        movement = matrix[:3, 2] * (10 if wrong else 0)
        scene[key] = name, colour, shift(*movement) @ matrix
        if key == 253:
            panel = draw.straight([(*scene[i], True) for i in (255, 253)],
                                  [0, 0, -1], 496, 338, up=-items[255][2][:3, 1])
        else:
            panel = depth(scene, detail, 'wrong' if wrong else 'right')
            panel = panel.crop((345, 41, 841, 379))  # The gear and the frame beam beside it, in full size.
        left = 510 * int(wrong)
        canvas.paste(panel, (left + (510 - panel.width)//2, 48 + (338 - panel.height)//2))
        draw.tick(canvas, not wrong, xy=(left + 6, 6))
    return canvas


def depth(items, detail, pose='seated'):
    """Show the seated connector at full scale through the receiving parts."""
    import numpy as np
    shaft, *seats = detail
    axis = items[shaft][2][:3, 0]
    eye = np.cross(axis, [0, -1, 0])
    if np.linalg.norm(eye) < .3:
        eye = np.cross(axis, [1, 0, 0])
    eye = eye / np.linalg.norm(eye)
    if HERE.name == 'driving-bas3' and shaft == 97:
        eye = np.array([0, -1, 0])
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
        label = f'section-{shaft}-{seat}-{pose}'  # Meshes are cached by name.
        draw.TUBE[label + '.dat'] = mesh, codes
        pieces[seat] = label, colour, np.eye(4)
    return plates.detail_picture(pieces, dict(kind='cutaway', axle=shaft, eye=eye, size=([520, 820] if abs(axis[1]) > .7 else [900, 420]),
                                              scale=(740 if abs(axis[1]) > .7 else 800)/(extent+32), offset=[0, 0], parts=seats,
                                              hub=None, pins=[]))


def grips(library, rows, moulded=True):
    # The 5L axle goes into the hollow bush of a 32054. Its own
    # grooves are not sockets for a second pin in the reverse direction.
    for joint in plates.grips(library, rows, moulded):
        if rows[joint[0]][0] == '32054' and rows[joint[1]][0] == '32073':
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
        original_step = draw.step
        routes = {key: (leads.lead(route, items), route['colour']) for key, route in plan['routes'].items()}
        if cover:
            scene = [(*items[i], True) for i in plan['cover']['refs']]
            scene += [(draw.tube('all-'+key, cable), colour, np.eye(4), True)
                      for key, (cable, colour) in routes.items()]
            save(draw.straight(scene, plan['cover']['eye'], 1300, 1300), dest/'cover.webp')
        for n in numbers:
            draw.step = original_step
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
                           cables=[(*live[k], k in fresh or k in step.get('unplug', {})) for k in names])
            for k, route in plan['routes'].items():
                if pose := route.get('feeding', {}).get(key):
                    options['cables'].append((loose_lead(routes[k][0], pose), route['colour'], key == route['start']))
            file = Path(folder) / 'view.png'
            print(n, key, flush=True)
            if key == 'release':
                poses = [wire[0][1][1] for wire in live.values()]
                hand = [(p[:3, 3] + p[:3, 2]*20, p[:3, 3] + p[:3, 2]*104) for p in poses]
                pivot = (draw.camera(step['eye']) @ np.mean([a for a, b in hand], axis=0))[:2]
                options['focus'] = ((pivot - [100, 74]).tolist(), (pivot + [100, 74]).tolist())
            if key == 'lid':
                groups[-1] = groups[-1][0], groups[-1][1] * 1.74
                hand = [(a, np.array(a) + (np.array(b)-a)*1.78) for a,b in hand]
            if key in plan.get('servicePose', {}) and step.get('hand'):
                pieces = [(*part, shift) for group, shift in groups for part in group]
                picture = draw.step(file, n, before, pieces, step['eye'], arrows=hand, **options)
            elif groups:
                draw.SMALL = 0 if key in ('join-motors', 'add-117-1', 'add-126-1') else threshold
                pull.joints = partial(grips, moulded=not hand)
                def alignment(rows, shifts):
                    # Show the rail holes before the motor lugs cover them.
                    # The two battery supports line up with the rails before pinning.
                    from socket_marks import Socket
                    marks = mark_holes(rows, shifts)
                    for i, (_, _, pos, turn) in enumerate(rows):
                        if not np.any(shifts[i]) and key == 'add-251-0' and rows[i][0] == '32278':
                            for pin in (239, 240, 245, 246):
                                centre = items[pin][2][:3, 3]
                                axis = items[251][2][:3, 1]
                                if abs((centre - pos) @ items[251][2][:3, 2]) < .1:
                                    p = centre + axis*20
                                    if abs((p-pos) @ axis) < 1:
                                        marks.append((p-axis*10, -axis, Socket(i, rows[i][0], tuple(p), None)))
                        if not np.any(shifts[i]):
                            continue
                        if key in ('add-117-1', 'add-126-1'):
                            holes = [-120, -80]
                        elif key == 'add-251-0':
                            holes = [-40, 40]
                        else:
                            continue
                        matrix = np.reshape(turn, (3, 3))
                        for x in holes:
                            p = pos + shifts[i] + x * matrix[:, 2]
                            hole = Socket(i, rows[i][0], tuple(p), None)
                            for normal in [matrix[:, 1], -matrix[:, 1]]:
                                marks.append((p + normal*10, normal, hole))
                    return marks
                draw.marks = alignment
                # The grey pivot and the toe pin already sit in their own
                # beams. Aim only at the sockets this join actually closes.
                if key in ('fit-146-0', 'fit-163-0', 'fit-173-0', 'fit-201-0', 'fit-220-0'):
                    def arrows_to_pins(*args, arrows=(), rings=(), **kwargs):
                        def on_target(arrow):
                            start, end = arrow
                            axis = np.subtract(start, end)
                            axis /= np.linalg.norm(axis)
                            return any(np.linalg.norm(np.cross(c - start, axis)) < 1 for c, _, _ in rings)
                        return original_step(*args, arrows=list(filter(on_target, arrows)), rings=rings, **kwargs)
                    draw.step = arrows_to_pins
                if key == 'add-148-1':
                    # The opposite pivot is already in place on this line.
                    p = items[148][2][:3, 3]
                    v = items[148][2][:3, 0]
                    options['arrows'] = [(p - 22*v, p - 5*v)]
                with outwards(step):
                    picture = draw.auto(file, n, before, groups, step['eye'], hand=hand,
                                        whole=step.get('whole', False), view=not step.get('alone'),
                                        arrow_gap=4, **options)
                print('Visibility', n, *draw.REPORT[n], flush=True)
            else:
                picture = draw.step(file, n, before, [], step['eye'], arrows=hand, **options)
            details = [section(items, detail) for detail in plan['sections'].get(key, [])]
            for route in plan['routes'].values():
                if not ends(route, key):
                    continue
                if route.get('start', route['first']) == key:
                    # Keep the cable count clear of three-digit step numbers.
                    from PIL import Image
                    tray = Image.new('RGB', picture.size, 'white')
                    plates.lead_tray(tray, [route])
                    picture.paste(tray.crop((207, 24, 545, 109)), (251, 24))
                panel = plates.connector_detail(route, items)
                for side in ends(route, key):
                    details.append(panel.crop((side*panel.width//2, 0, (1+side)*panel.width//2, panel.height)))
            if key == 'thread':
                detail = draw.step(file, n, before, [], [-.6, -1, .74], arrows=[], **(options | {'tags': []}))
                details.append(detail)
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
