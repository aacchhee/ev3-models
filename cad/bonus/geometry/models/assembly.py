"""Shared placement helpers. Each generator still exports a complete, flat LDraw file."""
from math import cos, sin, radians


def basis(code):
    """Three local axes in world coordinates. Uppercase denotes a negative direction."""
    columns = [[(1 if k.islower() else -1) * int(k.lower() == c) for c in 'xyz'] for k in code]
    return sum(zip(*columns), ())


def tilt(code, degrees):
    """Pitch the assembly around its transverse X axis."""
    c, s = cos(radians(degrees)), sin(radians(degrees))
    m = basis(code) if isinstance(code, str) else code
    return (*m[:3], *(c*a - s*b for a, b in zip(m[3:6], m[6:])),
            *(s*a + c*b for a, b in zip(m[3:6], m[6:])))


def part(rows, number, color, x, y, z, orientation='xyz'):
    matrix = basis(orientation) if isinstance(orientation, str) else orientation
    a,b,c,d,e,f,g,h,i = matrix
    assert abs(a*(e*i-f*h) + b*(f*g-d*i) + c*(d*h-e*g) - 1) < 1e-7, (number, orientation)
    values = ' '.join(f'{v:.6f}'.rstrip('0').rstrip('.') if abs(v) > 1e-6 else '0'
                      for v in (x, y, z, *matrix))
    line = f'1 {color} {values} {number}.dat'
    assert line not in rows
    rows.append(line)


def detail(details, steps, eye, start=None):
    """Picture the current step as built so far. Parts added since its last picture are new.

    By default only the parts of this step show. start is the number of parts to leave out
    from the front of the model instead, or a list of the #n to show in pale.
    """
    end = sum(len(step[3]) for step in steps)
    base = end - len(steps[-1][3])
    views = details.setdefault(len(steps), [])
    first = views[-1][-1] if views else base
    if views and first == end:  # The same additions from another side.
        first = views[-1][-2]
    pale = [n-1 for n in start] if isinstance(start, list) else range(base if start is None else start, first)
    views.append((eye, pale, first, end))


def again(model, step, eye, zoom=0, close=0, source=''):
    """Show a finished step of this model, its globals(), from one more side with the same way up.

    source is the letter of the picture whose parts, pulls and arrows it repeats, the main one when left out.
    zoom frames the coloured parts, close only the arrows and marks. See bonus.py.
    """
    steps, tables = model['STEPS'], [model[name] for name in ('PULL', 'ARROWS')]
    count = lambda n: sum(len(done[3]) for done in steps[:n])
    views = model['DETAILS'].setdefault(step, [])
    old, new = f'{step:02}{source}', f'{step:02}'+'abcd'[len(views)]
    for table in tables:
        if old in table:
            table[new] = list(table[old])
    for name, margin in (('ZOOM', zoom), ('CLOSE', close)):
        if margin:
            model[name][new] = margin
    main, *span = views['abcd'.index(source)] if source else (
        steps[step-1][4], range(count(model['FOCUS'].get(step, 1)-1), count(step-1)), count(step-1), count(step))
    views.append(([*eye[:3], *main[3:]], *span))


def section(table, step, axis, *show, eye=(0, -1, 0), **options):
    """Cut the parts #show open along axle #axis in the last picture of a finished step. The first lies behind."""
    table.setdefault(step, []).append(dict(axis=axis, show=show, eye=list(eye), **options))


# For 43093 the first letter gives the axle direction. The round pin faces the opposite way.
black, blue, red, yellow, white, orange, grey, dark = 0, 1, 4, 14, 15, 25, 71, 72


def nxt_motor(part, side):
    part(53787, white, side*60, 0, 0, 'XYz')


def outer_bearing(part, side):
    part(32523, dark, side*120, 0, 0, 'zxy')
    part(2780, black, side*110, -20, 0)


def driven_wheel(part, side, distance=158, height=0, depth=0, rim=grey):
    part(56145, rim, side*distance, height, depth, 'zyX' if side == 1 else 'Zyx')
    part(44309, black, side*distance, height, depth, 'Zyx')
