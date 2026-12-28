"""Generate the browsable H25 guide and picking list from the same plan as the reader."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import os
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / 'cad'), str(ROOT / 'tools/routine-check')]
import count_guide
import step_plan

SURVEY = ('https://assets.education.lego.com/v3/assets/blt293eea581807678a/'
          'bltd9e811d9ff83b385/5f8801d5887a311d8fa19812/45544_element_survey.pdf')
PICTURES = Path(os.path.relpath(ROOT / 'studio/guides/lessons/cad-tracked', HERE)).as_posix()
LANG = ('EN', 'NB', 'RU', 'DE')
LEADS = {
    'C': (25, 'Swivel · Sving · Поворот · Schwenken'),
    '1': (25, 'Touch · Trykk · Касание · Berührung'),
    'A': (50, 'Gripper · Klo · Захват · Greifer'),
    'B': (35, 'Lift · Løft · Подъём · Hub'),
    '3': (35, 'Colour · Farge · Цвет · Farbe'),
}
START = (
    'Use one 45544 set. Leave the EV3 off. Keep fingers away from the gears, gripper and joints. An adult prepares a stable padded stand about 157 mm high with a narrow top (about 12 × 12 mm) and a soft 16 mm spacer, sets them in place in step 118 and leads steps 183–192 and 194–196. A helper holds the gripper motor in steps 160–169, removes the stand in step 183 and changes the batteries in steps 194–196.',
    'Bruk ett 45544-sett. La EV3 være avslått. Hold fingrene unna tannhjul, klo og ledd. En voksen lager en stødig, polstret støtte, ca. 157 mm høy med smal topp (ca. 12 × 12 mm), og et mykt mellomlegg på 16 mm, setter dem på plass i trinn 118 og leder trinn 183–192 og 194–196. En hjelper holder klomotoren i trinn 160–169, fjerner støtten i trinn 183 og bytter batteriene i trinn 194–196.',
    'Возьмите один набор 45544. Оставьте EV3 выключенным. Держите пальцы подальше от шестерён, захвата и шарниров. Взрослый готовит устойчивую подставку высотой около 157 мм с мягким узким верхом (около 12 × 12 мм) и мягкую прокладку толщиной 16 мм, ставит их на шаге 118 и руководит шагами 183–192 и 194–196. Помощник держит мотор захвата на шагах 160–169, убирает подставку на шаге 183 и меняет батарейки на шагах 194–196.',
    'Nimm ein Set 45544. Lass den EV3 ausgeschaltet. Halte die Finger von Zahnrädern, Greifer und Gelenken fern. Ein Erwachsener bereitet eine stabile, gepolsterte Stütze, etwa 157 mm hoch mit schmaler Oberseite (etwa 12 × 12 mm), und eine weiche, 16 mm dicke Einlage vor, setzt beide in Schritt 118 ein und leitet die Schritte 183–192 und 194–196. Ein Helfer hält den Greifermotor in den Schritten 160–169, entfernt die Stütze in Schritt 183 und wechselt die Batterien in den Schritten 194–196.',
)
ADAPTATION = (
    'From here on, the LEGO pages are for comparison only. Brick Studio added the six-piece reflector and the empty-gripper exercise.',
    'Herfra er LEGO-sidene bare til sammenligning. Brick Studio har lagt til reflektoren i seks deler og øvelsen med tom klo.',
    'Дальше страницы LEGO приведены только для сравнения. Brick Studio добавила отражатель из шести деталей и упражнение с пустым захватом.',
    'Ab hier dienen die LEGO-Seiten nur zum Vergleich. Brick Studio hat den sechsteiligen Reflektor und die Übung mit leerem Greifer ergänzt.',
)


def build_steps(plan):
    """The section on changing the batteries follows the build and is not counted in it."""
    return sum('optional' not in step for step in plan['steps'])


def tray(step, parts):
    result = Counter()
    for key in step['refs']:
        fields = parts[key].split()
        design = fields[-1][:-4]
        if design == '99617c01':
            continue  # captive hub, already in the complete motor
        if design == '99550c01':
            design = '95658'
        result[design, int(fields[1])] += 1
    return result


def inventory(counts, leads):
    stock = dict(count_guide.D['sets']['45544'])
    stock[count_guide.norm('99773')] = 4  # Element 6009019, survey page 3
    demand = Counter()
    for (design, _), quantity in counts.items():
        demand[count_guide.norm(design)] += quantity
    if demand - Counter(stock):
        raise ValueError(f'Missing from 45544: {demand - Counter(stock)}')
    total = sum(demand.values())
    if set(LEADS) != set(leads):
        raise ValueError('Check the five connections')
    yield f'## 45544 · {total} + {len(leads)} = {total + len(leads)}'
    yield ''
    yield f'[LEGO 45544](<{SURVEY}>) · [LDraw](model.ldr) · [Plan](plan.json)'
    yield ''
    yield '| LDraw | Part · Del · Деталь · Teil | × | 45544 |'
    yield '|---|---|---:|---:|'
    with zipfile.ZipFile(ROOT / 'ldraw/used-parts.zip') as lib:
        for key in sorted({k for k, _ in counts}):
            name = lib.read(f'ldraw/parts/{key}.dat').decode('utf8').splitlines()[0][2:]
            name = {'32556': 'Pin 3L, smooth', '99141c01': 'EV3 brick'}.get(key, name)
            name = ' '.join(name.removeprefix('Technic ').removeprefix('Electric Mindstorms ').split())
            code = count_guide.norm(key)
            yield f'| `{key}` | {name} | {demand[code]} | {stock[code]} |'
    for length, have in [(25, 4), (35, 2), (50, 1)]:
        n = sum(size == length for size, _ in LEADS.values())
        if n > have:
            raise ValueError('Check cable lengths against the survey')
        yield f'| {length} cm | Cable · Kabel · Кабель · Kabel | {n} | {have} |'
    yield ''


def drawing(n, step):
    yield f'![H25 · {n}]({PICTURES}/robot-arm-{n:02d}.png)'
    yield ''
    for lang, actions in zip(LANG, step['text'], strict=True):
        if actions == [step['id']]:
            raise ValueError(f'Missing {lang} instructions for {step["id"]}')
        lines = '<br>'.join(f'{i}. {action}' for i, action in enumerate(actions, 1))
        yield f'**{lang}** · {lines}'
        yield ''


def guide(plan, parts):
    steps = plan['steps']
    built = build_steps(plan)
    starts = set(plan['chapters'].values())
    leads = {}
    counts = Counter()
    for n, step in enumerate(steps, 1):
        counts.update(tray(step, parts))
        for route in step.get('routes', []):
            leads.setdefault(route, n)
    yield '# Robot Arm H25'
    yield ''
    yield f'[LEGO Education]({plan["manual"]}) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [LDraw](../../../../../ldraw/AUTHORS.md)'
    yield ''
    for lang, credit, text in zip(LANG, plan['reader']['credit'], START, strict=True):
        yield f'**{lang}** · {credit} {text}'
        yield ''
    yield f'![Robot Arm H25]({PICTURES}/robot-arm-reference.png)'
    yield ''
    yield ' · '.join(f'[{n}](#step-{n})' for n, step in enumerate(steps, 1) if step['id'] in starts)
    yield ''
    # On the base, device plugs precede the EV3 plugs by one step.
    brick_step = next(i for i, step in enumerate(steps, 1) if step['id'] == 'join-base')
    yield '| EV3 | Motor / Sensor | cm | Step · Trinn · Шаг · Schritt |'
    yield '|---|---|---:|---:|'
    for port, n in leads.items():
        length, role = LEADS[port]
        links = f'[{n}](#step-{n})'
        if port in ('C', '1'):
            links += f' → [EV3 · {brick_step}](#step-{brick_step})'
        yield f'| **{port}** | {role} | {length} | {links} |'
    yield ''
    yield from inventory(counts, leads)
    adapted = False
    for n, step in enumerate(steps, 1):
        key = step['id']
        yield f'<a id="step-{n}"></a>'
        yield ''
        if 'optional' in step:
            title = plan['reader']['extra'][step['optional']-1]
            yield f'## {n} · ' + ' · '.join(title)
            yield ''
            yield from drawing(n, step)
            continue
        page = plan['pages'][key]
        sources = [plan['pages']['base-leads'], page] if key == 'join-base' else [page]
        links = ' · '.join(f'[LEGO {p}]({plan["manual"]}#page={p})' for p in sources)
        if key == 'target-shafts':
            adapted = True
        if adapted:
            links = f'Brick Studio · {links}'
        yield f'## {n} / {built} · {links}'
        yield ''
        if key == 'target-shafts':
            for lang, note in zip(LANG, ADAPTATION, strict=True):
                yield f'**{lang}** · {note}'
                yield ''
        if n >= 183:
            notes = plan['bench']['armTrace' if n < 186 else 'armHalt']
            yield '[EV3 · START](../../../../../robots/robot-arm/START.md)'
            yield ''
            for code, note in zip(LANG, notes, strict=True):
                yield f'**{code}** · {note}'
                yield ''
        take = [f'{q} × `{design}`' for (design, colour), q in tray(step, parts).items()]
        take.extend(f'{LEADS[p][0]} cm → **{p}**' for p in leads if leads[p] == n)
        if take:
            yield ' · '.join(take)
            yield ''
        yield from drawing(n, step)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    plan, parts, _ = step_plan.load(HERE)
    content = '\n'.join(guide(plan, parts))
    target = HERE / 'BUILD.md'
    if parser.parse_args().check:
        if target.read_text(encoding='utf8') != content:
            raise SystemExit('Run booklet.py to refresh BUILD.md')
    else:
        target.write_text(content, encoding='utf8')
