"""Own robots in the arrow style: import_ready.py READY REPO NUMBER... (READY holds fll-<number>/ with reader.json, start.json, steps/, front.png).
Summary, projects, ports and kit stay as they are in the repo. Our set note stays, the cables join it.
Everything about running the robot goes to the notes beside the projects."""
import json, re, sys
from pathlib import Path
from PIL import Image
ready, repo = map(Path, sys.argv[1:3]); G = repo/'studio/guides'
exif = Image.Exif(); exif[0x8298] = 'Drawn by Brick Studio. Model inspired by Fllcasts. Parts from LDraw.org, CC BY 2.0 and CC BY 4.0.'
def save(src, dst):
    im = Image.open(src)
    if im.mode == 'RGBA': im = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im)
    im.convert('RGB').save(dst, 'WEBP', quality=84, method=6, exif=exif)
# One word for a set everywhere.
WORDS = [[('Core set','core set'),('Expansion set','expansion set'),('Core part','core set part')],
 [('Core-sett','grunnsett'),('Expansion-sett','utvidelsessett')],
 [('наборе Core','базовом наборе'),('набора Core','базового набора'),('набор Core','базовый набор'),('набором Core','базовым набором'),('наборы Core','базовые наборы'),
  ('наборе Expansion','ресурсном наборе'),('набора Expansion','ресурсного набора'),('набор Expansion','ресурсный набор'),('дополнительного набора','ресурсного набора'),('дополнительный набор','ресурсный набор')],
 [('Core-Set','Basis-Set'),('Expansion-Set','Ergänzungsset')]]
def words(row):
    out = []
    for text, pairs in zip(row, WORDS):
        for a, b in pairs: text = text.replace(a, b)
        assert not re.search(r'fllcasts|private|частн|\bCore\b|\bExpansion\b', text, re.I if False else 0), text
        out.append('\n'.join(line[:1].upper()+line[1:] for line in text.split('\n')))
    return out
def lines(row, where):
    cut = [re.split(r'(?<=[.!?]) (?=[A-ZÆØÅÄÖÜА-ЯЁ0-9])', t) for t in row]
    if len({len(c) for c in cut}) > 1: print('  other sentence breaks:', where, [len(c) for c in cut])
    if len(cut[0]) > 4: print('  long step:', where, len(cut[0]))
    return ['\n'.join(c) for c in cut]
needs = (G/'lessons/needs.yml').read_text('utf8').split('\n')
for number in sys.argv[3:]:
    src = ready/f'fll-{number}'; start = json.loads((src/'start.json').read_text('utf8')); steps = json.loads((src/'reader.json').read_text('utf8'))['steps']
    slug = re.sub('[^a-z0-9]+', '-', start['name'].lower()); out = repo/'robots'/slug/'guide'; model = json.loads((out/'model.json').read_text('utf8'))
    for old in out.glob('*.webp'): old.unlink()
    rows = []
    for n, step in enumerate(steps, 1):
        main, *close = step['pictures']; save(src/main, out/f'{n}.webp')
        for i, name in enumerate(close, 1): save(src/name, out/f"{n}-d{i if i > 1 else ''}.webp")
        for key in step['parts']: assert (G/'own/parts'/f'{key}.webp').is_file(), key
        rows.append(dict(text=lines(words(step['text']), f'{slug} {n}'), parts=' '.join(f'{k}:{v}' for k, v in step['parts'].items()), **({'detail': len(close)} if close else {})))
    # The set note stands beside step 1 already.
    first = [t.split('\n') for t in rows[0]['text']]
    if first[0][0].startswith('You need') and len({len(f) for f in first}) == 1: rows[0]['text'] = ['\n'.join(l for l in f[1:] if '56904' not in l) for f in first]
    save(src/'front.png', out/'cover.webp')
    facts = list(zip(*[t.split('\n') for t in words(start['before_you_start'])])); assert len({t.count('\n') for t in start['before_you_start']}) == 1
    cable = next(i for i, f in enumerate(facts) if f[0].startswith('Cables:'))
    model.update(use=[list(f) for f in facts[cable+1:]], credit=start['credit'], steps=rows)
    (out/'model.json').write_text(json.dumps(model, ensure_ascii=False, indent=1)+'\n', 'utf8')
    at = next(i for i, line in enumerate(needs) if line.startswith(slug+':')); note = json.loads(needs[at].split(':', 1)[1])
    note = [re.sub(r'\n(Cables|Kabler|Кабели|Kabel):.*', '', t)+'\n'+c for t, c in zip(note, facts[cable])]
    needs[at] = f'{slug}: {json.dumps(note, ensure_ascii=False)}'
    print(number, slug, len(rows), 'steps', sum(f.stat().st_size for f in out.glob('*'))//1024, 'KB; left out:', facts[cable-1][0] if cable else '-')
(G/'lessons/needs.yml').write_text('\n'.join(needs), 'utf8')
