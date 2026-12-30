"""Render GRIPP3R from stable LDraw IDs and its page-by-page plan."""
import argparse
from collections import Counter
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(MODELS), str(ROOT / 'cad')]
import step_plan
import cables
import numpy as np
from bonus import Library, prepare, pull


def row(line):
    fields = line.split()
    return [fields[-1][:-4], int(fields[1]), list(map(float, fields[2:5])), list(map(float, fields[5:14]))]


class Leads(cables.Leads):
    def picture(self, *args, **kwargs):
        cords = super().picture(*args, **kwargs)
        for port, cable, *_ in cords:
            cable[1] = {"A": 25, "B": 14, "C": 1, "4": 4, "1": 2}[port]
        return cords

    def curve(self, name, way, rows, out=(0, 0)):
        if not any(out):
            return super().curve(name, way, rows, out)
        # When a plug moves out, take its end of the cable with it.
        # Otherwise the old first two knots can lie inside the raised plug.
        knots = np.array(way['points'], float)
        length = np.r_[0, np.linalg.norm(np.diff(knots, axis=0), axis=1).cumsum()]
        for end, distance, along in zip(cables.ENDS, out, (length, length[-1]-length)):
            if distance:
                pose = self.seat(rows[self.table[name][end]], name if end == 'brick' else None)
                t = np.clip((along-20) / 155, 0, 1)
                scale = 1 - t*t*(3 - 2*t)
                knots += (distance*scale[:, None])*pose[:3, 2]
        return super().curve(name, dict(way, points=knots), rows, out)


def wiring(library, plan):
    table = {name: dict(device=key, cm=35 if name in ('1', '4') else 25, brick=plan['brick'], ways=[])
             for name, key in plan['devices'].items()}
    # These three stay in the EV3 when it leaves the motors for a battery change.
    for name in 'ABC':
        table[name]['by'] = plan['brick']
    poses = {}
    for n, step in enumerate(plan['steps'], 1):
        for key in step.get('routes', []):
            route = plan['routes'][key]
            if route.get('away'):
                ids, vector = plan['parked'][step['id']]
                poses[f'{n:02}'] = [(ids, vector)]
            table[key.split('-')[0]]['ways'].append((n, route))
    return Leads(library, table, pulls=poses)


def check_cables(leads, frames, parts):
    since = {key: n for n, frame in enumerate(frames, 1) for key in frame.step['refs']}
    placed = [(since[key], parts[key]) for key in sorted(parts)]
    return leads.check(placed, len(frames))


def pivot_picture(spec, index, rows, order, base):
    """Two motions at each arm and sliding pins at the shoulder covers."""
    k = spec['side']
    view = rows.copy()
    if 'brace' in spec:
        for i in range(base, len(rows)):
            pos = np.subtract(rows[i][2], 22*np.array(spec["front"]))
            view[i] = [*rows[i][:2], pos.tolist(), rows[i][3]]
        if not index:
            for i in range(base, len(rows)):
                view[i] = [*rows[i][:2], np.add(view[i][2], [308, 0, 0]).tolist(), rows[i][3]]
            path = [np.add(spec['brace'], [x, 0, 0]).tolist() for x in (158, 12)]
            return view, [path], [], 86
        normal = np.array(spec['front'])
        centres = [np.add(spec['entry'], [x, 0, 0]) for x in (-100, 100)]
        ends = [np.add(spec["entry"], [x, 0, 0]) for x in (-136, 136)]
        paths = [] if index == 1 else [[(c - 94*normal).tolist(), (c - 45*normal).tolist()] for c in ends]
        markers = [[(c + (20 if index == 1 else 0)*normal).tolist(), normal.tolist()] for c in centres]
        return view, paths, markers, 95
    if 'stop' in spec:
        pin, case = order.index(spec['stop']), order.index(spec['cover'])
        y, z = rows[pin][2][1:]
        point = lambda x: [x*k, y, z]
        if index == 0:
            # Draw the exposed end inside the beam, then slide the cover into place.
            view[pin] = [*rows[pin][:2], point(60), rows[pin][3]]
            pos = np.add(rows[case][2], spec['step'])
            view[case] = [*rows[case][:2], pos.tolist(), rows[case][3]]
            near = np.add(point(90), spec['step'])
            return view, [[near.tolist(), (near - .66 * np.array(spec['step'])).tolist()]], [[near.tolist(), [-k, 0, 0]]], 111
        if index == 1:
            view[pin] = [*rows[pin][:2], point(60), rows[pin][3]]
            return view, [[point(7), point(29)]], [], 95
        return view, [], [], 105
    origin = np.array(spec['centre'])
    deg = np.radians(k * spec['angles'][index])
    c, s = np.cos(deg), np.sin(deg)
    turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for i in range(base, len(rows)):
        part, colour, pos, mat = rows[i]
        p = origin + turn @ (np.array(pos) - origin)
        p[2] -= 75 if not index else 0
        view[i] = [part, colour, p.tolist(), (turn @ np.reshape(mat, (3, 3))).ravel().tolist()]
    if index == 0:
        x, y, z = spec['centre']
        return view, [[[x, y, z-65], [x, y, z-10]]], [[[x, y, z-85], [0, 0, -1]]], 114
    if index == 1:
        path = []
        for angle in np.linspace(deg, 0, 5):
            planar = [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
            x, y = origin[:2] + planar @ (np.array(spec['top'][:2]) - origin[:2])
            path.append([x, y, spec['top'][2]+43])
        target = np.add(spec['top'], [0, 0, 10])
        import holes
        cross = holes.socket_marks.renderer_mark(target, np.array([0, 0, 1]), [1, 0, 0])
        return view, [path], [cross], 122
    return view, [], [], 0


def build(folder, dest, only, geometry, render):
    plan, lines, frames = step_plan.load(folder)
    parts = {i: row(line) for i, line in lines.items()}
    library = Library(prepare.source('ldraw-library.zip'))
    if render:
        import holes, sections

    dest.mkdir(parents=True, exist_ok=True)
    leads = wiring(library, plan)
    link = plan['reader']['url']
    credit = plan['reader']['copyright']
    jobs, actions, errors = [], [], []
    for n, frame in enumerate(frames, 1):
        step = frame.step
        label = step['id']
        page = step['page']
        views = [step['eye']]
        if 'second' in step:
            views.append(step['second'])
        pivot = plan['pivots'].get(label)
        if pivot:
            views = pivot['eyes']
        close = [None] * len(views)
        for k, view in plan.get('macros', {}).get(label, []):
            close.append(k)
            views.append(view)
        count = len(views) + bool(step.get('detail'))
        images = [f'steps/gripp3r-{n:02}{suffix}.png' for suffix in ['', 'a', 'b', 'c', 'd'][:count]]
        if label == plan['final']:
            images.append(f'steps/gripp3r-{n:02}a.png')
        counts = Counter(f'{parts[i][0]}-{parts[i][1]}' for i in step['refs'])
        if counts == {"53992k01-256": 24, "53992k02-256": 12}:
            counts = {"53992-256": 1}
        if counts.pop('99385c01-15', 0):
            counts.pop('99386-4')
            counts['95648-15'] = 1
        options = {key: step[key] for key in ('cables', 'optional') if key in step}
        actions.append(dict(**options, text=['\n'.join(t) for t in step['text']], parts=counts, pictures=images, page=page, pages=[page,page]))
        if not geometry or only and str(n) not in only and label not in only:
            continue
        order = frame.before + step['refs'] + step.get('join', [])
        base = len(frame.before)
        shifted, offset = plan.get('shift', {}).get(label, ([], []))
        if shifted:
            order = [i for i in order if i not in shifted] + shifted
            base -= len(shifted)
        removed = step.get('off', [])
        if removed:
            moving = [key for group, vector in removed for key in group]
            order = [i for i in order if i not in moving] + moving
            base -= len(moving)
        if pivot and 'stop' in pivot:
            order.remove(pivot['stop'])
            order.insert(base-1, pivot['stop'])
            base -= 1
        parked, delta = plan.get('parked', {}).get(label, ([], []))
        seat = []
        for i in order:
            pid, colour, pos, matrix = parts[i]
            if i in parked:
                pos = [a+b for a, b in zip(pos, delta)]
            seat.append([pid, colour, pos, matrix])
        moves = [([order.index(i) for i in ids], vector) for ids, vector in frame.pull]
        moves.extend(([order.index(i) for i in ids], offset) for ids, offset in removed)
        if shifted and label != "skid-lock":
            moves.append(([order.index(i) for i in shifted], offset))
        try:
            rows, arrows = pull(library, seat, moves, order)
        except ValueError as exc:
            errors.append(f'{n} {label}: {exc}')
            continue
        if label in plan.get('tip_gap', []):
            for line in arrows:
                diff = np.subtract(line[-1], line[0])
                line[-1] = (line[-1] - 5*diff/np.linalg.norm(diff)).tolist()
        if label in plan['approach']:
            # First slide the open frame over the block, then lower it.
            for r in rows[base:]:
                r[2] = [a+b for a,b in zip(r[2], plan['approach'][label])]
            arrows = []
        if label == "skid-lock":
            for r in rows[base:]:
                r[2][1] += offset[1]
            arrows.append([[0, 186, 150], [0, 156, 150]])
        if removed:
            arrows = [line[::-1] for line in arrows]
        arrows.extend(step.get('arrows', []))
        if not render:
            continue
        unseen = None
        for index, (eye, name, focus) in enumerate(zip(views, images, close)):
            unplug = label in plan['unplug']
            done = bool(step.get('restore'))
            cords = leads.picture(n - 1 if label == 'touch-fit' else n, dict(zip(order, rows)), unplug, eye, seated=done or label == "touch-fit")
            if removed:
                # Keep leads attached to the assembly when it moves as a unit.
                active = {i: offset for group, offset in removed for i in group}
                for port, cable, *_ in cords:
                    end = leads.table[port]['device' if 'device' in leads.way(port, n)[0]['ends'] else 'brick']
                    if end in active:
                        # The seated plug already uses the displaced socket.
                        # Move the loose end and the bends, then draw once.
                        delta = np.asarray(active[end])
                        way = leads.way(port, n)[0]
                        moved = dict(way, points=(np.asarray(way["points"]) + delta).tolist())
                        _, rings, plugs = leads.curve(port, moved, dict(zip(order, rows)))
                        cable[0] = leads.shape(rings, plugs)
            faint = [r for _, r, new, *_ in cords if not new]
            vivid = [r for _, r, new, *_ in cords if new]
            tags, lines = [], []
            for _, _, _, plugs, tagged, _ in cords:
                tags.extend((letter, spot, k+len(lines) if k >= 0 else k) for letter, spot, k in tagged)
                lines.extend(plugs)
            display = rows
            if label in plan['lid']:
                way = plan['lid'][label]
                b = order.index(plan['brick'])
                pid, colour, at, turn = rows[b]
                spot = lambda y, z: (np.array(at) + np.reshape(turn, (3, 3)) @ [0, y, z]).tolist()
                display = rows.copy()
                display[b] = ['99141c01', colour, at, turn]
                part, path = '99143', [(94, 0), (114, 0), (164, -84), (54+way, -84)]
                if label == 'battery-pack':
                    # It reaches 17 mm into the brick, so it comes out 2 cm before it moves aside.
                    part, path = '95656', [(94, 0), (119, 0), (144, 0), (152, -14), (174, -70), (54+way, -84)]
                vivid.append([part, 71, spot(90+way, -84), turn])
                arrows = [[spot(*point) for point in path]]
            begin = base + len(step['refs']) if not shifted else base
            marks, hidden = [], set()
            if not pivot and (not step.get('optional') and not step.get('routes') or step.get('join')):
                marks, _, hidden, _ = holes.look(
                    library, seat, rows, list(range(base, begin)), list(range(begin, len(rows))), eye,
                    home=list(range(base, len(rows))) if label == 'skid-lock' else [],
                    others=[solid for *_, solids in cords for solid in solids])
            if label == 'first-gear':
                # Mark the axle centre where the loose gear will sit.
                marks.append([[20, 0, 50], [1, 0, 0]])
            if label.endswith('arm-rod'):
                # 32062 is the solid male axle. Only the 32054 bush takes it.
                axle = order.index(step['refs'][-1])
                assert rows[axle][0] == '32062'
                marks = [m for m in marks if np.linalg.norm(np.subtract(m[0], rows[axle][2])) > 21]
                hidden = {x for x in hidden if x[:2] != ('hole', axle)}
            unseen = hidden if unseen is None else unseen & hidden
            zoom = step.get('closeup', 110 if marks else 0)
            if label in plan['lid']:
                zoom = 68
            tight = focus is not None
            if pivot:
                display, arrows, marks, zoom = pivot_picture(pivot, index, rows, order, base)
                tight = bool(arrows)
            if label == 'ev3':
                _, colour, at, turn = rows[-1]
                rot = np.reshape(turn, (3, 3))
                display = rows.copy()
                display[-1] = ['99141c01', colour, at, turn]
                vivid.append(['95656', 71, (at + rot @ [0, 90, 0]).tolist(), turn])
                arrows = [[[-85, -232, -230], [-85, -110, -230]],
                          [[85, -232, -230], [85, -110, -230]]]
            if focus is not None:
                lines = [lines[focus]]
                if label == 'touch-wire' or unplug:
                    # Keep the arrowhead in the gap, clear of the plug or the socket.
                    start, end = lines[0]
                    lines = [[start, (.25*np.array(start) + .75*np.array(end)).tolist()]]
                tags = [(letter, position, 0) for letter, position, k in tags if k == focus]
                zoom = 92
            if removed:
                zoom = 96
            jobs.append([name, eye, [*display[:base], *faint, *display[base:], *vivid],
                         0 if done else base+len(faint), 1200, page,
                         [*arrows, *lines], zoom, marks, tight, len(lines), tags])
        if unseen and step.get('detail'):
            # The section explicitly shows how far the axle goes into each of these.
            shown = set(step['detail']['show'])
            unseen = {x for x in unseen if x[0] != 'hole' or order[x[1]] not in shown}
        if unseen and counts == {'53992-256': 1}:
            # The belt is one continuous rubber part. Check its visibility as a unit.
            if len(unseen) < len(step['refs']):
                unseen = {x for x in unseen if x[0] != 'part'}
        if unseen:
            errors.append(f'{n} {label}: hidden {sorted((tag, order[i]) for tag, i, *_ in unseen)}')
        if label == plan['final']:
            all_parts = list(parts.values()) + [r for _, r, *_ in leads.picture(n, parts, seated=True)]
            jobs.append([images[-1], [-.56, -.33, 1], all_parts, 0, 1200, page])
        if detail := step.get('detail'):
            cut = {**detail, 'axis': order.index(detail['axis'])+1,
                   'show': [order.index(i)+1 for i in detail['show']]}
            sections.draw(library, seat, cut, dest / images[-1],
                          {'Source': f'{link}#page={page}', 'Copyright': credit,
                           'Description': 'GRIPP3R', 'License': 'https://creativecommons.org/licenses/by-sa/4.0/'})
    if geometry and not only:
        errors.extend(check_cables(leads, frames, parts))
    reader = dict(name='GRIPP3R', designer='LEGO', source=link, kit=31313,
                  extra=plan['reader']['extra'], cables=plan['reader']['cables'], ports=plan['reader']['ports'], steps=actions)
    (dest / 'reader.json').write_text(json.dumps(reader, ensure_ascii=False, indent=1) + '\n')
    if render:
        if not only or 'cover' in only:
            done = {i: parts[i] for i in plan['cover']['refs']}
            assembly = list(done.values()) + [r for _, r, *_ in leads.picture(len(frames), done, seated=True)]
            x, y, z = plan['cover']['eye']
            for key, side in [('reference', [x, y, z]), ('rear', [-x, y, -z]), ('underside', [x, 1.6, z])]:
                jobs.append([f'gripp3r-{key}.png', side, assembly, 0, 1200, 1])
        with TemporaryDirectory() as tmp:
            prepare.BUILD = Path(tmp)
            prepare.geometry({r[0] for r in parts.values()} | {'933c01', '99141c01', '99143', '95656'})
            mesh = Path(tmp) / 'cad.json'
            mesh.write_text(json.dumps(json.loads(mesh.read_text()) | leads.shapes))
            data = dict(mesh=str(Path(tmp) / 'cad.json'), dest=str(dest), author='LEGO', url=link,
                        jobs=jobs, details={}, credit=credit, outline=True, draft=True)
            subprocess.run(['node', str(MODELS / 'bonus.cjs')], input=json.dumps(data), text=True, check=True)
            for name, (_, tags) in json.loads((dest / 'plugs.json').read_text()).items():
                if tags:
                    cables.annotate(dest / name, tags)
    if errors:
        print(*errors, sep='\n')
        raise SystemExit(1)
    print(f'{len(frames)} steps, {len(parts)} parts')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--folder', type=Path, default=HERE)
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--only', nargs='*')
    cli.add_argument('--images', action='store_true')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    build(args.folder, args.output.resolve(), args.only, args.check or args.images, args.images)
