"""Enterprise guide from the identified LDraw assembly and the four-language plan."""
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
SHEETS = """::::: {#guide-enterprise .course}

::: {.sheets}

- ![Enterprise by Sanjay and Arvind Seshan](enterprise/page-1.webp)
- ![Home set 31313 and optional modules](enterprise/page-2.webp)
- ![Steps 1–6. Motors, frame and EV3 brick](enterprise/page-3.png)
- ![Steps 7–11. Rear supports and small wheels](enterprise/page-4.png)
- ![Steps 12–15. Axles and drive wheels](enterprise/page-5.png)
- ![Steps 16–17 and rear view of the base](enterprise/page-6.png)
- ![Steps 19–22. Touch, infrared, colour and gyro sensors](enterprise/page-7.png)
- ![Steps 23–24. Medium motor and a second colour sensor](enterprise/page-8.png)

:::"""

plan, lines, frames = step_plan.load(HERE)


def pieces(step):
    for key in step['refs']:
        yield key, lines[key].split()[-1][:-4]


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
        ids.append(' '.join(str(j) for j, _ in pieces(step)))
        views = []
        if key in plan['local']:
            views.append('mount')
            if 'rear' in plan['local'][key]:
                views.append('alignment')
        if key in plan['plugs']:
            # One strip for all plugs, or a picture of its own for each close-up.
            views += ['connectors'] * plan['separate'].get(key, 1)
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
        # Service has no corresponding instruction in the original PDF.
        page = 0 if printed is None else next(
            i for i, last in enumerate((6, 11, 15, 18, 22, 24), 3) if printed <= last)
        if chapter := plan['chapters'].get(key):
            if n>1:
                items.append('::::')
            tab = chapter['tab']
            # The reader shows the heading of this section and gives its steps their own count.
            mark = 'data-service="yes"' if key in plan['service'] else f'data-tab="{tab}"'
            items.append(f':::: {{.chapter {mark}}}')
            title = localized(chapter['title'], ' ')
            items.append(f'## {title} {{#enterprise-{tab.lower()}}}')
        captions = localized(('<br>'.join(actions) for actions in step['text']), '\n')
        pages = ' '.join(map(str, plan['extraPages'].get(key, [])))
        extra = f' data-extra-pages="{pages}"' if pages else ''
        items.append(f'[{captions}]{{.step data-step="{n}" data-page="{page}"{extra}}}')
    return '\n\n'.join([*items, '::::', ':::::']) + '\n'


def indexed(path, value, indent=None):
    """Replace only the Enterprise entry. Retain other models' formatting."""
    text = path.read_text(encoding='utf-8')
    start = re.search(r'"enterprise"\s*:\s*',text).end()
    _, end = json.JSONDecoder().raw_decode(text, start)
    body = json.dumps(value, indent=indent, separators=(',', ': ' if indent else ':'))
    return text[:start]+body.replace('\n','\n ')+text[end:]


def reader_files():
    cad = GUIDES/'cad'
    return {
        LESSONS/'_enterprise.qmd': guide(),
        cad/'plates.json': indexed(cad/'plates.json',plate_index(),1),
        cad/'step-parts.json': indexed(cad/'step-parts.json',[tray(f.step) for f in frames]),
    }


def expected():
    names = set()
    details = plate_index()['details']
    for n, f in enumerate(frames, 1):
        names.add(f'enterprise-{n}.png')
        for j in range(1,len(details.get(str(n),()))):
            names.add(f'enterprise-{n}-d{j}.png')
    return names


def verify():
    for file, text in reader_files().items():
        if file.read_text(encoding='utf-8') != text:
            raise ValueError(f'Stale file {file}')
    for name in plan['portraits']:
        if not (LESSONS/'cad-covers'/(name+'.png')).is_file():
            raise ValueError(f'Missing wired cover for {name}')
    files = {p.name for p in (LESSONS/'cad').glob('enterprise-*.png')}
    if files != expected():
        raise ValueError(f'Stale Enterprise plate set {sorted(files ^ expected())}')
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
    if args.reader_only:
        return
    import painting
    if not args.step or 'gyro-pins' in args.step:
        painting.gyro_trays(directory)
    if not args.step:
        keep = expected()
        for file in directory.glob('enterprise-*.png'):
            if file.name not in keep and re.fullmatch(r'enterprise-\d+(-d\d+)?\.png', file.name):
                file.unlink()
    if not args.step or 'cover' in args.step:
        painting.cover(args.output/'cad-covers')
    for key,n in keys.items():
        if not args.step or key in args.step:
            painting.render(n, directory)


if __name__ == '__main__':
    main()
