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
    link = data['url']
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
        row['page'] = page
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
        arrows.extend(step.get('arrows', []))
        if not arrows:
            errors.append(f'{n} {label}: no arrows')
        if not (opts.images or opts.check):
            continue
        unseen = None
        split = count + len(step['refs'])
        for eye, name in zip(angles, row['pictures']):
            marks, _, missed, alternatives = holes.look(
                library, seats, moved, list(range(count, split)), list(range(split, len(order))),
                eye, suggest=opts.suggest)
            if alternatives:
                print(n, alternatives[0], flush=True)
            unseen = missed if unseen is None else missed & unseen
            jobs.append([name, eye, moved, count, 1200, page, arrows, step.get('closeup', 0), marks, bool(step.get('closeup'))])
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
            prepare.geometry({row[0] for row in parts.values()})
            job = dict(mesh=str(prepare.BUILD / 'cad.json'), dest=str(out), author='LEGO',
                       url=link, jobs=jobs, details={}, credit=credit, outline=True, draft=True)
            subprocess.run(['node', str(HERE.parent / 'bonus.cjs')], text=True,
                           input=json.dumps(job), check=True)
    if errors:
        print(*errors, sep='\n')
        sys.exit(1)
    print(f'{len(steps)} steps, {len(parts)} parts')


if __name__ == '__main__':
    main()
