#!/usr/bin/env python3
"""Every check a script can do on an EV3 building guide. See README.md.

routine.py MODEL.ldr [READER.json] [--sets 45544,45560] [--library ZIP] [--quick] [--json OUT]

Without READER.json, a reader.json beside the model is used. Exit code 0: no fault (there may be
things to LOOK at), 1: at least one FAULT, 2: the run or one of the checks could not be done.
"""
import argparse, json, os, re, sys, time, traceback
from pathlib import Path

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[_v] = '1'  # one process, one core
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guidefiles

LIBRARIES = (HERE.parent / 'ldraw-library.zip', HERE.parents[1] / 'ldraw/used-parts.zip')
SHOWN = 6  # findings printed per check


def read_model(path):
    """[(n, step, part, colour, twelve numbers)], n counted from 1 over the type-1 lines."""
    rows, step, n = [], 1, 0
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        f = line.split(None, 14)
        if f[:2] == ['0', 'FILE']:
            raise ValueError('submodels (0 FILE) are not supported')
        if f[:2] == ['0', 'STEP']:
            step += 1
        elif f and f[0] == '1':
            if len(f) < 15:
                raise ValueError(f'broken part line: {line}')
            name = f[14].strip().replace('\\', '/').lower()
            if not name.endswith('.dat'):
                raise ValueError(f'{name}: submodels are not supported')
            n += 1
            rows.append((n, step, name[:-4], int(f[1]), [float(x) for x in f[2:14]]))
    if not rows:
        raise ValueError('no parts')
    return rows


def command_line():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('model', type=Path)
    cli.add_argument('reader', type=Path, nargs='?')
    cli.add_argument('--sets', help='such as 45544,45560 or 45544x2; default: "kit" in the reader file')
    cli.add_argument('--library', type=Path, help='official LDraw library ZIP')
    cli.add_argument('--quick', action='store_true', help='leave out insertion and shared volume')
    cli.add_argument('--json', type=Path, help='write every finding to this file')
    return cli.parse_args()


def main():
    args = command_line()
    started = time.time()
    library = args.library
    if not library:
        library = next((p for p in LIBRARIES if p.is_file()), None)
    try:
        rows = read_model(args.model)
        reader_file = args.reader or args.model.with_name('reader.json')
        reader = None
        if args.reader or reader_file.is_file():
            reader = json.loads(reader_file.read_text(encoding='utf-8'))
            if not isinstance(reader, dict) or not isinstance(reader.get('steps'), list):
                raise ValueError(f'{reader_file}: no list "steps"')
        if args.library and not library.is_file():
            raise ValueError(f'{library}: no such file')
        sets = args.sets or (reader or {}).get('kit')
        if args.sets:
            guidefiles.parse_sets(sets)
        titles = guidefiles.Titles(library)
    except (OSError, ValueError, KeyError) as error:
        print(f'routine.py: {error}', file=sys.stderr)
        return 2

    geometry, why = None, 'no LDraw library (--library)'
    if library:
        try:
            import geometry
            geometry.init(str(library))
            unknown = sorted({r[2] for r in rows if geometry.g.lib.text(r[2] + '.dat') is None})
            if unknown:
                geometry, why = None, f'parts not in the library: {", ".join(unknown[:5])}'
        except ImportError as error:
            geometry, why = None, f'needs numpy, scipy and open3d ({error.name} is missing)'

    english = [guidefiles.joined((guidefiles.texts(s) or [''])[0]) for s in reader['steps']] if reader else []
    # steps whose text announces a unit that is built apart from the model
    table_steps = [k for k, t in enumerate(english, 1) if re.search(r'\bon the table\b|^build (the|a|two|this)\b|\bmodel aside\b', t, re.I)]
    last = max(r[1] for r in rows)

    checks = [  # (name, needs the library, function or None, why it is left out)
        ('joints', True, lambda: geometry.check_joints(args.model, not args.quick), None),
        ('insertion', True, lambda: geometry.check_insertion(args.model, table_steps), '--quick' if args.quick else None),
        ('hole names', True, lambda: geometry.check_holes(args.model, english[:last]), None if reader else 'no reader file'),
        ('counts', False, lambda: guidefiles.check_counts(rows, reader, titles, sets), None),
        ('texts', False, lambda: guidefiles.check_texts(rows, reader, titles), None if reader else 'no reader file'),
        ('pictures', False, lambda: guidefiles.check_pictures(reader, reader_file.parent), None if reader else 'no reader file'),
        ('step size', False, lambda: guidefiles.check_size(rows, titles), None),
    ]
    results, broken = [], False
    for number, (name, needs, run, skip) in enumerate(checks, 1):
        t = time.time()
        if not skip and needs and not geometry:
            skip, broken = why, True
        if skip:
            status, summary, found = 'SKIP', skip, []
        else:
            try:
                summary, found = run()
                status = 'FAULT' if any(f[0] == 'FAULT' for f in found) else 'LOOK' if found else 'OK'
            except Exception as error:  # one broken check must not hide the others
                traceback.print_exc()
                status, summary, found, broken = 'SKIP', f'COULD NOT RUN: {type(error).__name__}: {error}', [], True
        results.append(dict(number=number, check=name, status=status, summary=summary, seconds=round(time.time() - t, 1),
                            findings=[dict(level=l, step=s, text=x) for l, s, x in found]))

    seconds = round(time.time() - started)
    print(f'{args.model.resolve()}\n{len(rows)} parts, {last} steps; reader: {reader_file.name if reader else "none"}'
          f'{"; --quick" if args.quick else ""}; {seconds} s\n')
    for r in results:
        count = [f'{n} {level}' for level in ('FAULT', 'LOOK') if (n := sum(f['level'] == level for f in r['findings']))]
        print(f'{r["number"]} {r["check"]:<11}{r["status"]:<6} {"; ".join(([", ".join(count)] if count else []) + ([r["summary"]] if r["summary"] else []))}')
    for r in results:
        if r['findings']:
            print(f'\n== {r["number"]} {r["check"]}')
            for f in r['findings'][:SHOWN]:
                print(f'   {f["level"]:<6}{"step " + str(f["step"]) + ": " if f["step"] else ""}{f["text"]}')
            if len(r['findings']) > SHOWN:
                rest = r['findings'][SHOWN:]
                steps = guidefiles.numbered([f['step'] for f in rest if f['step']])
                print(f'   ... {len(rest)} more{f" (steps {steps})" if steps else ""}, see --json')
    if args.json:
        args.json.write_text(json.dumps(dict(model=str(args.model.resolve()), parts=len(rows), sets=str(sets or ''), quick=args.quick,
                                             seconds=seconds, checks=results), indent=1, ensure_ascii=False), encoding='utf-8')
    return 1 if any(r['status'] == 'FAULT' for r in results) else 2 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
