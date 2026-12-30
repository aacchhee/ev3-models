"""Generate R3PTAR illustrations with the 31313 renderer."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(ROOT / 'cad')]
import step_plan
from bonus import Library, prepare, pull, outwards


def decode(line):
    fields = line.split()
    return [fields[14][:-4], int(fields[1]), list(map(float, fields[2:5])), list(map(float, fields[5:14]))]


def rim_marks(library, seats, moved, eye, marks, missed):
    """The 42610 bore ends 8 LDU from centre. Its rim extends to 10 LDU."""
    import holes
    import numpy as np
    shift = np.array([np.subtract(b[2], a[2]) for a, b in zip(seats, moved)])
    mouths = holes.socket_marks.marks(library, seats, shift, holes.joints(library, seats))
    rings = [(at + 2 * normal, normal, socket) for at, normal, socket in mouths
             if socket.part == '42610']
    solids = [np.asarray(library.triangles(pid + '.dat')).reshape(-1, 3, 3)
              @ np.reshape(m, (3, 3)).T + xyz for pid, _, xyz, m in moved]
    view = holes.sight.Sight(solids, [], rings)
    direction = holes.sight.unit(eye)
    hidden, _ = view.look(direction)
    for at, normal, socket in rings:
        if socket not in hidden and normal @ direction > holes.sight.FACE:
            marks = [m for m in marks if np.linalg.norm(at - m[0]) > 3]
            marks.append(holes.socket_marks.renderer_mark(at, normal, None))
            key = tuple(np.round(socket.centre - shift[socket.row], 1))
            missed.discard(('hole', socket.row, key))
    return marks


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--only', nargs='+')
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--images', action='store_true')
    cli.add_argument('--suggest', action='store_true')
    opts = cli.parse_args()
    plan, source, steps = step_plan.load(HERE)
    parts = {i: decode(row) for i, row in source.items()}
    library = Library(prepare.source('ldraw-library.zip'))
    out = opts.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    data = step_plan.reader(plan, source)
    link = data['source']
    numbers = {frame.step['id']: n for n, frame in enumerate(steps, 1)}
    table = {name: {**lead, 'ways': [(numbers[key], way) for key, way in lead['ways']]}
             for name, lead in plan.get('leads', {}).items()}
    import cables
    import numpy as np

    class Plugs(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            # In a close-up pull the first bend out with the plug. This
            # keeps the flat cord behind the latch in the exploded view.
            points = np.array(way['points'], dtype=float)
            for end, line, distance in zip(cables.ENDS, (points, points[::-1]), out):
                if distance:
                    host = rows[self.table[name][end]]
                    plug = self.seat(host, name if end == 'brick' else None)
                    for point, weight in zip(line, (1, 1, 1, .94, .55, .16)):
                        point += weight * distance * plug[:3, 2]
            return super().curve(name, {**way, 'points': points}, rows, out)

    leads = cables.Leads(library, table)
    plugs = {}
    if opts.check and not opts.only and set(parts) == set(range(1, len(parts) + 1)):
        placed = {i: n for n, frame in enumerate(steps, 1) for i in frame.step['refs']}
        check = [(placed[i], parts[i]) for i in sorted(parts)]
        gone = [(numbers[key], len(steps), removed)
                for key, removed in plan.get('removed', {}).items()]
        if faults := leads.check(check, len(steps), gone):
            raise ValueError(faults)
    credit = ('Original design by LEGO. Redrawn by Brick Studio. Guide redesign and drawings: '
              'Andrey Chesnokov. CC BY-SA 4.0. LDraw.org parts CC BY 2.0 and 4.0.')
    if opts.images or opts.check:
        import holes
        import sections
    jobs, errors = [], []
    for n, (frame, row) in enumerate(zip(steps, data['steps']), 1):
        step = frame.step
        label = step['id']
        page = step['page']
        angles = [step['eye']]
        if 'second' in step:
            angles.append(step['second'])
        section = step.get('detail')
        route = plan['routes'].get(label)
        row['pages'] = [page, page]
        if 'cables' in step:
            row['cables'] = step['cables']
        row['parts'] = {k: int(v) for k, v in (entry.split(':') for entry in row['parts'].split())}
        if "99550c01-15" in row['parts']:
            # Show the motor once. Its turning hub has its own LDraw transform.
            assert row['parts'].pop("99550c01-15") == row['parts'].pop("99617c01-4") == 1
            row['parts']['95658-15'] = 1
        row['pictures'] = [f'steps/r3ptar-{n:02}{tag}.png'
                           for tag in ('', 'a', 'b')[:len(angles) + bool(section) + bool(route)]]
        if opts.only and str(n) not in opts.only and label not in opts.only:
            continue
        before = frame.before.copy()
        moves = list(frame.pull)
        taking_off = bool(step.get('off'))
        if taking_off:
            moves = [*moves, *step['off']]
        for earlier, later, ids, vector in plan.get('lift', []):
            if numbers[earlier] <= n <= numbers[later]:
                if label in (earlier, later):
                    taking_off = label == earlier
                    moves.append((ids, vector))
                else:
                    before = [i for i in before if i not in ids]
        loose = [i for ids, _ in moves for i in ids if i in before]
        before = [i for i in before if i not in loose]
        order = before + step['refs'] + step.get('join', []) + loose
        count = len(before)
        seats = [parts[i] for i in order]
        for pin, until, shift in plan.get("parked", []):
            if pin in order and n < numbers[until]:
                i = order.index(pin)
                part, color, at, rotation = seats[i]
                seats[i] = [part, color, [x+y for x,y in zip(at, shift)], rotation]
        vectors = [([order.index(i) for i in group], move) for group, move in moves]
        try:
            moved, arrows = pull(library, seats, vectors, order)
        except ValueError as exc:
            errors.append(f'{n} {label}: {exc}')
            continue
        advancing = [([i], shift) for i, until, shift in plan.get("parked", []) if label == until]
        for ids, shift in advancing:
            for identity in ids:
                i = order.index(identity)
                part, color, at, rotation = moved[i]
                moved[i] = [part, color, [x+y for x,y in zip(at, shift)], rotation]
        if taking_off:
            moving = [moved[i] for i in range(count, len(order))]
            arrows = outwards(library, moving, arrows)
        basic = moved
        arrows.extend(step.get('arrows', []))
        if label not in ('finished', 'beacon') and not arrows and not any(n == k for lead in table.values() for k, _ in lead['ways']):
            errors.append(f'{n} {label}: no arrows')
        if not (opts.images or opts.check):
            continue
        unseen = None
        split = count + len(step['refs'])
        for eye, name in zip(angles, row['pictures']):
            count = len(before)
            moved = list(basic)
            routes = {}
            for port, lead in table.items():
                device = lead['device']
                way, _ = leads.way(port, n)
                if way and device in order and way['ends'] == 'device':
                    shift = [a-b for a,b in zip(moved[order.index(device)][2], parts[device][2])]
                    routes[port] = {**lead, 'ways': [(k, {**path, 'points':
                        [[x+y for x,y in zip(point, shift)] for point in path['points']]})
                        for k, path in lead['ways']]}
                else:
                    routes[port] = lead
            current = Plugs(library, routes)
            cords = current.picture(n, dict(zip(order, moved)), eye=eye)
            leads.shapes.update(current.shapes)
            marks, _, missed, alternatives = holes.look(
                library, moved if advancing else seats, moved, list(range(count, split)), list(range(split, len(order))),
                eye, suggest=opts.suggest, others=[t for *_, solids in cords for t in solids])
            if taking_off:
                marks = []
                missed = {reason for reason in missed if reason[0] == 'part'}
            if label in ('skid-wheel', 'other-tyre'):
                marks = rim_marks(library, seats, moved, eye, marks, missed)
            # Holes to line up before their axle comes. The third field names a part that is pulled out.
            for at, normal, *owner in step.get('sockets', []):
                if owner:
                    i = order.index(owner[0])
                    at = np.add(at, np.subtract(moved[i][2], parts[owner[0]][2]))
                marks.append(holes.socket_marks.renderer_mark(at, normal, None))
            if alternatives:
                print(n, alternatives[0], flush=True)
            unseen = missed if unseen is None else missed & unseen
            faded, fresh, lines, tags, tracking = [], [], [], [], []
            for port, cord, new, paths, labels, _ in cords:
                if new or label == 'finished':
                    cord[1] = plan['trace'][port]
                (fresh if new else faded).append(cord)
                tags.extend((txt, at, key + len(lines) if key >= 0 else key) for txt, at, key in labels)
                lines.extend(paths)
                tracking.extend((n, port, k) for k in range(len(paths)))
            if len(lines) == 2 and len(angles) == 2:
                # Frame each moving plug separately so the latch and letter fill a phone screen.
                which = angles.index(eye)
                tags = [(txt, at, 0) for txt, at, i in tags if i == which]
                lines, tracking = [lines[which]], [tracking[which]]
            plugs[name] = tracking
            if 120 in order:
                ev3 = order.index(120)
                body = moved[ev3]
                moved[ev3] = ["99141c01", *body[1:]]
                _, _, (x, y, z), rot = body
                backup = label == "battery" and name.endswith('a.png')
                power = ["99143" if backup else "95656", 71,
                         [x, y + (185 if label == "battery" else 90), z], rot]
                moved.insert(ev3+1, power)
                if ev3 < count:
                    count += 1
            if advancing:
                # A parked pin stays in the first beam while pushed through the second.
                # The cutaway gives the remaining insertion depth.
                for ids, shift in advancing:
                    for identity in ids:
                        k = order.index(identity)
                        if 120 in order and k > order.index(120):
                            k += 1
                        moved.append(moved.pop(k))
                        count -= 1
            directions = arrows
            if label in plan.get('paired', []):
                # The far pin is hidden by the EV3. Show its arrow in the opposite view.
                directions = [a for a in arrows if a[0][0] * eye[0] > 0]
            if label == "finished":
                fresh, faded = faded + fresh, []
                count, marks = 0, []
            if eye == step.get('second') and label == 'join-drive':
                # Side view of the joint after seating, before the pivot goes in.
                joint = [seats[order.index(i)] for i in plan['seated']]
                jobs.append([name, eye, joint, 0, 1200, page])
                continue
            if label == 'support-fork' and eye == step.get('second'):
                # Isolate the complete head support beside the centre beam.
                support = [seats[order.index(i)] for i in (277, 270, 278, 279, 282, 284, 281)]
                aligned = [holes.socket_marks.renderer_mark(at, normal, None)
                           for at, normal, *owner in step['sockets'] if owner]
                jobs.append([name, eye, support, 2, 1200, page, [], 0, aligned])
                continue
            zoom = step.get('closeup', 0)
            jobs.append([name, eye, moved[:count]+faded+moved[count:]+fresh, count+len(faded),
                         1200, page, directions+lines, zoom, marks,
                         bool(zoom), len(lines), tags])
        if route:
            # Show the whole cable path with both keyed plugs seated.
            wired = current.picture(n, dict(zip(order, basic)), seated=True)
            cables_old, active = [], []
            for port, cord, *_ in wired:
                if port == route['port']:
                    cord[1] = plan['trace'][port]
                    active.append(cord)
                else:
                    cables_old.append(cord)
            leads.shapes.update(current.shapes)
            _, _, scene, _, size, *_ = jobs[-1]
            earlier = scene[:len(scene)-len(wired)]
            name = row['pictures'][-1]
            plugs[name] = []
            jobs.append([name, route['eye'], earlier + cables_old + active, len(earlier + cables_old),
                         size, page, [], route['zoom']])
        if unseen:
            errors.append(f'{n} {label}: hidden {sorted((tag, order[i]) for tag, i, *_ in unseen)}')
        if section and opts.images:
            detail = {**section, 'axis': order.index(section['axis']) + 1,
                      'show': [order.index(i) + 1 for i in section['show']]}
            sections.draw(library, seats, detail, out / row['pictures'][-1],
                          {'Description': 'R3PTAR', 'Copyright': credit,
                           'License': 'https://creativecommons.org/licenses/by-sa/4.0/',
                           'Source': f'{link}#page={page}'})
    (out / 'reader.json').write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    if opts.images:
        with TemporaryDirectory() as temp:
            prepare.BUILD = Path(temp)
            prepare.geometry({row[0] for row in parts.values()} | {'933c01','99141c01','99143','95656'})
            mesh = prepare.BUILD / 'cad.json'
            mesh.write_text(json.dumps(json.loads(mesh.read_text()) | leads.shapes))
            job = dict(mesh=str(prepare.BUILD / 'cad.json'), dest=str(out), author='LEGO',
                       url=link, jobs=jobs, details={}, credit=credit, outline=True, draft=opts.suggest)
            subprocess.run(['node', str(HERE.parent / 'bonus.cjs')], text=True,
                           input=json.dumps(job), check=True)
            shown = {}
            for name, (areas, labels) in json.loads((out / 'plugs.json').read_text()).items():
                if labels:
                    cables.annotate(out / name, labels)
                for key, size in zip(plugs[name], areas, strict=True):
                    shown[key] = max(size, shown.get(key, 0))
            errors += [f'{n} port {k} plug {i} visible area {v}'
                       for (n, k, i), v in shown.items() if v < 150]
    if errors:
        print(*errors, sep='\n')
        sys.exit(1)
    print(f'{len(steps)} steps, {len(parts)} parts')


if __name__ == '__main__':
    main()
