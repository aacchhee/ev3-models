"""Discovery guide from the identified LDraw assembly and the four-language plan."""
import argparse
from collections import Counter
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p/'cad/step_plan.py').is_file())
sys.path.insert(0, str(ROOT/'cad'))
import step_plan

GUIDES = ROOT/'studio/guides'
LESSONS = GUIDES/'lessons'
LANGUAGES = ('en', 'nb', 'ru', 'de')
CABLES = {25: '11145', 35: '11146', 50: '11147'}
COLOURS = {('32526', 15): 'w', ('40490', 71): 'g', ('32140', 4): 'r',
           ('32523', 4): 'r', ('42003', 72): 'd', ('32316', 71): 'g'}
SHEETS = """::::: {#guide-discovery .course}

::: {.sheets}

- ![Discovery by Sanjay and Arvind Seshan](discovery/page-1.webp)
- ![Education set 45544 and the second colour sensor](discovery/page-2.webp)
- ![Printed steps 1–7. Motor frame and ball caster](discovery/page-3.png)
- ![Printed steps 8–12. EV3 brick and supports](discovery/page-4.png)
- ![Printed step 13. Drive wheels](discovery/page-5.png)
- ![Printed steps 14–16. Medium motor, touch sensor and gyro](discovery/page-6.png)
- ![Printed steps 17–19. Ultrasonic and colour sensors](discovery/page-7.png)
- ![Printed step 20. Top and underside views](discovery/page-8.png)

:::"""

plan, lines, frames = step_plan.load(HERE)


def pieces(step):
    """Pairs of stable placement IDs and reader tray names. The medium motor
    is a single manufactured item, with a separately posed rotor in LDraw."""
    for key in step['refs']:
        fields = lines[key].split()
        name, colour = fields[14][:-4], int(fields[1])
        if name == '99543':
            if key != 36 or 37 not in step['refs']:
                raise ValueError('Keep the rotor with the medium motor')
            continue
        if name == '99535c01':
            name = '99455'
        yield key, name + COLOURS.get((name, colour), '')


def tray(step):
    counts = Counter(name for _, name in pieces(step))
    for k in plan['trays'].get(step['id'], []):
        counts[CABLES[plan['routes'][k]['cm']]] += 1
    return ' '.join(name + (f':{n}' if n > 1 else '') for name, n in counts.items())


def plate_index():
    ids, details = [], {}
    for n, frame in enumerate(frames, 1):
        step = frame.step
        key = step['id']
        ids.append(' '.join(str(j if j != 156 else 0) for j, _ in pieces(step)))
        views = []
        if key in plan['comparisons']:
            views.append('complete')
        if key in plan['otherEyes']:
            views.append('reverse')
        if key in plan['details']:
            views.append(plan['details'][key]['kind'])
        if views:
            details[str(n)] = [key, *views]
    return dict(ids=ids, details=details)


def localized(strings, sep):
    return sep.join(f'[{text}]{{lang="{lang}"}}' for lang, text in zip(LANGUAGES, strings, strict=True))


def guide():
    items = [SHEETS]
    for n, frame in enumerate(frames, 1):
        step = frame.step
        key = step['id']
        printed = plan['printedStep'][key]
        page = next(i for i, last in enumerate((7, 12, 13, 16, 19, 20), 3) if printed <= last) if printed else 0
        if chapter := plan['chapters'].get(key):
            if n>1:
                items.append('::::')
            tab = chapter.get('tab', 'Batteries')
            attr = f'data-tab="{tab}"' if 'tab' in chapter else 'data-service="yes"'
            items.append(f':::: {{.chapter {attr}}}')
            title = localized(chapter['title'], ' ')
            items.append(f'## {title} {{#discovery-{tab.lower()}}}')
        captions = localized(('<br>'.join(actions) for actions in step['text']), '\n')
        items.append(f'[{captions}]{{.step data-step="{n}" data-page="{page}"}}')
    return '\n\n'.join([*items, '::::', ':::::']) + '\n'


def indexed(path, value, indent=None):
    """Replace only the Discovery entry. Retain other models' formatting."""
    text = path.read_text(encoding='utf-8')
    start = re.search(r'"discovery"\s*:\s*',text).end()
    _, end = json.JSONDecoder().raw_decode(text, start)
    body = json.dumps(value, indent=indent, separators=(',', ': ' if indent else ':'))
    return text[:start]+body.replace('\n','\n ')+text[end:]


def reader_files():
    cad = GUIDES/'cad'
    return {
        LESSONS/'_discovery.qmd': guide(),
        cad/'plates.json': indexed(cad/'plates.json',plate_index(),1),
        cad/'step-parts.json': indexed(cad/'step-parts.json',[tray(f.step) for f in frames]),
    }


def expected():
    names = set()
    details = plate_index()['details']
    for n, f in enumerate(frames, 1):
        names.add(f'discovery-{n}.png')
        for j in range(1,len(details.get(str(n),()))):
            names.add(f'discovery-{n}-d{j}.png')
    return names


def verify():
    for file, text in reader_files().items():
        if file.read_text(encoding='utf-8') != text:
            raise ValueError(f'Stale file {file}')
    for name in plan['portraits']:
        if not (LESSONS/'cad-covers'/(name+'.png')).is_file():
            raise ValueError(f'Missing cover for {name}')
    files = {p.name for p in (LESSONS/'cad').glob('discovery-*.png')}
    if files != expected():
        raise ValueError(f'Stale Discovery plate set {sorted(files ^ expected())}')
    for f in frames:
        for item in tray(f.step).split():
            file = LESSONS/'cad'/(item.split(':')[0]+'.png')
            if not file.is_file():
                raise ValueError(f'Missing tray image {file}')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, default=LESSONS, help='Directory containing cad and cad-covers')
    cli.add_argument('--step', action='append', default=[], help='Render just this stable step ID, or cover')
    cli.add_argument('--reader-only', action='store_true', help='Only update captions and reader indexes')
    cli.add_argument('--check', action='store_true', help='Check reader and file lists without writing')
    cli.add_argument('--visibility', action='store_true', help='Check sockets and connecting pin ends')
    args = cli.parse_args()
    if args.check:
        verify()
        print(f'{len(frames)} steps and {len(expected())} plates match the plan')
    if args.visibility:
        import pictures
        pictures.check()
    if args.check or args.visibility:
        return
    keys = {f.step['id']:n for n, f in enumerate(frames, 1)}
    if extra := set(args.step)-keys.keys()-{'cover'}:
        cli.error(f'unknown steps {extra}')
    if not args.step:
        for file, text in reader_files().items():
            dest = args.output/file.name if file.parent==LESSONS else args.output.parent/'cad'/file.name
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_text(text, encoding='utf-8')
    directory = args.output/'cad'
    if not args.step:
        from labels import save
        from PIL import Image
        for name in CABLES.values():
            with Image.open(GUIDES/'own/parts'/f'{name}-0.webp') as source:
                save(source.convert('RGB'), directory/f'{name}.png')
    if args.reader_only:
        return
    import painting
    if not args.step:
        keep = expected()
        for file in directory.glob('discovery-*.png'):
            if file.name not in keep and re.fullmatch(r'discovery-\d+(-d\d+)?\.png', file.name):
                file.unlink()
    if not args.step or 'cover' in args.step:
        painting.cover(args.output/'cad-covers')
    for key,n in keys.items():
        if not args.step or key in args.step:
            painting.render(n, directory)


if __name__ == '__main__':
    main()
