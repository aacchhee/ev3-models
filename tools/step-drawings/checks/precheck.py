"""precheck.py YML MODELDIR MODEL... : routine checks of a step guide before somebody reads it (style guide rules 1, 2.6 and 5.5).

YML       lessons/ev3lessons.yml of the site; MODELDIR/MODEL/model.ldr holds the 3D model with one 0 STEP per step
Reports steps with more than 3 lines, long lines, different numbers of lines in the four
languages, more than 12 new parts, trays that differ from the model stage, and digits that differ between languages.
"""
import collections, re, sys
from pathlib import Path
import yaml
CABLE = {'55804', '11145', '11146', '11147', '55805', '55806'}


# parts that the 3D model draws as two pieces: the first carries the part number of the tray, the second is not counted
SPLIT = {'54715': '53787', '54725': None, '53793c00': '53793', '55968': None, '99550': '95658', '99617': None,
         '99385': '95648', '99386': None, '99535': '99455', '99543': None}


def base(part):
    return re.sub(r'(?<=\d)[abc]$|c01$', '', re.split(r'[-_]', part.lower().removesuffix('.dat'))[0])


def stages(file):
    out = [collections.Counter()]
    for line in file.read_text(encoding='utf8').splitlines():
        f = line.split(None, 14)
        if line.strip().upper() == '0 STEP': out.append(collections.Counter())
        elif len(f) == 15 and f[0] == '1':
            part = base(f[14]); part = SPLIT.get(part, part)
            if part and part not in CABLE and part != '933': out[-1][part] += 1
    return [c for c in out if c]


def tray(text):
    c = collections.Counter()
    for item in (text or '').split():
        part, n = (item.split(':') + ['1'])[:2]; c[part] += int(n)
    return c


def main(yml, models, names):
    site = yaml.safe_load(Path(yml).read_text(encoding='utf8'))
    for name in names:
        steps = [s for ch in site[name]['chapters'] for s in ch['steps']]; notes = []
        file = Path(models)/name/'order.ldr'  # our building order, when model.ldr keeps the author's
        file = file if file.exists() else file.with_name('model.ldr'); model = stages(file) if file.exists() else []
        used = {s['page'] for s in steps if 'page' in s}
        if site[name].get('pages') and used and not site[name].get('every'):
            left = [p for p in range(2, site[name]['pages']) if p not in used]
            if left: notes.append(f'  pages of the author without a step: {left}')
        total = collections.Counter(); row = 0
        for i, s in enumerate(steps, 1):
            t = s.get('text') or s.get('texts'); lines = [x.split('\n') for x in t]; say = lambda m: notes.append(f'  step {i}: {m}')
            if len({len(x) for x in lines}) > 1: say(f'lines per language {[len(x) for x in lines]}')
            if len(lines[0]) > 3: say(f'{len(lines[0])} lines')
            for x in lines[0]:
                n = len(x.split())
                if n > 32: say(f'{n} words in one line: {x[:70]}...')
            nums = [sorted(re.findall(r'\d+', x)) for x in t]
            if len(set(map(tuple, nums))) > 1: say(f'numbers differ {nums}')
            box = tray(s.get('tray')); parts = collections.Counter()
            for k, n in box.items():
                if base(k) not in CABLE: parts[base(k)] += n
            total += parts
            if sum(parts.values()) > 12: say(f'{sum(parts.values())} new parts')
            if parts and row < len(model):
                if parts != model[row]: say(f'tray {dict(parts-model[row])} against model {dict(model[row]-parts)}')
                row += 1
        have = sum(sum(c.values()) for c in model)
        print(f'{name}: {len(steps)} steps, trays {sum(total.values())} parts, model {len(model)} stages {have} parts, {len(notes)} notes')
        print('\n'.join(notes))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
