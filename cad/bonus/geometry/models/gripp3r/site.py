"""Build the offline guide from render files, preserving the drawing credits."""
import argparse
import json
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CABLES = {'25 cm': '11145-0', '35 cm': '11146-0'}
TRAY = {'6575a-0': '6575-0', '2815-256': '2815-0', '50951-256': '50951-0'}


def publish(render, destination):
    reader = json.loads((render / 'reader.json').read_text(encoding='utf8'))
    plan = json.loads((HERE / 'plan.json').read_text(encoding='utf8'))
    destination.mkdir(parents=True, exist_ok=True)

    def picture(source, filename, page):
        rights = Image.Exif()
        rights[0x8298] = (plan['reader']['copyright'] + ' ' + reader['source'] + f'#page={page}')
        with Image.open(render / source) as image:
            image.convert('RGB').save(destination / filename, 'WEBP', quality=92, method=4, exif=rights)

    guide = dict(designer=reader['designer'], credit=plan['reader']['credit'],
                 license='https://creativecommons.org/licenses/by-sa/4.0/', extra=reader['extra'], steps=[])
    for i, (step, spec) in enumerate(zip(reader['steps'], plan['steps'], strict=True), 1):
        main, *details = step['pictures']
        picture(main, f'{i}.webp', spec['page'])
        for k, name in enumerate(details, 1):
            picture(name, f"{i}-d{k if k > 1 else ''}.webp", spec['page'])
        counts = {TRAY.get(key, key): count for key, count in step['parts'].items()}
        counts.update({CABLES[key]: count for key, count in step.get('cables', {}).items()})
        for part in counts:
            if not (ROOT / 'studio/guides/own/parts' / (part + '.webp')).is_file():
                raise ValueError(f'Missing tray picture {part} at step {i}')
        item = dict(text=step['text'], parts=' '.join(f'{key}:{count}' for key, count in counts.items()))
        if details:
            item['detail'] = len(details)
        if 'optional' in spec:
            item['optional'] = spec['optional']
        else:
            item['page'] = spec['page']
        guide['steps'].append(item)
    picture('gripp3r-reference.png', 'cover.webp', 1)
    (destination / 'model.json').write_text(json.dumps(guide, ensure_ascii=False, indent=1)+'\n', encoding='utf8')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('render', type=Path)
    cli.add_argument('destination', type=Path)
    args = cli.parse_args()
    publish(args.render, args.destination)
