"""Rebuild or check the legacy SamBot guide and only its block in the site reader."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
import subprocess
import sys

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LESSONS = ROOT / 'studio/guides/lessons'
CREDIT = [
    'Design by Anderson Harayashiki Moreira · © 2020 EV3Lessons.com · Revised EV3 mount and wiring · Redrawn by Brick Studio with parts from LDraw.org (CC BY 2.0 and 4.0) · CC BY-NC-SA 4.0',
    'Design av Anderson Harayashiki Moreira · © 2020 EV3Lessons.com · Endret EV3-feste og kabling · Tegnet på nytt av Brick Studio med deler fra LDraw.org (CC BY 2.0 og 4.0) · CC BY-NC-SA 4.0',
    'Модель Андерсона Хараяшики Морейры · © 2020 EV3Lessons.com · Изменены крепление EV3 и проводка · Перерисовано Brick Studio с деталями LDraw.org (CC BY 2.0 и 4.0) · CC BY-NC-SA 4.0',
    'Entwurf von Anderson Harayashiki Moreira · © 2020 EV3Lessons.com · Geänderte EV3-Halterung und Verkabelung · Neu gezeichnet von Brick Studio mit Teilen von LDraw.org (CC BY 2.0 und 4.0) · CC BY-NC-SA 4.0'
]


def references(check):
    """Run the grouped writer with its old page layout, then link the current page files."""
    sys.path.insert(0, str(HERE.parent))
    import guides
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / 'cad/geometry/models/sambot'
        folder.mkdir(parents=True)
        for name in ('model.ldr', 'steps.json'):
            shutil.copyfile(HERE/name, folder/name)
        shutil.copytree(LESSONS/'ev3lessons/sambot', root/'lessons/ev3lessons/sambot')
        original = guides.HERE
        try:
            guides.HERE = folder.parent
            doc, jobs = guides.document('sambot')
        finally:
            guides.HERE = original
    doc = doc.replace('../../../../lessons/ev3lessons/', '../../../../../studio/guides/lessons/ev3lessons/')
    doc = ("# SamBot\n\n[Build in 71 illustrated steps · EN / NB / RU / DE](STEPS.md)\n\n"
           "The groups below link the drawings to the designer’s pages. Follow the short steps above for assembly and battery access.\n\n" + doc)
    path = HERE/'BUILD.md'
    if not check:
        path.write_text(doc, encoding='utf8')
    if path.read_text(encoding='utf8') != doc:
        raise ValueError('Refresh the grouped SamBot guide')
    if not (HERE/'CREDITS.md').is_file():
        raise ValueError('Missing credit')
    for name, *_ in jobs:
        with Image.open(HERE.parent/name) as im:
            if im.info['License'] != guides.LICENCE or not im.info['Source'].endswith('/SamBot.pdf'):
                raise ValueError(f'Missing image credit on {name}')
            im.verify()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--routine', type=Path, help='scratch folder for reader.json and stepwise model.ldr')
    args = cli.parse_args()
    references(args.check)
    book = json.loads((HERE/'plan.json').read_text(encoding='utf8'))
    if not args.check:
        subprocess.run([sys.executable, str(HERE.parent/'buildsteps.py'), 'sambot'], check=True)
        md = HERE/'STEPS.md'
        text = md.read_text(encoding='utf8').replace('](steps/sambot-step-',
            '](../../../../../studio/guides/lessons/cad-tracked/sambot-step-')
        md.write_text(text, encoding='utf8')
    path = LESSONS / 'ev3lessons.yml'
    source = path.read_text(encoding='utf8')
    start = source.index('\nsambot:\n') + len('\nsambot:\n')
    end = start + re.search(r'(?m)^\S', source[start:]).start()
    block = (HERE/'public.yml').read_text(encoding='utf8')
    header = ('  credit: ' + json.dumps(CREDIT, ensure_ascii=False) + '\n'
              '  license: https://creativecommons.org/licenses/by-nc-sa/4.0/\n  pages: 51\n')
    updated = source[:start] + header + block.rstrip() + '\n\n' + source[end:]
    if args.check and updated != source:
        raise ValueError('SamBot reader needs refreshing')
    if updated != source:
        path.write_text(updated, encoding='utf8')
    chapters = yaml.safe_load(block)['chapters']
    reader = [s for c in chapters for s in c['steps']]
    inventory = [line.split() for line in (HERE/'model.ldr').read_text().splitlines() if line.startswith('1 ')]
    ids = book['stepIds']
    tags = [int(line.split()[-1]) for line in (HERE/'model.ldr').read_text().splitlines()
            if line.startswith('0 !BRICKSTUDIO ID ')]
    if len(set(ids)) != len(ids) or len(ids) != len(reader) or tags != list(range(1,len(inventory)+1)):
        raise ValueError('Check step and placement identities against the original order')
    used, report = [], []
    for n, (step, shown) in enumerate(zip(book['steps'], reader, strict=True), 1):
        tray = Counter(step.get('cables', {}))
        bill = Counter({k+'-0': v for k,v in tray.items()})
        for i in step['refs']:
            row = inventory[i-1]
            used.append(i)
            bill[Path(row[14]).stem+'-'+row[1]] += 1
        listed = {k: int(v) for k,v in (p.split(':') for p in shown.get('tray', '').split())}
        if bill != listed or shown['text'] != ['\n'.join(t) for t in step['text']]:
            raise ValueError(f'Check step {n}')
        picture = LESSONS/'cad-tracked'/(shown['plate']+'.png')
        if args.check:
            with Image.open(picture) as im:
                if not im.info['Source'].endswith('/SamBot.pdf'):
                    raise ValueError(f'Picture credit at step {n}')
                im.verify()
        report.append(dict(id=ids[n-1], text=step['text'], parts=listed, pictures=[str(picture)]))
    if sorted(used) != list(range(1,141)) or chapters[-1]['title'][0] != 'Change the batteries':
        raise ValueError('Check the service chapter or the inventory')
    if args.routine:
        folder = args.routine.resolve()
        if folder == HERE:
            raise ValueError('Use a scratch folder for the reader copy')
        folder.mkdir(parents=True, exist_ok=True)
        (folder/'reader.json').write_text(json.dumps(dict(steps=report)), encoding='utf8')
        # Keep the booklet's empty steps, including when an existing unit joins.
        lines = (HERE/'model.ldr').read_text().splitlines()[:7]
        for n, step in enumerate(book['steps'], 1):
            if n > 1:
                lines.append('0 STEP')
            lines.extend(' '.join(inventory[i-1]) for i in step['refs'])
        (folder/'model.ldr').write_text('\n'.join(lines)+'\n', encoding='utf8')
    print('SamBot', len(reader), 'captions in four languages, all trays and placements')


if __name__ == '__main__':
    main()
