"""Export EV3RSTORM drawings and parts trays for the offline reader."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LEADS = {'25 cm': '11145-0', '35 cm': '11146-0', '50 cm': '11147-0'}
TRAY = {'50951-256': '50951-0', '2815-256': '2815-0'}
LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/'
CREDIT = [
    'LEGO · Redrawn by Brick Studio. To clear the charging socket, the grey connector 48989 sits two holes farther forward. Both 6L shin axles extend one hole outwards. The cables follow new routes, and the EV3 goes on only once. Parts from LDraw.org, CC BY 2.0 and 4.0.',
    'LEGO · Tegnet på nytt av Brick Studio. For å gi plass til ladepluggen sitter den grå koblingen 48989 to hull lenger frem. Begge 6L-akslingene på leggene stikker ett hull ut. Kablene følger nye veier, og EV3 festes bare én gang. Deler fra LDraw.org, CC BY 2.0 og 4.0.',
    'LEGO · Новые рисунки Brick Studio. Для доступа к зарядному гнезду серый соединитель 48989 сдвинут на два отверстия вперёд. Обе оси 6L на голенях выступают наружу на одно деление. Кабели проложены иначе, а блок EV3 ставится только один раз. Детали LDraw.org, CC BY 2.0 и 4.0.',
    'LEGO · Neu gezeichnet von Brick Studio. Für den Ladestecker sitzt der graue Verbinder 48989 zwei Löcher weiter vorn. Beide 6L-Achsen an den Schienbeinen ragen ein Loch nach außen. Die Kabel verlaufen anders, und der EV3 wird nur einmal aufgesetzt. Teile von LDraw.org, CC BY 2.0 und 4.0.',
]


def tray(step):
    counts = {TRAY.get(key, key): n for key, n in step['parts'].items()}
    counts.update({LEADS[k]: v for k, v in step.get('cables', {}).items()})
    for key in counts:
        if not (ROOT / 'studio/guides/own/parts' / (key + '.webp')).is_file():
            raise ValueError(f'Missing tray picture for {key} in {step["pictures"]}')
    return ' '.join(f'{key}:{count}' for key, count in counts.items())


def export(source, destination):
    reader = json.loads((source / 'reader.json').read_text(encoding='utf8'))
    plan = json.loads((HERE / 'plan.json').read_text(encoding='utf8'))
    destination.mkdir(parents=True, exist_ok=True)
    guide = dict(designer=reader['designer'], credit=CREDIT, license=LICENSE,
                 extra=reader.get('extra', []), steps=[])
    for i, (step, spec) in enumerate(zip(reader['steps'], plan['steps'], strict=True), 1):
        row = dict(text=step['text'], parts=tray(step))
        if 'optional' in spec:
            row['optional'] = spec['optional']
            if 'chapter' in spec and len(guide['extra']) < row['optional']:
                guide['extra'].append(spec['chapter'])
        else:
            row['page'] = spec['page']
            last = i
        if len(step['pictures']) > 1:
            row['detail'] = len(step['pictures']) - 1
        guide['steps'].append(row)
        metadata = Image.Exif()
        reference = reader['source'] + (f'#page={row["page"]}' if row.get('page') else '')
        metadata[0x8298] = (f'EV3RSTORM. Design by LEGO. {reference} '
                            'Guide redesign and drawings by Andrey Chesnokov. '
                            'Charging clearance and cable routes changed. '
                            f'New artwork CC BY-SA 4.0 {LICENSE} '
                            'Parts from LDraw.org, CC BY 2.0 and 4.0.')
        for k, name in enumerate(step['pictures']):
            suffix = '' if k == 0 else '-d' if k == 1 else f'-d{k}'
            with Image.open(source / name) as image:
                image.convert('RGB').save(destination / f'{i}{suffix}.webp', 'WEBP',
                                          quality=92, method=4, exif=metadata)
    copyfile(destination / f'{plan.get("coverStep", last)}.webp', destination / 'cover.webp')
    (destination / 'model.json').write_text(json.dumps(guide, ensure_ascii=False, indent=1) + '\n',
                                            encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('render', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    export(args.render, args.destination)
