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
from bonus import Library, prepare, pull


def decode(line):
    fields = line.split()
    return [fields[14][:-4], int(fields[1]), list(map(float, fields[2:5])), list(map(float, fields[5:14]))]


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
        row['pages'] = [page, page]
        if 'cables' in step:
            row['cables'] = step['cables']
        row['parts'] = {k: int(v) for k, v in (entry.split(':') for entry in row['parts'].split())}
        row['pictures'] = [f'steps/r3ptar-{n:02}{tag}.png'
                           for tag in ('', 'a', 'b')[:len(angles) + bool(section)]]
        if opts.only and str(n) not in opts.only and label not in opts.only:
            continue
        order = frame.before + step['refs'] + step.get('join', [])
        count = len(frame.before)
        seats = [parts[i] for i in order]
        vectors = [([order.index(i) for i in group], move) for group, move in frame.pull]
        try:
            moved, arrows = pull(library, seats, vectors, order)
        except ValueError as exc:
            errors.append(f'{n} {label}: {exc}')
            continue
        basic = moved
        arrows.extend(step.get('arrows', []))
        if not arrows and not any(n == k for lead in table.values() for k, _ in lead['ways']):
            errors.append(f'{n} {label}: no arrows')
        if not (opts.images or opts.check):
            continue
        unseen = None
        split = count + len(step['refs'])
        for eye, name in zip(angles, row['pictures']):
            count = len(frame.before)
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
            current = cables.Leads(library, routes)
            cords = current.picture(n, dict(zip(order, moved)), eye=eye)
            leads.shapes.update(current.shapes)
            marks, _, missed, alternatives = holes.look(
                library, seats, moved, list(range(count, split)), list(range(split, len(order))),
                eye, suggest=opts.suggest, others=[t for *_, solids in cords for t in solids])
            if alternatives:
                print(n, alternatives[0], flush=True)
            unseen = missed if unseen is None else missed & unseen
            faded, fresh, lines, tags, tracking = [], [], [], [], []
            for port, cord, new, paths, labels, _ in cords:
                (fresh if new else faded).append(cord)
                tags.extend((txt, at, key + len(lines) if key >= 0 else key) for txt, at, key in labels)
                lines.extend(paths)
                tracking.extend((n, port, k) for k in range(len(paths)))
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
            jobs.append([name, eye, moved[:count]+faded+moved[count:]+fresh, count+len(faded),
                         1200, page, arrows+lines, step.get('closeup', 0), marks,
                         bool(step.get('closeup')), len(lines), tags])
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
                       url=link, jobs=jobs, details={}, credit=credit, outline=True, draft=True)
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
