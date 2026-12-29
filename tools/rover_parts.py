"""Generate packing lists and compare each physical part with the matching guide tray.

Run python tools/rover_parts.py ROBOT [--check] from the repository root.
For a source comparison, also pass --original PATH.lxf. Requires PyYAML.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/routine-check')]
from cad.step_plan import load
from count_guide import norm, short
from ldraw.library import used_parts

GUIDES = ROOT / 'studio/guides'
# Original LDD assemblies already include their captive hubs and buttons.
ORIGINALS = {
    'enterprise': ('ab0214eb6ac32cc4d64e0ab34d467e27dbddf71d6842347b60d4c60cd060fc0f', {}),
    'discovery': ('4d1126bc182790eb426ed2b62e5dee7e0b3f336173228f0f0cbf8f4071b40eef', {}),
    'endeavour': ('33e96c36badee57228b3426b07c887f081f44f866e5be3ee7975b9a87c35321f', {'99948': 1}),
    'droidbot-2': ('02390cb4fe791bc1c9b69282504f589c57889f14a374c095314d746bb47c5565', {'2780': 1}),
}
CABLES = {'11145': 25, '11146': 35, '11147': 50}
UNITS = {'99535c01': '99455', '99550c01': '95658', '99385c01': '95648'}
CAPTIVE = {'99543', '99617c01', '99386'}


def trays(key):
    if key in ('discovery', 'enterprise'):
        return json.loads((GUIDES / 'cad/step-parts.json').read_text())[key]
    lesson = yaml.load((GUIDES / 'lessons/ev3lessons.yml').read_text(encoding='utf8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))[key]
    return [step.get('tray', '') for chapter in lesson['chapters'] for step in chapter['steps']]


def physical(items):
    return Counter(norm(item) for item in items if item not in CABLES)


def check_original(key, source, counted):
    digest, additions = ORIGINALS[key]
    if sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError('Use the credited LXF revision')
    with ZipFile(source) as archive:
        model = ElementTree.fromstring(archive.read('IMAGE100.LXFML'))
    original = Counter(norm(b.attrib['designID']) for b in model.iter('Brick'))
    expected = original + Counter(additions)
    if key == 'enterprise':
        # Lock the optional gyro to a keyed axle instead of a friction hinge.
        expected -= Counter({'32034': 2, '43093': 2, '6558': 1})
        expected += Counter({'32039': 2, '6587': 2, '4519': 1, '32523': 1})
    if counted != expected:
        raise ValueError(f'CAD vs original with adaptations: extra {counted-expected}, missing {expected-counted}')


def count(key, plan, rows):
    groups = defaultdict(Counter)
    for number, (step, tray) in enumerate(zip(plan['steps'], trays(key), strict=True), 1):
        pieces, shown = Counter(), Counter()
        for ref in step['refs']:
            item = Path(rows[ref].split()[-1]).stem
            if item not in CAPTIVE:
                pieces[UNITS.get(item, item)] += 1
        for entry in tray.split():
            part, _, qty = entry.partition(':')
            item = re.split('[-_]', part)[0]
            if key in ('discovery', 'enterprise'):
                item = item.rstrip('gwrd')
            if item in CABLES:
                pieces[item] += int(qty or 1)
            else:
                shown[norm(item)] += int(qty or 1)
        actual = physical(pieces.elements())
        if shown != actual:
            raise ValueError(f"{key} step {number} ({step['id']}): extra {shown-actual}, missing {actual-shown}")
        if step['id'] in plan.get('service', {}):
            if pieces or tray:
                raise ValueError('Battery replacement must reuse the assembled parts')
            continue
        group = plan['printedStep'][step['id']] if key in ('discovery', 'enterprise') else 0
        groups[group].update(pieces)
    return groups


def describe(library, item):
    if item in CABLES:
        return f'EV3 cable, {CABLES[item]} cm'
    # Some official design numbers are LDraw redirects. Keep the tray number
    # and follow the redirect only for the part description.
    visited = set()
    while item not in visited:
        visited.add(item)
        line = library.read('ldraw/parts/' + item + '.dat').splitlines()[0].decode('utf8')
        name = ' '.join(line[2:].lstrip('=~').removeprefix('Technic ').split())
        if not name.startswith('Moved to '):
            return name
        item = name.split()[2].removesuffix('.dat')
    raise ValueError(f'Circular LDraw redirect for {item}')


def document(key, original):
    folder = ROOT / 'robots' / key
    record = json.loads((folder / 'robot.json').read_text())
    source = ROOT / record['model']
    book, parts, _ = load(source.parent)
    if book['source'] != source.name:
        raise ValueError('The permanent record must point at the assembly used by the plan')
    groups = count(key, book, parts)
    full = sum(groups.values(), Counter())
    solids = physical(full.elements())
    if key in ('discovery', 'enterprise'):
        # The two alternative devices on input 1 share a lead.
        routes = {name: route for name, route in book['routes'].items() if name != 'start'}
        if routes['touch']['cm'] != routes['left']['cm']:
            raise ValueError('Check the alternative leads on input 1')
        wiring = {
            'discovery': {13: ['B', 'C'], 14: ['A'], 15: ['touch'], 16: ['gyro'],
                          17: ['range'], 18: ['right'], 19: ['left']},
            'enterprise': {18: ['B', 'C'], 19: ['touch'], 20: ['range'], 21: ['right'],
                           22: ['gyro'], 23: ['A'], 24: ['left']},
        }[key]
        for number, names in wiring.items():
            cables = Counter(cm for item, cm in CABLES.items() for _ in range(groups[number][item]))
            if cables != Counter(routes[name]['cm'] for name in names):
                raise ValueError(f'Check cable trays for {names}')
    elif {cm: full[item] for item, cm in CABLES.items()} != {25: 4, 35: 2, 50: 1}:
        raise ValueError('Check the seven EV3 leads against the 45544 assortment')
    if original:
        check_original(key, original, solids)
    home = key == 'enterprise'
    missing = short(solids, [('31313' if home else '45544', 1)])
    extras = {'95650': 1, '99380': 1} if home else {'95650': 1}
    if missing != ({} if key == 'endeavour' else extras):
        raise ValueError(f'Recheck the kit note for {key}: {missing}')
    text = [f"# {record['name']} · parts list", '',
            'Count a motor or touch sensor once, including its moving parts. Match shapes and lengths first. Colours may vary.', '']
    if home:
        text += ['Use the EV3 rechargeable battery (95656) from Core Set 45544, or the AA lid (99143) supplied with 31313 and six AA batteries. These power choices are separate from the build totals.', '']
        base = sum((groups[n] for n in range(1, 19)), Counter())
        columns = {'Base': base, 'Range': base + groups[20], 'Dual': base + groups[21] + groups[24],
                   'Tool': groups[23], 'Touch': groups[19], 'Gyro': groups[22],
                   'Range unit': groups[20], 'Right colour': groups[21], 'Left colour': groups[24]}
        text.extend(['Choose **one** of the first three columns. Each includes the drive base. Add only the attachments you have not counted already.', '',
                     'One Home Set 31313 supplies Base or Range. For Dual, add one colour sensor (95650) from a Core Set 45544 or another 31313. The optional gyro (99380) comes from 45544. The left colour sensor and touch sensor share port 1 and a 25 cm cable. Connect only one at a time.', '',
                     'The base uses 84 pieces through printed step 17, including two small L-beams and their four pins. The cover notes give 82. The original uses 117 pieces with all attachments. The new gyro mount adds one piece for a total of 118.', ''])
    elif key == 'discovery':
        base = sum((groups[n] for n in range(1, 14)), Counter())
        columns = {'Base': base, 'Range': base + groups[17], 'Dual': base + groups[18] + groups[19],
                   'Tool': groups[14], 'Touch': groups[15], 'Gyro': groups[16],
                   'Range unit': groups[17], 'Right colour': groups[18], 'Left colour': groups[19]}
        text.extend(['Choose **one** of the first three columns. Each includes the drive base. The remaining columns list individual attachments. Add only those you have not already counted.', '',
                     'One 45544 covers Base or Range. Dual uses one more colour sensor (95650) from another 45544 or 31313. Use the touch switch with the tool. Input 1 takes either the touch lead or the left colour lead. Reuse that cable when switching. The expansion set 45560 has no spare colour sensor.', ''])
    else:
        columns = {'Quantity': full}
        text.extend(['One 45544 covers the build.' if not missing else
                     'Add one EV3 colour sensor (95650) to a 45544. Use a loose sensor or take one from another 45544 or 31313. The touch switch stays unplugged. Both downward sensors are required.', ''])
    text += ['| Design | Part | ' + ' | '.join(columns) + ' |', '|---|---|' + '---:|' * len(columns)]
    with ZipFile(used_parts()) as library:
        for item in sorted(full, key=lambda k: (k in CABLES, describe(library, k))):
            cells = ' | '.join(str(c[item] or '–') for c in columns.values())
            text.append(f'| {item} | {describe(library, item)} | {cells} |')
    for name, cable in [('Pieces', False), ('Cables', True)]:
        counts = [sum(n for item, n in c.items() if (item in CABLES) == cable) for c in columns.values()]
        text.append('| | **' + name + '** | ' + ' | '.join(map(str, counts)) + ' |')
    if home:
        text.extend(['', 'With the medium motor, gyro and infrared sensor fitted, use one row below. '
                     'Each row includes the base and all the cables.', '',
                     '| Colour sensors | Touch | Pieces | 25 cm | 35 cm | 50 cm |',
                     '|---|---|---:|---:|---:|---:|'])
        equipped = columns['Dual'] + groups[20] + groups[22] + groups[23]
        for sensors, touch, assembly in (
            ('Right', 'Connected', equipped - groups[24] + groups[19]),
            ('Dual', 'Omitted', equipped),
            ('Dual', 'Fitted, unplugged', equipped + physical(groups[19].elements())),
        ):
            lengths = ' | '.join(str(assembly[k]) for k in CABLES)
            text.append(f'| {sensors} | {touch} | {physical(assembly.elements()).total()} | {lengths} |')
    text.extend(['', f'The complete CAD assembly contains {solids.total()} pieces before cables.', '',
                 'See the [guide and original source](README.md), [LDraw credits](../../ldraw/AUTHORS.md) and [drawing terms](../../DRAWINGS.md).', '',
                 f'Regenerate with `python tools/rover_parts.py {key}`. Add `--check` to verify the list and trays.', ''])
    return folder / 'PARTS.md', '\n'.join(text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('robot', choices=ORIGINALS)
    parser.add_argument('--original', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path, content = document(args.robot, args.original)
    if args.check:
        if path.read_text(encoding='utf8') != content:
            raise SystemExit(f'Regenerate {path}')
    else:
        path.write_text(content, encoding='utf8')
    print(path, 'matches CAD and step trays')
