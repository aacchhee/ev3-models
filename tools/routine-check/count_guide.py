"""Count the parts of a guide step by step and compare with LEGO sets. Only the Python standard library.

count_guide.py GUIDE [GUIDE2] [--sets 45544x2+31313]
GUIDE   model.json (published guide), steps.json or reader.json with "parts" per step, or model.ldr
GUIDE2  a second file of the same robot: prints every step where the two disagree
--sets  one or more sets with a number, joined by +. Without it all usual combinations are shown.
Parts are counted by shape, not colour. Cables are not counted.
"""
import collections, json, re, sys
from pathlib import Path
D = json.loads((Path(__file__).parent / 'sets.json').read_text())


def norm(p):
    p = Path(p.lower()).name.removesuffix('.dat')
    if p in D['same']:
        return D['same'][p]
    if p in ('6538b', '99550c01', '99535c01', '99617c01', '99385c01', '933c01', '53992k01', '53992k02', '42610c02', '98568p02', '92911c01'):
        p = {'92911c01': '92911'}.get(p, p)
    else:
        p = re.sub(r'(c01|(?<=\d)[abc])$', '', p)
    p = {'49130': '55615', '3647': '10928'}.get(p, p)
    return D['same'].get(p, p)


def manufactured(rows):
    """Count one moulded 53992 per 24 straight and 12 curved sections.

    Group by placement step and colour. Keep other belt representations
    unchanged. Geometry and duplicate checks still use every section.
    """
    groups = collections.defaultdict(list)
    for row in rows:
        _, step, part, colour, _ = row
        if part in ('53992k01', '53992k02'):
            groups[step, colour].append(row)
        else:
            yield row
    for (step, colour), parts in groups.items():
        n, remainder = divmod(len(parts), 36)
        if remainder or sum(p[2] == '53992k01' for p in parts) != 24 * n:
            yield from parts
            continue
        for number, _, _, _, pose in parts[::36]:
            yield number, step, '53992', colour, pose


def steps(file):
    text = Path(file).read_text(encoding='utf-8')
    out = [collections.Counter()]
    if file.endswith('.ldr'):
        rows = []
        for l in text.splitlines():
            f = l.split(None, 14)
            if l.strip().upper() == '0 STEP':
                out.append(collections.Counter())
            elif len(f) == 15 and f[0] == '1':
                rows.append((len(rows) + 1, len(out), Path(f[14].lower()).stem, f[1], None))
        for _, step, part, _, _ in manufactured(rows):
            if p := norm(part):
                out[step - 1][p] += 1
        return [c for c in out if c]
    d = json.loads(text); out = []
    for s in d['steps'] if isinstance(d, dict) else d:
        c = collections.Counter(); q = s.get('parts') or {}
        if isinstance(q, str):
            q = [(x.split(':') + ['1'])[:2] for x in q.split()]
        elif isinstance(q, dict):
            q = list(q.items())
        else:
            q = [(r[0], 1) for r in q]
        for k, n in q:
            p = norm(re.split(r'[-_]', str(k))[0])
            if p: c[p] += int(n)
        out.append(c)
    return out


def short(total, combo):
    have = collections.Counter()
    for s, n in combo:
        for p, q in D['sets'][s].items(): have[p] += n*q
    return {p: n-have[p] for p, n in total.items() if n > have[p]}


if __name__ == '__main__':
    a = sys.argv[1:]; sets = a.pop(a.index('--sets')+1) if '--sets' in a else None
    a = [x for x in a if x != '--sets']; G = [steps(x) for x in a]
    for x, g in zip(a, G):
        empty = [i for i, c in enumerate(g, 1) if not c]
        if len(empty) == len(g): sys.exit(f'{x}: no part lists found in this file, use model.ldr or model.json')
        if empty: print(f'WARNING {x}: no parts read in step {empty}')
    total = collections.Counter()
    for i, c in enumerate(G[0], 1):
        total += c; print(f'step {i}: +{sum(c.values())} = {sum(total.values())}  ', ' '.join(f'{p}x{n}' for p, n in sorted(c.items())))
    if len(G) > 1:
        if len(G[0]) != len(G[1]): print('DIFFERENT NUMBER OF STEPS', len(G[0]), len(G[1]))
        for i, (x, y) in enumerate(zip(*G), 1):
            if x != y: print(f'STEP {i} DIFFERS. only first: {dict(x-y)}  only second: {dict(y-x)}')
        x, y = (sum(g, collections.Counter()) for g in G); print('TOTALS', 'agree' if x == y else f'DIFFER {dict(x-y)} / {dict(y-x)}')
    combos = [sets] if sets else ['45544', '31313', '45544x2', '45544+31313', '45544+45560', '45544x2+31313', '45544x3']
    for c in combos:
        q = [(x.split('x')[0], int((x.split('x')+['1'])[1])) for x in c.split('+')]; r = short(total, q)
        print(f'{c}:', 'enough' if not r else 'missing ' + ', '.join(f'{n} x {p}' for p, n in sorted(r.items())))
