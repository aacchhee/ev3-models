"""Turn our redrawn LEGO robots into website guides. Usage: import_lego.py MODELS REPO PARTS ROBOT...

MODELS is the geometry/models folder. Its reader.json holds the captions, parts and pictures of every step.
Only these and the cover are copied. Audits and sources stay private. Missing part pictures come from draw_parts.py.
"""
import json, re, sys
from pathlib import Path
from PIL import Image
models, repo, drawn = map(Path, sys.argv[1:4])
dest = repo/'studio/guides/own'
exif = Image.Exif()
DEFAULT_COPYRIGHT = "Original design by LEGO. Redrawn by Brick Studio. Parts from LDraw.org, CC BY 2.0 and CC BY 4.0."
SHARED = 'https://creativecommons.org/licenses/by-sa/4.0/'
CABLES = {'25 cm': '11145-0', '35 cm': '11146-0', '50 cm': '11147-0'}


def save(src, dst):
    picture = Image.open(src)
    if picture.mode == 'RGBA': picture = Image.alpha_composite(Image.new('RGBA', picture.size, 'white'), picture)
    picture.convert('RGB').save(dst, 'WEBP', quality=84, method=6, exif=exif)
for robot in sys.argv[4:]:
    data = json.loads((models/robot/'reader.json').read_text('utf8'))
    exif[0x8298] = data.get('imageCopyright', DEFAULT_COPYRIGHT)
    out = repo/'robots'/robot/'guide'
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*'): old.unlink()
    steps = []
    # One sentence, one numbered line, if every language has the same sentences.
    def lines(text):
        cut = [re.split(r'(?<=[.!?]) (?=[A-ZÆØÅÄÖÜА-ЯЁ0-9])', t) for t in text]
        if len({len(c) for c in cut}) > 1: print('  other sentence breaks:', robot, n, [len(c) for c in cut])
        return ['\n'.join(c) for c in cut]
    for n, step in enumerate(data['steps'], 1):
        assert len(step['text']) == 4 and all(t.strip() for t in step['text']), n
        assert not re.search('fllcasts|private|частн', ' '.join(step['text']), re.I), n
        main, *close = step['pictures']
        save(models/robot/main, out/f'{n}.webp')
        for i, name in enumerate(close, 1): save(models/robot/name, out/f"{n}-d{i if i > 1 else ''}.webp")
        # A rubber belt is 36 links in the model and one part in the box.
        links = sum(v for k, v in step['parts'].items() if k.startswith('53992k0'))
        assert links % 36 == 0, n
        step['parts'] = {k: v for k, v in step['parts'].items() if not k.startswith('53992k0')} | ({'53992-256': links//36} if links else {})
        # The box shows a flat cable by its length.
        step['parts'] |= {CABLES[length]: count for length, count in step.get('cables', {}).items()}
        for key in step['parts']:
            assert re.fullmatch(r'[0-9a-z]+-\d+', key), key
            if not (dest/'parts'/f'{key}.webp').is_file(): save(drawn/f'part-{key}.png', dest/'parts'/f'{key}.webp')
        steps.append(dict(text=lines(step['text']), parts=' '.join(f'{k}:{v}' for k, v in step['parts'].items()),
                          **({'detail': len(close)} if close else {}),
                          **({'optional': step['optional']} if 'optional' in step else {})))
    save(models/robot/f'{robot}-reference.png', out/'cover.webp')
    # A credit in four languages names our changes to the design. The site shows it with the licence of the drawings.
    credit = dict(credit=data['credit'], license=SHARED) if 'credit' in data else dict(credit=data['designer']+' · LEGO')
    (out/'model.json').write_text(json.dumps(dict(designer=data['designer'], **credit,
        **({'extra': data['extra']} if 'extra' in data else {}), steps=steps),
                                             ensure_ascii=False, indent=1)+'\n', 'utf8')
    print(robot, len(steps), sum(f.stat().st_size for f in out.glob('*'))//1024, 'KB')
