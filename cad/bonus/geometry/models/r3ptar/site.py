"""Write the offline picture trays and image files from the completed render."""
from pathlib import Path
import argparse
import json
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CABLES = {'25 cm': '11145-0', '35 cm': '11146-0', '50 cm': '11147-0'}


def publish(source, dest):
    data = json.loads((source/'reader.json').read_text())
    plan = json.loads((HERE/'plan.json').read_text())
    dest.mkdir(parents=True, exist_ok=True)
    metadata = Image.Exif()
    metadata[0x8298] = ('Design by LEGO. Redrawn by Brick Studio. Guide redesign and drawings: '
                        'Andrey Chesnokov. Original drawings CC BY-SA 4.0. Parts from LDraw.org CC BY 2.0 and 4.0. '
                        + data['source'])

    def picture(name, filename):
        with Image.open(source/name) as image:
            image.convert('RGB').save(dest/filename, 'WEBP', quality=90, method=4, exif=metadata)

    rights = [f'LEGO. {note}' for note in (
        'Redrawn by Brick Studio with parts from LDraw.org (CC BY 2.0 and 4.0). Steering and neck moved forward two holes for charging. The licence covers the new drawings only.',
        'Tegnet på nytt av Brick Studio med deler fra LDraw.org (CC BY 2.0 og 4.0). Styring og hals er flyttet to hull fram for lading. Lisensen gjelder bare de nye tegningene.',
        'Перерисовано Brick Studio с деталями LDraw.org (CC BY 2.0 и 4.0). Для подключения зарядки рулевой узел и шея сдвинуты на два отверстия вперёд. Лицензия относится только к новым рисункам.',
        'Neu gezeichnet von Brick Studio mit Teilen von LDraw.org (CC BY 2.0 und 4.0). Lenkung und Hals sitzen für den Ladestecker zwei Löcher weiter vorne. Die Lizenz gilt nur für die neuen Zeichnungen.')]
    guide = dict(designer='LEGO', credit=rights,
                 license='https://creativecommons.org/licenses/by-sa/4.0/', steps=[])
    for i, (step, spec) in enumerate(zip(data['steps'], plan['steps'], strict=True), 1):
        main, *details = step['pictures']
        picture(main, f'{i}.webp')
        for k, name in enumerate(details, 1):
            picture(name, f"{i}-d{k if k>1 else ''}.webp")
        counts = step['parts'] | {CABLES[k]: v for k,v in step.get('cables', {}).items()}
        counts = {k.replace("-256", "-0"): n for k, n in counts.items()}
        for part in counts:
            if not (ROOT/'studio/guides/own/parts'/(part+'.webp')).is_file():
                raise ValueError(part)
        item = dict(text=step['text'], parts=' '.join(f'{k}:{n}' for k,n in counts.items()))
        item["page"] = step["pages"][0]
        if details:
            item['detail'] = len(details)
        if 'optional' in spec:
            item['optional'] = spec['optional']
            if 'chapter' in spec:
                guide.setdefault('extra', []).append(spec['chapter'])
        else:
            cover = main
        guide['steps'].append(item)
    picture(cover, 'cover.webp')
    (dest/'model.json').write_text(json.dumps(guide, ensure_ascii=False, indent=1)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('render', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    publish(args.render, args.destination)
