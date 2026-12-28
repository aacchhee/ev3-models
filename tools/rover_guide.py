"""Publish the current step plan as illustrated Markdown and refresh reader data.

    python tools/rover_guide.py ROBOT [--check] [--original FILE.lxf]

Run the model's drawing command first. Requires PyYAML, Pillow and DejaVu Sans.
The numbered pages and counted parts boxes are outputs, never editing sources.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from runpy import run_path

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
import yaml

from rover_parts import ROOT, GUIDES, ORIGINALS, CABLES, document, trays

LESSONS = GUIDES / 'lessons'
BADGE = run_path(str(ROOT / 'tools/hole-marks/lengths.py'))['badge']
NAMES = ['English', 'Norsk bokmål', 'Русский', 'Deutsch']
FILES = ['GUIDE.md', 'GUIDE.nb.md', 'GUIDE.ru.md', 'GUIDE.de.md']
TITLE = ['Step', 'Trinn', 'Шаг', 'Schritt']
OVERVIEW = ['Overview', 'Oversikt', 'Обзор', 'Überblick']
DESIGN = ['Design by', 'Design av', 'Авторы модели', 'Entwurf von']
ART = ['Redrawn by Brick Studio with parts from', 'Tegnet på nytt av Brick Studio med deler fra',
       'Иллюстрации подготовлены заново в Brick Studio с деталями из',
       'Von Brick Studio neu gezeichnet mit Teilen von']


def publish(path, data, check):
    if isinstance(data, str):
        data = data.encode('utf8')
    if path.exists() and path.read_bytes() == data:
        return
    if check:
        raise ValueError(f'Regenerate {path.relative_to(ROOT)}')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def sync(key, folder, check):
    """Replace one generated block without reformatting neighbouring guides."""
    path = LESSONS / 'ev3lessons.yml'
    text = path.read_text(encoding='utf8')
    block = (folder / 'public.yml').read_text(encoding='utf8').rstrip()
    start = text.index('\n' + key + ':\n') + len(key) + 3
    if block.startswith('  chapters:'):
        start = text.index('  chapters:', start)
    elif not block.startswith('  credit:'):
        raise ValueError('Unexpected public.yml format')
    end = re.search(r'(?m)^[^\s]', text[start:]).start() + start
    publish(path, text[:start] + block + '\n\n' + text[end:], check)
    return yaml.load(path.read_text(encoding='utf8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))[key]


def box(key, tray, lengths, url, *, credit=None):
    """Use the same part pictures, quantities and LDraw sizes as the web reader."""
    entries = tray.split()
    columns = min(len(entries), 4)
    image = Image.new('RGB', (columns * 212, ((len(entries)+columns-1)//columns)*246), 'white')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 26)
    labels = []
    for i, item in enumerate(entries):
        name, _, qty = item.partition(':')
        n = qty or '1'
        if key in ('discovery', 'enterprise'):
            file = LESSONS / 'cad' / (name + '.png')
            part = name.split('_')[0].rstrip('gwrd')
        else:
            file = GUIDES / 'own/parts' / (name + '.webp')
            part = name.split('-')[0]
        x, y = i % columns * 212 + 106, i // columns * 246
        with Image.open(file) as source:
            part_image = source.convert('RGBA')
        part_image.thumbnail((192, 126), Image.Resampling.LANCZOS)
        image.paste(part_image, (x-part_image.width//2, y+70-part_image.height//2), part_image)
        text = f'{n}× ' + (f'{CABLES[part]} cm' if part in CABLES else part)
        draw.text((x, y+154), text, anchor='mm', font=font, fill='#192e42')
        if size := lengths[part]:
            BADGE(draw, x, y+205, size, font, r=24)
            text += f' ({size})'
        labels.append(text)
    draw.rounded_rectangle((1, 1, image.width-2, image.height-2), 12, outline='#bdcbd3', width=3)
    output = BytesIO()
    info = PngImagePlugin.PngInfo()
    info.add_text('Source', url)
    info.add_text('Copyright', credit or 'Sanjay & Arvind Seshan, EV3Lessons.com. Redrawn by Brick Studio. CC BY-NC-SA 4.0')
    info.add_text('LDraw', 'Parts from LDraw.org (CC BY 2.0 and 4.0)')
    image.save(output, format='PNG', pnginfo=info)
    return output.getvalue(), ', '.join(labels), image.width // 2


def pages(key, original, check):
    robot = ROOT / 'robots' / key
    record = json.loads((robot / 'robot.json').read_text())
    profile = json.loads((robot / 'profile.json').read_text())
    path = ROOT / record['plan']
    book = json.loads(path.read_text())
    steps = book['steps']
    url = profile['url']
    if key in ('discovery', 'enterprise'):
        chapters = {s: c['title'] for s, c in book['chapters'].items()}
    else:
        course = sync(key, path.parent, check)
        rows = [row for chapter in course['chapters'] for row in chapter['steps']]
        chapters = {}
        start = 0
        for chapter in course['chapters']:
            chapters[steps[start]['id']] = chapter['title']
            start += len(chapter['steps'])
    output, parts = document(key, original)
    publish(output, parts, check)
    lengths = json.loads((GUIDES / 'lengths.json').read_text())
    needs = yaml.safe_load((LESSONS / 'rover-intros.yml').read_text(encoding='utf8'))[key]
    variants = yaml.safe_load((LESSONS / 'variants.yml').read_text(encoding='utf8'))
    kit = profile['profiles'][0]['kit']
    books = []
    for j in range(4):
        links = ' · '.join(f'[{name}]({file})' for name, file in zip(NAMES, FILES))
        credit = (f'{DESIGN[j]} [Sanjay & Arvind Seshan]({url}) · © 2020 EV3Lessons.com'
                  + (' · ' + ['Photos by', 'Foto av', 'Фото', 'Fotos von'][j] + ' XCode Monks' if key == 'droidbot-2' else ''))
        lines = [f"# {record['name']}", '', links, '', credit + ' · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)',
                 '', f'{ART[j]} [LDraw.org](../../ldraw/AUTHORS.md) (CC BY 2.0 & 4.0)', '',
                 f'**[{kit} · ' + ['Parts', 'Deler', 'Детали', 'Teile'][j] + '](PARTS.md)**', '', needs[j], '']
        if len(record['api']) > 1:
            # Steps can point back to the finished versions, so show each one that has a picture.
            finished = all((LESSONS / 'cad-covers' / (version + '.png')).is_file() for version in record['api'])
            if finished:
                lines += ['## 0 · ' + OVERVIEW[j], '']
            for version in record['api']:
                choice = variants[version]
                lines.append(f"- **{choice['name'][j]}** · {choice['about'][j]}")
                if finished:
                    lines += ['', f"  ![{choice['name'][j]}](../../studio/guides/lessons/cad-covers/{version}.png)", '']
            lines.append('')
        for n, step in enumerate(steps, 1):
            if step['id'] in chapters:
                lines.append(f"- [{n} · {chapters[step['id']][j]}](#{TITLE[j].lower()}-{n})")
        books.append(lines + [''])
    used = set()
    for n, (step, tray) in enumerate(zip(steps, trays(key), strict=True), 1):
        images = []
        if key in ('discovery', 'enterprise'):
            stem = f'{key}-{n}'
            images.extend(sorted((LESSONS / 'cad').glob(stem + '-d*.png')))
            images.append(LESSONS / 'cad' / (stem + '.png'))
        else:
            row = rows[n-1]
            if row['text'] != ['\n'.join(actions) for actions in step['text']]:
                raise ValueError(f'Check the reader captions at step {n}')
            if 'plate' in row:
                images.append(LESSONS / 'cad-tracked' / (row['plate'] + '.png'))
            if key == 'droidbot-2' and row.get('page'):
                images.append(LESSONS / 'ev3lessons' / key / f"{row['page']}.webp")
        if not images or not all(f.is_file() for f in images):
            raise ValueError(f'Check the image paths at step {n}: {images}')
        if tray:
            data, alt, width = box(key, tray, lengths, url)
            file = robot / 'trays' / (step['id'] + '.png')
            publish(file, data, check)
            used.add(file)
        for j, lines in enumerate(books):
            if step['id'] in chapters:
                lines.extend(['## ' + chapters[step['id']][j], ''])
            title = f'{TITLE[j]} {n}'
            lines.extend(['### ' + title, ''])
            if tray:
                lines.extend([f'<img src="trays/{file.name}" alt="{alt}" width="{width}">', ''])
            lines += [f'{i}. {action}' for i, action in enumerate(step['text'][j], 1)]
            lines.append('')
            for image in images:
                lines.extend([f'![{title}](../../{image.relative_to(ROOT)})', ''])
    if stale := set((robot / 'trays').glob('*.png')) - used:
        raise ValueError(f'Obsolete trays: {stale}')
    for file, lines in zip(FILES, books):
        publish(robot / file, '\n'.join(lines), check)
    print(key, len(steps), 'steps in four languages,', len(used), 'parts boxes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('robot', choices=ORIGINALS)
    parser.add_argument('--original', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    pages(args.robot, args.original, args.check)
