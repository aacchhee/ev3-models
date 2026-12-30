"""Checks 1 to 3, the ones that need the LDraw library, numpy, scipy and open3d.

Part numbers "#n" are the nth part line of the model, counted from 1. Units are LDU (0.4 mm).
Every check returns (summary, findings); a finding is (level, step, text) with level FAULT or LOOK.
"""
import collections, json, re, sys
from functools import cache
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
import audit_geometry as g

VOLUME = 700  # LDU3. A fault from here on.
CLOSE = 150  # LDU3. Up to VOLUME, a thin plate in a beam or parts drawn a bit too close: look at it.
COLLAR = 100  # LDU3 shared by a pin and a part when its collar lies in the hole.
TRACK = re.compile(r'Chain Tread|Link Tread|Caterpillar Track|Track Link', re.I)
# Parts that bend, or that the model shows in one of many shapes, and loose game pieces.
FLEXIBLE = re.compile(r'Rubber|\bBelt\b|String|\bThread\b|Hose|Cable(?! Clip)|Flex|\bTread\b|Track|Ty[ir]e\b|Elastic|\bNet\b|'
                      r'\bBall\b(?! Joint)|Minifig|Sticker|Pneumatic T', re.I)
BODY_TITLE = re.compile(r'Technic (Beam|Panel|Frame|Liftarm)')
BRICKS = ('95646', '95646c01')  # EV3 with AA cover, with rechargeable battery
HANDHELD = ('72156', '98310')  # the IR beacon is a remote control and is meant to lie beside the robot
UNCOUNTED = re.compile(r'Open Cent|Frame|Motor|Mindstorms EV3')


def init(library):
    g.setup(library)


@cache
def rows(path):
    """[(n, step, part, colour, matrix)]"""
    from lib import rows as r
    return r(path)


@cache
def title(part):
    return g.lib.title(part + '.dat')


def ident(R, i):
    """i counts from 0."""
    return f'#{R[i][0]} {R[i][2]}'


def flexible(part):
    return bool(FLEXIBLE.search(title(part)))


def tilted(t):
    """True for a part that does not stand along the axes."""
    a = np.abs(t[:3, :3])
    return bool((np.minimum(a, np.abs(a - 1)) > .02).any())


def battery_seat(body, pack):
    """The two children of LDraw 95646c01.dat share their axes."""
    return (np.allclose(body[:3, :3], pack[:3, :3], atol=1e-6, rtol=0)
            and np.allclose(body[:3, 3] + 90 * body[:3, 1], pack[:3, 3], atol=.001, rtol=0))


def welds(R):
    """Pairs of parts that hold together without a pin: tyre on rim, ball in socket, track, towball link."""
    out = []
    boxes = [g.bounds(p, t) for _, _, p, _, t in R]
    touch = lambda a, b: (np.minimum(boxes[a][1], boxes[b][1]) - np.maximum(boxes[a][0], boxes[b][0]) > -2).all()
    titles = [title(p) for _, _, p, _, _ in R]
    for i, (_, _, part, _, t) in enumerate(R):
        T = titles[i]
        rims = []
        if re.match(r'(Technic )?Ty?i?re\b|Technic .*Tyre', T):
            rims = [k for k in range(len(R)) if 'Wheel' in titles[k] and 'Tyre' not in titles[k]]
        elif part == '95656':
            out += [(i, k) for k, (_, _, name, _, body) in enumerate(R)
                    if name == '99141c01' and battery_seat(body, t)]
        elif part == '99948':
            rims = [k for k in range(len(R)) if R[k][2].startswith('92911')]
        if rims:
            d, k = min((float(np.linalg.norm(R[k][4][:3, 3] - t[:3, 3])), k) for k in rims)
            if d < 30:
                out.append((i, k))
        if TRACK.search(T):
            out += [(i, k) for k in range(len(R)) if k != i and (TRACK.search(titles[k]) or re.search('Sprocket|Wheel', titles[k])) and touch(i, k)]
        elif re.search(r'Rubber|\bBelt\b|String|Hose|Elastic', T):
            out += [(i, k) for k in range(len(R)) if k != i and touch(i, k)]
        if 'Steering Link' in T:
            out += [(i, k) for k in range(len(R)) if 'Towball' in titles[k] and touch(i, k)]
    return out


def loose_assemblies(path):
    """Map explicitly separate objects in a build plan to their exact placement rows."""
    path = Path(path)
    file = path.with_name('plan.json')
    if not file.is_file():
        return set()
    plan = json.loads(file.read_text(encoding='utf8'))
    if not isinstance(plan, dict) or not plan.get('loose') or path.name != plan.get('source'):
        return set()
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'cad'))
    try:
        from step_plan import part_rows
    finally:
        sys.path.pop(0)
    placed = list(part_rows(path.read_text(encoding='utf8').splitlines()))
    keys = [k for k, _ in placed]
    # A ball stored outside a launcher is a complete object on its own.
    balls = {k for k, line in placed if line.split()[-1] == '54821.dat'}
    positions = {k: i for i, k in enumerate(keys)}
    if len(positions) != len(keys):
        raise ValueError('Duplicate placement in ' + str(path))
    objects, seen = set(), set()
    for ids in plan['loose']:
        single_ball = len(ids) == 1 and ids[0] in balls
        if ((len(ids) < 2 and not single_ball) or len(set(ids)) != len(ids) or seen.intersection(ids)
                or not set(ids) <= positions.keys()):
            raise ValueError('Invalid loose assembly in ' + str(file))
        seen.update(ids)
        objects.add(tuple(sorted(positions[k] for k in ids)))
    return objects


# ---------- 1 joints ----------

def connection_faults(R, path):
    """The strict checker of the CAD tree: loose pins, pins in solid plastic or cross holes, overlapping holes."""
    from connections import issues
    path = Path(path).resolve()
    files = [path.parent.parent.parent / 'joint-exceptions.json']
    name = f'{path.parent.name}/{path.name}'
    model_dir = path.parent.parent if path.parent.name == 'controller' else path.parent
    if path.name == 'model.ldr' and model_dir.parent.name == 'models':
        name = path.relative_to(model_dir.parent).as_posix()
        files.append(model_dir / 'joint-exceptions.json')
    allowed = set()
    for file in files:
        if not file.is_file():
            continue
        for e in json.loads(file.read_text(encoding='utf-8')):
            if e['model'] != name:
                continue
            key = e['finding'], tuple(e['placements'])
            reason = e.get('reason')
            if key in allowed or not isinstance(reason, str) or not reason.strip():
                raise ValueError(f'Duplicate or unexplained exception: {(name, *key)}')
            allowed.add(key)
    what = {'no-hole': 'pin or axle sits in no hole', 'cross-hole': 'round pin end in a cross hole',
            'solid-plastic': 'pin or axle goes through solid plastic', 'crooked': 'pin and hole not in line',
            'overlap': 'holes of two parts overlap'}
    found, known = [], 0
    for kind, ix, text in issues(g.lib, [(s, p + '.dat', t) for _, s, p, _, t in R]):
        key = kind, tuple(int(i) + 1 for i in ix)
        if key in allowed:
            allowed.discard(key)
            known += 1
            continue
        level = 'LOOK' if any(flexible(R[i][2]) for i in ix) else 'FAULT'
        found.append((level, max(R[i][1] for i in ix), f"{' x '.join(ident(R, i) for i in ix)}: {what.get(kind, text)}"))
    found += [('LOOK', None, f'joint-exceptions.json lists {k} {list(p)}, which is no longer found') for k, p in sorted(allowed)]
    return found, known


def wall_faults(R):
    """A straight axle joiner has a wall in its middle: an axle goes in only from each end."""
    out = []
    for j, (_, step, part, _, t) in enumerate(R):
        if not re.match(r'59443|6538', part):
            continue
        middle, along = t[:3, 3], t[:3, 2]
        for a, (_, other, axle, _, placed) in enumerate(R):
            if not title(axle).startswith('Technic Axle ') or not g.lib.male(axle + '.dat'):
                continue
            ends = [placed[:3, :3] @ e + placed[:3, 3] - middle for e in g.lib.pin_axis(axle + '.dat')]
            reach = [e @ along for e in ends]
            if min(reach) < -2 and max(reach) > 2 and all(np.linalg.norm(e - r * along) < 1 for e, r in zip(ends, reach)):
                out.append(('FAULT', max(step, other), f'{ident(R, a)} x {ident(R, j)}: the axle runs through the wall in the middle of the joiner'))
    return out


def collar_faults(R):
    """The collar of a pin rests on the face of a hole. Inside one, the pin is drawn at the wrong depth.

    Such a pin shares only about 250 LDU3 with the part, far below VOLUME, so look at the collar itself.
    """
    from joints import joints
    index = {r[0]: i for i, r in enumerate(R)}
    out = []
    for j in joints(R):
        collars = [(m.start() + m.end()) / 2 for m in re.finditer('c+', j['k'])]
        for h in j['holes']:
            a, b = index[j['male']], index[h['hole']]
            if g.lib.male(R[b][2] + '.dat') or not any(h['lo'] + 1.5 < c < h['hi'] - 1.5 for c in collars):
                continue
            # The library reads the holes of thin beams and some gears longer than they are.
            shared = g.shared((R[a][2], R[a][4]), (R[b][2], R[b][4]))
            if shared and shared[0] >= COLLAR:
                out.append(('FAULT', max(R[a][1], R[b][1]), f'{ident(R, a)} x {ident(R, b)}: the collar of the pin lies inside the hole'))
    return out


def volume_faults(R):
    B = np.array([g.bounds(p, t) for _, _, p, _, t in R])
    low, high = B[:, 0], B[:, 1]
    track = [bool(TRACK.search(title(p))) for _, _, p, _, _ in R]

    def pairs(a, others, A, part):
        near = (np.minimum(A[1], high[others]) - np.maximum(A[0], low[others]) >= 3).all(1)
        for b in others[near]:
            if track[a] and track[b]:  # neighbouring links overlap in the library itself
                continue
            # The pack clips intersect the housing in LDraw's own shortcut.
            # Exclude this internal seam only at the exact factory transform.
            other = R[b][2]
            if ((part, other) == ('99141c01', '95656') and battery_seat(R[a][4], R[b][4])
                    or (part, other) == ('95656', '99141c01') and battery_seat(R[b][4], R[a][4])):
                continue
            h = g.shared((part, R[a][4]), (R[b][2], R[b][4]))
            if h and h[0] >= CLOSE:
                yield int(b), int(h[0])

    hits = []  # (volume, a, b, note)
    for a in range(len(R)):
        hits += [(v, a, b, '') for b, v in pairs(a, np.arange(a + 1, len(R)), B[a], R[a][2])]
    for a, (_, _, part, _, t) in enumerate(R):  # the EV3 also has to fit with the other battery
        if part in BRICKS or part == '99141c01':
            other = BRICKS[1] if part == BRICKS[0] else BRICKS[0]
            there = {a} | {x for _, i, j, _ in hits if a in (i, j) for x in (i, j)}
            if part == '99141c01':
                there.update(i for i, (_, _, p, _, pack) in enumerate(R)
                             if p == '95656' and battery_seat(t, pack))
            rest = np.array([b for b in range(len(R)) if b not in there], int)
            name = 'rechargeable battery' if other == BRICKS[1] else 'AA cover'
            hits += [(v, a, b, f', only with the {name}') for b, v in pairs(a, rest, g.bounds(other, t), other)]
    out = []
    for v, a, b, note in sorted(hits, reverse=True):
        level = 'LOOK' if v < VOLUME or note or flexible(R[a][2]) or flexible(R[b][2]) else 'FAULT'
        out.append((level, max(R[a][1], R[b][1]), f'{ident(R, a)} x {ident(R, b)}: share {v} LDU3{note}'))
    return out


def motor_bearings(R):
    """The two halves of 99617c01 reflect across local X, so its axle has no preferred end."""
    for i, (_, _, part, _, case) in enumerate(R):
        if part != '99550c01':
            continue
        matches = [j for j, (_, _, hub, _, rotor) in enumerate(R)
                   if hub == '99617c01'
                   and np.linalg.norm(case[:3, 3] - rotor[:3, 3]) < .01
                   and min(np.linalg.norm(case[:3, 0] - sign * rotor[:3, 0])
                           for sign in (1, -1)) < .001]
        if len(matches) == 1:
            yield i, matches[0]


def graph_faults(R, path=None):
    """Floating parts, and beams, frames or panels that hang on a single pin or axle line."""
    from joints import joints
    N = len(R)
    index = {r[0]: i for i, r in enumerate(R)}
    male = [bool(g.lib.male(p + '.dat')) for _, _, p, _, _ in R]
    J = []  # (male part, hole part, point, axis, keyed)
    for j in joints(R):
        for h in j['holes']:
            keyed = h['mk'].count('x') * 2 > len(h['mk']) and h['fk'].count('x') * 2 > len(h['fk'])
            J.append((index[j['male']], index[h['hole']], j['A'], j['u'], keyed))
    stuck_on = welds(R)

    E = collections.defaultdict(set)
    for a, b in [(m, h) for m, h, *_ in J] + stuck_on + list(motor_bearings(R)):
        E[a].add(b); E[b].add(a)
    seen, groups = set(), []
    for i in range(N):
        if i in seen:
            continue
        todo, group = [i], [i]
        seen.add(i)
        while todo:
            for y in E[todo.pop()] - seen:
                seen.add(y); todo.append(y); group.append(y)
        groups.append(sorted(group))
    # A load alongside a robot is a separate connected component. A split load
    # or an accidental link to the robot must still fail.
    separate = loose_assemblies(path) if path is not None else set()
    missing = separate.difference(map(tuple, groups))
    groups = [group for group in groups if tuple(group) not in separate]
    groups.sort(key=len, reverse=True)
    out = []
    for obj in sorted(missing):
        out.append(('FAULT', R[obj[0]][1], 'Expected a separate assembly of ' +
                    ', '.join(ident(R, i) for i in obj)))
    if not groups:
        out.append(('FAULT', None, 'No main assembly remains'))
    for group in groups[1:]:
        if all(R[i][2] in HANDHELD for i in group):
            continue
        if len(group) == 1 and R[group[0]][2].startswith('6589') and any(r[2].startswith('62821') for r in R):
            continue  # The gear on the stud inside a differential case.
        what = 'floats, joined to nothing' if len(group) == 1 else f'{len(group)} parts joined only to each other'
        level = 'LOOK' if all(flexible(R[i][2]) for i in group) else 'FAULT'
        out.append((level, min(R[i][1] for i in group),
                    f"{', '.join(ident(R, i) for i in group[:4])}{' ...' if len(group) > 4 else ''}: {what}"))

    # Bodies: everything but plain pins and axles. A pin with a hole that is used (87082) is a body too.
    bodies = [i for i in range(N) if not male[i]] + sorted({h for _, h, *_ in J if male[h]})
    is_body = set(bodies)
    top = list(range(N))

    def find(i):
        while top[i] != i:
            top[i] = top[top[i]]
            i = top[i]
        return i

    def union(a, b):
        top[find(a)] = find(b)

    for a, b in stuck_on:
        union(a, b)
    links = collections.defaultdict(dict)  # one pin, axle or moulded peg -> {body: keyed}
    where = {}
    for m, h, point, axis, keyed in J:
        key = (m, tuple(np.round(axis, 2)), tuple(np.round(point, 0)))
        where[key] = (point, axis, m)
        links[key][h] = links[key].get(h, False) or keyed
        if m in is_body:  # a peg moulded on a connector, or a pin that has a hole itself
            links[key][m] = True if male[m] else links[key].get(m, False)

    def same_line(a, b):
        return abs(a[1] @ b[1]) > .999 and np.linalg.norm(np.cross(a[0] - b[0], b[1])) < 1

    def between():
        """{(group, group): [distinct lines]} and, per pair, whether one axle keys both."""
        lines, locked = collections.defaultdict(list), set()
        for key, on in links.items():
            roots = collections.defaultdict(bool)
            for body, keyed in on.items():
                roots[find(body)] |= keyed
            for a in roots:
                for b in roots:
                    if a < b:
                        if not any(same_line(where[key], where[k]) for k in lines[a, b]):
                            lines[a, b].append(key)
                        if roots[a] and roots[b]:
                            locked.add((a, b))
        return lines, locked

    while True:  # join what cannot move against each other: two lines, or one keyed axle
        lines, locked = between()
        merge = [pair for pair, ls in lines.items() if len(ls) >= 2 or pair in locked]
        if not merge:
            break
        for a, b in merge:
            union(a, b)
    size = collections.Counter(find(i) for i in bodies)
    main = max(size, key=size.get) if size else None
    for root in size:
        if root == main:
            continue
        mine = []
        for (a, b), ls in lines.items():
            if root in (a, b):
                for k in ls:
                    if not any(same_line(where[k], where[m]) for m in mine):
                        mine.append(k)
        members = [i for i in bodies if find(i) == root]
        beams = [i for i in members if BODY_TITLE.match(title(R[i][2]))]
        if len(mine) != 1 or not beams:
            continue
        what = ident(R, beams[0]) + (f' and {len(members) - 1} fixed to it' if len(members) > 1 else '')
        out.append(('LOOK', R[beams[0]][1], f'{what}: can turn or slide, held only on the line of {ident(R, where[mine[0]][2])}'))
    return out


def check_joints(path, volume=True):
    R = rows(path)
    found, known = connection_faults(R, path)
    found += wall_faults(R)
    found += collar_faults(R)
    found += graph_faults(R, path)
    if volume:
        found += volume_faults(R)
    found.sort(key=lambda f: f[0] != 'FAULT')
    notes = ([f'{known} documented exception' + 's' * (known > 1)] if known else []) + ([] if volume else ['shared volume not checked'])
    return ', '.join(notes), found


# ---------- 2 insertion ----------

def check_insertion(path, table_steps):
    from insert2 import run2
    R = rows(path)
    part = {r[0]: r[2] for r in R}
    matrix = {r[0]: r[4] for r in R}
    brick = min((r[1] for r in R if r[2] in BRICKS), default=None)
    # The rechargeable battery is the larger one, so a step that passes with it passes with both.
    out = run2(path, BRICKS[1] if brick else None, table=set(table_steps))
    stuck_with_brick = {r['step'] for r in out if r['stuck'] and brick and r['step'] >= brick}
    plain = {r['step']: r for r in run2(path, BRICKS[0], only=stuck_with_brick, table=set(table_steps))} if stuck_with_brick else {}

    say = lambda ids: ', '.join(f'#{i} {part[i]}' for i in ids[:5]) + (f' and {len(ids) - 5} more' if len(ids) > 5 else '')
    hard, soft, units = [], [], []
    for r in out:
        step, stuck, note = r['step'], r['stuck'], ''
        if not stuck:
            continue
        if step in plain:
            if plain[step]['stuck']:
                r, stuck = plain[step], plain[step]['stuck']
            else:
                note = ' (only with the rechargeable battery)'
        if r['table']:
            units.append(step)
        elif r['loose']:
            earlier = f'step {step - 1}' if r['loose'] == 1 else f'steps {step - r["loose"]}-{step - 1}'
            soft.append(('LOOK', step, f'{say(stuck)}: only goes in while the parts of {earlier} are still loose{note}'))
        elif r['apart']:
            soft.append(('LOOK', step, f'{say(stuck)}: only goes in if steps {r["apart"]}-{step} are built apart from the model{note}'))
        else:
            why, blockers = 'the pins and holes leave no direction', []
            if r['best']:
                b = r['best'][0]
                blockers = list(b['hits'])
                why = f'best try {b["way"]}: #{b["hits"][0]} runs into #{b["hits"][1]} {part[b["hits"][1]]} after {b["at"]} LDU'
            doubts = []
            if any(flexible(part[i]) for i in stuck + blockers):
                doubts.append('a flexible part')
            if any(tilted(matrix[i]) for i in stuck + blockers):
                doubts.append('a tilted part')
            if doubts:
                note += f' (may be false: {" and ".join(doubts)})'
            level = 'LOOK' if note else 'FAULT'
            (hard if level == 'FAULT' else soft).append((level, step, f'{say(stuck)}: no straight way in; {why}{note}'))
    from guidefiles import numbered
    return f'taken as built apart from the model: steps {numbered(units)}' if units else '', hard + soft


# ---------- 3 hole names ----------

def check_holes(path, english):
    """Hole numbers in the English step texts against the joints that each step closes."""
    from holetext import claims, rowsets
    from connections import placed
    from pull import joints
    R = rows(path)
    flat = [[p, c, t[:3, 3].tolist(), t[:3, :3].ravel().tolist()] for _, _, p, c, t in R]
    every = list(joints(g.lib, flat))
    out, right, unsure = [], 0, set()
    for k, text in enumerate(english, 1):
        wanted = list(claims(text))
        if not wanted:
            continue
        before = sum(r[1] < k for r in R)
        upto = sum(r[1] <= k for r in R)
        if upto == before:  # a step that only joins units, nothing to compare with
            unsure.add(k)
            continue
        closed = [j for j in every if max(j[0], j[1]) < upto]

        def used_holes(first):
            """(part, row length, holes with a joint closed after `first` parts), counted from either end"""
            used = {}
            for male, hole, _, _, socket in closed:
                if max(male, hole) >= first:
                    used.setdefault(hole, []).append(np.mean(socket, 0))
            sets = []
            for i, points in used.items():
                for run in rowsets(g.lib, R[i][2] + '.dat'):
                    world = placed(np.array(run), R[i][4])
                    hit = sorted({int(d.argmin()) + 1 for p in points if (d := np.linalg.norm(world - p, axis=1)).min() < 11})
                    if hit:
                        sets += [(R[i][2], len(run), hit), (R[i][2], len(run), sorted(len(run) + 1 - h for h in hit))]
            return sets

        sets = used_holes(before)
        with_last = used_holes(sum(r[1] < k - 1 for r in R))  # an axle put through a step earlier
        # Frames, motors and the EV3 have no single row of holes to count along.
        uncounted = any(UNCOUNTED.search(title(R[h][2])) for m, h, *_ in closed if max(m, h) >= before)
        fits = lambda sets, numbers: [s for s in sets if {x or s[1] for x in numbers} <= set(s[2])]
        for phrase, numbers in wanted:
            if re.search(r'every\s+(\w+\s+)?' + re.escape(phrase), text.lower()):
                continue  # "every second hole" names no hole
            if fits(sets, numbers) or fits(with_last, numbers):
                right += 1
            elif uncounted:
                unsure.add(k)
            else:
                near = sorted({f'{p} holes {",".join(map(str, hit))} of {size}' for p, size, hit in sets})
                new = ', '.join(ident(R, i) for i in range(before, upto) if not g.lib.male(R[i][2] + '.dat'))
                out.append(('LOOK', k, f'"{phrase}" fits no beam here; joints of this step: {"; ".join(near[:3]) or "none on a row of holes"}'
                            + (f' (new: {new})' if new else '')))
    summary = f'{right} hole names fit'
    if unsure:
        summary += f', {len(unsure)} steps to read by eye'
    return summary, out
