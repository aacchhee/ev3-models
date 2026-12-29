"""Regenerate the Gyro Boy reader, printable guide and verification inputs."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(ROOT / 'cad'), str(ROOT / 'tools/routine-check')]
import batteries
import count_guide
from guidefiles import Titles
from checks import verify
from finish import detail_files
from step_plan import load, reader

SAVED = ROOT / 'robots/gyro-boy/guide'
LINK = '../../../../../robots/gyro-boy/guide/'
LANGUAGES = ('en', 'nb', 'ru', 'de')


def source_pages(reference):
    """Expand the manual references in guide order, with the main view first."""
    pages = []
    for entry in reference.split(', '):
        start, _, end = entry.partition('–')
        first, last = int(start), int(end or start)
        if not 1 <= first <= last <= 119:
            raise ValueError(f'Invalid LEGO page reference {entry}')
        pages.extend(range(first, last + 1))
    if len(set(pages)) != len(pages):
        raise ValueError(f'Repeated LEGO page in {reference}')
    return pages


def data(plan, parts):
    doc = reader(plan, parts)
    for step, row in zip(plan['steps'], doc['steps'], strict=True):
        if step['id'] in plan['sections']:
            row['detail'] = plan['separate'].get(step['id'], 1)
        row['page'], *extra = source_pages(plan['pages'][step['id']])
        if extra:
            row['extraPages'] = extra
    doc['extra'] = [plan['batteries']['title']]
    doc['steps'].extend(batteries.rows(plan))
    return doc


def check_trays(plan, parts, doc):
    expected = Counter()
    stock = Counter()
    for line in parts.values():
        fields = line.split()
        design = fields[14][:-4]
        expected[f'{design}-{fields[1]}'] += 1
        stock[count_guide.norm(design)] += 1
    actual = Counter()
    for entry in doc['steps']:
        for token in entry['parts'].split():
            key, count = token.split(':')
            actual[key] += int(count)
    if actual != expected or sum(actual.values()) != 283:
        raise ValueError('Tray totals differ from LDraw')
    missing = count_guide.short(stock, [('45544', 1)])
    if missing:
        raise ValueError(f'Outside one 45544 set: {missing}')
    if set(plan['steps'][-1]['routes']) != set('ACD1234'):
        raise ValueError('Incomplete wiring')


def pick_list(plan, doc):
    """Tabulate actual step trays by LDraw design, including all helper assemblies."""
    names = Titles(ROOT / 'ldraw/used-parts.zip')
    stand, body = Counter(), Counter()
    for source, step in zip(plan['steps'], doc['steps']):
        for token in step['parts'].split():
            code, quantity = token.split(':')
            (stand if source['id'].startswith('stand-') else body)[code.split('-')[0]] += int(quantity)
    if (sum(stand.values()), sum(body.values())) != (48, 235):
        raise ValueError('Recheck the stand/body split')
    lines = ['# Gyro Boy · picking list', '',
             'One LEGO Education 45544 set supplies the 283 pieces in the [guide](BUILD.md).',
             'The last column counts compatible shapes in one set, independently of colour.',
             'Reserve seven cables as well, four 25 cm, two 35 cm and one 50 cm.',
             '', '| LDraw | Part | Stand | Robot | Total | In 45544 |', '| --- | --- | ---: | ---: | ---: | ---: |']
    for design, needed in sorted((stand + body).items()):
        stock = count_guide.D['sets']['45544'][count_guide.norm(design)]
        lines.append(f'| {design} | {names(design)} | {stand[design]} | {body[design]} | {needed} | {stock} |')
    lines.extend(['| | **Total** | **48** | **235** | **283** | |', '',
                  'The EV3 body and rechargeable pack appear separately at step 138.',
                  'The reader counts each item once, including the two halves of each turntable.', ''])
    return '\n'.join(lines)


def publication(plan, doc):
    manual = doc['url']
    title = '# Gyro Boy · LEGO Education 45544'
    md = [title, '', 'Use one 45544 set and its rechargeable pack. Keep the motors off.',
          'Build the stand separately. Count 48 pieces for the stand and 235 for the robot,',
          'including the pack. Reserve four 25 cm, two 35 cm and one 50 cm cable.',
          'The drawings use coloured lines to distinguish the black cables.',
          'From step 66 a helper holds the robot upright while you work.',
          'Charge the pack in the finished robot, through the socket below ports 1 to 4.',
          'Push cables 2 and 3 aside first. If the hanging tread link from step 101 is',
          'in the way, unclip it and clip it back on afterwards.',
          '', f'![Gyro Boy]({LINK}cover.webp)', '', doc['credit'][0], '',
          f'[LEGO guide]({manual}) · [Credits](CREDITS.md) · [Drawing licence]({doc["license"]})',
          '· [Parts](PARTS.md) · [Rebuild and check](README.md)', '']
    qmd = []
    last = plan['batteries']
    stages = [*plan['steps'], *last['steps']]
    for i, (step, row) in enumerate(zip(stages, doc['steps'], strict=True), 1):
        key = step['id']
        if key in plan['chapters']:
            chapter = plan['chapters'][key]
            md.extend([f'## {chapter[0]}', ''])
        elif step is last['steps'][0]:
            chapter = last['title']
            md.extend([f'## {chapter[0]}', '', 'These steps are our own. They add no parts.', ''])
        image = f'![{i}]({LINK}{i}.webp)'
        files = detail_files(i, row.get('detail', 0))
        for j, file in enumerate(files, 1):
            image += f'\n\n![{i} · +{j if len(files) > 1 else ""}]({LINK}{file})'
        links = [f'[LEGO {page}]({manual}#page={page})'
                 for page in [row['page'], *row.get('extraPages', [])] if page]
        source = [' · '.join(links), ''] if links else []
        qmd.extend([f'::::: {{#step-{i} .stage}}', ''])
        for language, heading, actions in zip(LANGUAGES, chapter, step['text'], strict=True):
            numbered = [f'{j}. {action}' for j, action in enumerate(actions, 1)]
            if language == 'en':
                md.extend([f'### {i}', '', image, '', *numbered, '', *source])
            qmd.extend([f'::: {{lang={language}}}', '', f'## {i} · {heading}', '', *numbered, '', ':::',''])
        qmd.extend([*source, '::: {.views}', '', image, '', ':::', '', ':::::', ''])
    return {'PARTS.md': pick_list(plan, doc), 'BUILD.md': '\n'.join(md), '_steps.qmd': '\n'.join(qmd)}


def routine_inputs(folder, plan, parts, doc):
    """Check connected builds separately. Re-index identified contacts after sorting by step."""
    cut = next(i for i, s in enumerate(plan['steps']) if s['id'] == 'right-leg')
    for name, start, stop in [('stand', 0, cut), ('body', cut, len(plan['steps']))]:
        root = folder / name
        out = root / 'models' / 'gyro-boy'
        out.mkdir(parents=True, exist_ok=True)
        ids, lines, boxes = [], [], []
        for i in range(start, stop):
            step, entry = plan['steps'][i], doc['steps'][i]
            ids.extend(step['refs'])
            if lines:
                lines.append('0 STEP')
            lines.extend(parts[key] for key in step['refs'])
            tray = {k: int(n) for k, n in (x.split(':') for x in entry['parts'].split())}
            pictures = [str(SAVED / f'{i+1}.webp')]
            pictures.extend(str(SAVED / file) for file in detail_files(i+1, entry.get('detail', 0)))
            boxes.append(dict(text=entry['text'], parts=tray, pictures=pictures))
        exceptions = []
        for e in json.loads((HERE / 'joint-exceptions.json').read_text()):
            if all(k in ids for k in e['placements']):
                e['placements'] = [ids.index(k)+1 for k in e['placements']]
                exceptions.append(e)
        (root / 'joint-exceptions.json').write_text(json.dumps(exceptions))
        (out / 'model.ldr').write_text('\n'.join(lines) + '\n')
        (out / 'reader.json').write_text(json.dumps({'kit': 45544, 'steps': boxes}))
        (root / 'part-ids.json').write_text(json.dumps(ids))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/gyro-boy')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--routine-inputs', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--images', action='store_true')
    mode.add_argument('--only')
    args = parser.parse_args()
    plan, parts, frames = load(HERE)
    doc = data(plan, parts)
    verify(HERE / 'model.ldr')
    check_trays(plan, parts, doc)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for name, text in publication(plan, doc).items():
        if args.check and (HERE / name).read_text(encoding='utf8') != text:
            raise ValueError(f'{name} differs from plan')
        if not args.check and not args.only:
            (out / name).write_text(text, encoding='utf8')
    if args.check:
        if doc != json.loads((SAVED / 'model.json').read_text(encoding='utf8')):
            raise ValueError('Reader differs from plan')
        files = {'model.json', 'cover.webp'} | {f'{i}.webp' for i in range(1, len(doc['steps'])+1)}
        files.update(file for i, s in enumerate(doc['steps'], 1) for file in detail_files(i, s.get('detail', 0)))
        if {p.name for p in SAVED.iterdir()} != files:
            raise ValueError('Reader pictures do not match step list')
    elif not args.only:
        (out / 'model.json').write_text(json.dumps(doc, indent=1, ensure_ascii=False)+'\n', encoding='utf8')
    if args.routine_inputs:
        routine_inputs(out, plan, parts, doc)
    if args.images or args.only:
        for target in (['cover', f'1-{len(doc["steps"])}'] if args.images else [args.only]):
            subprocess.run([sys.executable, str(HERE / 'illustrate.py'), str(out), target], check=True)
    print(f'Gyro Boy: {len(frames)} steps, {len(parts)} parts and 7 cables, '
          f'then {len(doc["steps"])-len(frames)} steps to change the batteries')


if __name__ == '__main__':
    main()
