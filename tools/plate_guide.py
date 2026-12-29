"""Build four illustrated editions and packing lists from the reader's numbered plates.

After redrawing the chosen model, run python tools/plate_guide.py ROBOT [--check].
Requires PyYAML, Pillow, DejaVu Sans and the prepared LDraw library.
"""
import argparse
from collections import Counter
from functools import cache
import json
from zipfile import ZipFile

import yaml

from rover_guide import GUIDES, ROOT, LESSONS, NAMES, FILES, TITLE, OVERVIEW, box, publish
from rover_parts import CABLES, describe, used_parts
from count_guide import norm, D
from cad.step_plan import load

TRACK = 'track3r'
FLIPPER = 'flipper-sumo'


def read(path):
    return yaml.load(path.read_text(encoding='utf8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))


def totals(rows):
    result = Counter()
    for row in rows:
        for entry in row.get('tray', '').split():
            part, _, amount = entry.partition(':')
            result[part.split('-')[0]] += int(amount or '1')
    return result


def compare(folder, choice, rows):
    plan, lines, steps = load(folder, choice) if choice else load(folder)
    for step, row in zip(steps, rows, strict=True):
        refs = [lines[ref].split()[-1] for ref in step.step['refs']]
        parts = Counter(filter(None, map(norm, refs)))
        track = Counter(ref for ref in refs if ref.startswith('53992k'))
        if track:
            if track != {'53992k01.dat': 24, '53992k02.dat': 12}:
                raise ValueError(f'Incomplete tread at {row["plate"]}')
            parts['53992'] += 1
        parts.update(step.step.get('cables', {}))
        tray = Counter()
        for key, count in totals([row]).items():
            tray[key if key in CABLES else norm(key)] += count
        if tray != parts:
            raise ValueError((row['plate'], parts, tray))
    stock = Counter(D['sets']['31313'])
    for lead, number in zip(('11145', '11146', '11147'), (4, 2, 1)):
        stock[lead] = number
    kit = Counter()
    for key, n in totals(rows).items():
        kit[key if key in CABLES else norm(key)] += n
    if kit - stock:
        raise ValueError(f'Check 31313 supply for {choice}: {kit - stock}')


def packing_list(key, name, columns):
    lines = ['# ' + name + ' · 31313', '',
             'Count a motor or sensor once, including its moving parts. Match shape and length first. Colours may vary.', '']
    lines += ['Use the EV3 rechargeable battery (95656) from Core Set 45544, or the AA lid (99143) supplied with 31313 and six AA batteries. These power choices are separate from the build totals.', '']
    if key == TRACK:
        lines.extend(['Choose one complete build. All five builds include the chassis and two continuous rubber tracks. '
                      'Add the last column only for Mission 5 with the spinner. '
                      'The Mission 5 column includes the infrared remote. It stays off the robot.', ''])

    lines += ['For remote control use one infrared remote (72156), also called the beacon, from the set and two AAA batteries.', '',
              '| Design | Part | ' + ' | '.join(columns) + ' |', '|---|---|' + '---:|' * len(columns)]
    with ZipFile(used_parts()) as library:
        def part_name(part):
            if part == '53992':
                return 'Continuous rubber track'
            return describe(library, part)
        parts = set().union(*columns.values())
        for part in sorted(parts, key=lambda p: (p in CABLES, part_name(p), p)):
            cells = ' | '.join(str(c[part] or '–') for c in columns.values())
            lines.append(f'| {part} | {part_name(part)} | {cells} |')
    for name, leads in [('Pieces', False), ('Cables', True)]:
        values = [sum(n for p, n in c.items() if (p in CABLES) == leads) for c in columns.values()]
        lines.append('| | **' + name + '** | ' + ' | '.join(map(str, values)) + ' |')
    lines += ['', 'See [source and instructions](README.md) and [LDraw credits](../../ldraw/AUTHORS.md).', '',
              f'Regenerate with `python tools/plate_guide.py {key}`. Add `--check` to verify the list, plates and trays.', '']
    return '\n'.join(lines)


def build(key, check):
    robot = ROOT/'robots'/key
    model = ROOT/'cad/lessons/geometry/models'/key
    profile = read(robot/'profile.json')
    record = read(robot/'robot.json')
    lengths = read(GUIDES/'lengths.json')
    lessons = read(LESSONS/('track3r.yml' if key == TRACK else 'ev3lessons.yml'))
    variants = read(LESSONS/'variants.yml')
    labels = read(GUIDES/'labels.yml')
    needs = read(LESSONS/'needs.yml')
    columns, extras, trays = {}, {}, {}
    versions = record['api']
    url = profile['url']
    credit = ('LEGO design, Philippe Hurbain model (CC BY 2.0). Redrawn by Brick Studio. CC BY-SA 4.0'
              if key == TRACK else 'David Luders, EV3Lessons.com. Redrawn by Brick Studio. CC BY-NC-SA 4.0')

    @cache
    def tray_box(tray):
        return box(key, tray, lengths, url, credit=credit)

    def filename(version, j):
        return FILES[j].replace('GUIDE', 'GUIDE' + version[len(key):])

    for version in versions:
        course = lessons[version]
        choice = version.removeprefix(key + '-') if version != key else 'base'
        steps = [step for chapter in course['chapters'] for step in chapter['steps']]
        compare(model, choice if key == TRACK else None, steps)
        optional = [s for chapter in course['chapters'] if 'mission 5' in chapter['title'][0].lower()
                    for s in chapter['steps']] if choice == 'spinner' else []
        columns[choice.title() if key == TRACK else 'Build'] = totals(step for step in steps if step not in optional)
        if optional:
            extras['Mission 5'] = totals(optional)
        books = []
        for j in range(4):
            links = ' · '.join(f'[{name}]({filename(version, l)})' for l, name in enumerate(NAMES))
            title = record['name']
            if key == TRACK:
                title += ' · ' + variants[version]['name'][j]
            license_name = 'CC BY-SA 4.0' if key == TRACK else 'CC BY-NC-SA 4.0'
            lines = [f'# {title}', '', links, '']
            if key == TRACK:
                lines.extend([' · '.join(f'[{variants[v]["name"][j]}]({filename(v, j)})' for v in versions), '',
                              variants[version]['about'][j], ''])
            else:
                projects = read(LESSONS/'projects.yml')['robots']
                summary, = [row['summary'] for row in projects if key in row['models']]
                lines += [summary[j], '']
            cover = LESSONS/('cad-tracked/' + course['cover'] if 'cover' in course else 'cad-covers/' + version)
            cover = cover.with_name(cover.name + '.png')
            if not cover.is_file():
                raise FileNotFoundError(cover)
            lines += ['## 0 · ' + OVERVIEW[j], '', f'![{title}](../../{cover.relative_to(ROOT)})', '']
            lines += [course['credit'][j], '', f'[{profile["author"]}]({url}) · [{license_name}]({course["license"]}) · '
                      '[LDraw.org](../../ldraw/AUTHORS.md)', '',
                      '**[31313 · ' + ['Parts', 'Deler', 'Детали', 'Teile'][j] + '](PARTS.md)**', '']
            if key == TRACK:
                lines += ['[Philippe Hurbain · TRACK3R](https://library.ldraw.org/omr/sets/1018) · '
                          '[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) · '
                          '[CREDITS.md](../../cad/lessons/geometry/models/track3r/CREDITS.md)', '']
            for group in needs.get(version, needs[key]).values():
                lines += [part[j] for part in group] + ['']
            n = 1
            for chapter in course['chapters']:
                lines.append(f'- [{n} · {chapter["title"][j]}](#{TITLE[j].lower()}-{n})')
                n += len(chapter['steps'])
            books.append(lines + [''])
        n = 0
        for chapter in course['chapters']:
            for j, lines in enumerate(books):
                lines += ['## ' + chapter['title'][j], '']
            for row in chapter['steps']:
                n += 1
                plate = row['plate']
                path = LESSONS/'cad-tracked'/(plate+'.png')
                if not path.is_file():
                    raise FileNotFoundError(path)
                tray = row.get('tray')
                if tray:
                    data, alt, width = tray_box(tray)
                    file = robot/'trays'/(plate+'.png')
                    if trays.setdefault(file, tray) != tray:
                        raise ValueError(f'Conflicting trays at {plate}')
                    publish(file, data, check)
                for j, lines in enumerate(books):
                    title = f'{TITLE[j]} {n}'
                    lines += ['### ' + title, '']
                    if tray:
                        lines += [f'<img src="trays/{file.name}" alt="{alt}" width="{width}">', '']
                    hints = ' '.join(labels[k][j] for k in row.get('hint','added').split())
                    if hints:
                        lines += [f'*{hints}*', '']
                    lines += [f'{i}. {text}' for i, text in enumerate(row['text'][j].splitlines(), 1)]
                    lines += ['', f'![{title}](../../{path.relative_to(ROOT)})', '']
        for j, lines in enumerate(books):
            publish(robot/filename(version, j), '\n'.join(lines), check)
    if stale := set((robot/'trays').glob('*.png')) - trays.keys():
        raise ValueError(f'Obsolete trays: {stale}')
    publish(robot/'PARTS.md', packing_list(key, record['name'], columns | extras), check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('robot', choices=[TRACK, FLIPPER])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    build(args.robot, args.check)
