"""State and draw the last section, which opens the battery lid on the finished robot.

The section adds no part to the build. plan.json holds it under batteries, apart from the
building steps. Each step names what is already off, what moves and where the EV3 is.
"""
import numpy as np
from PIL import Image, ImageDraw

import leads
from leads import draw

BRICK, PACK, LID = 205, 283, '99143'


def place(plan, name):
    """Where the EV3 is held or laid down, as a movement from its seat on the robot."""
    return np.reshape(plan['batteries']['places'][name], (4, 4)) if name else np.eye(4)


def lead(plan, parts, name):
    """Arguments of leads.lead for a cable of the finished robot or of this section."""
    extra = plan['batteries']['routes']
    if name not in extra:
        return name, plan['routes'][name], parts
    route = dict(extra[name])
    if at := route.pop('at', None):
        route['brick'] = place(plan, at)
    # Cables that stay plugged in at both ends keep the name of their port.
    return name if name.endswith('-rest') else name[0], route, parts


def state(plan, parts, step):
    """Parts that stay in place, and the parts that move with their poses, before and after."""
    gone = {k for s in plan['batteries']['steps'] for k in s.get('off', []) if s['id'] in step.get('after', [])}
    unit = {k: parts[k] for k in step.get('off', [])}
    fixed = {k: v for k, v in parts.items() if k not in gone and k not in unit}
    # Under the EV3 sits the lid for AA batteries instead of the rechargeable battery.
    for group in (fixed, unit):
        if PACK in group:
            colour = group.pop(PACK)[1]
            group[PACK] = (LID, colour, parts[BRICK][2] @ leads.g.shift(0, 90, 0))
    return fixed, unit


def number(plan, name):
    """Printed number of a step of this section."""
    ids = [s['id'] for s in plan['batteries']['steps']]
    return len(plan['steps']) + 1 + ids.index(name)


def rows(plan):
    """Reader entries after the building steps, without a parts tray or a LEGO page."""
    return [dict(text=['\n'.join(t) for t in s['text']], parts='', optional=1, page=0,
                 **({'detail': 1} if 'plugs' in s else {})) for s in plan['batteries']['steps']]


def wires(plan, parts, step):
    """Cables to unplug or move in colour, all others pale."""
    draw.PAL[907] = '97acbd'
    bold = step.get('unplug', []) + step.get('move', [])
    out = []
    for name in step['cables']:
        key, route, _ = spec = lead(plan, parts, name)
        out.append(((*spec, np.zeros(3)), route['colour'] if name in bold else 907))
    return out


def plugs(view, parts, dest, plan, W, H):
    """Show plugs on their way out of the EV3. The arrows start at the sockets. Others stay in, pale."""
    draw.PAL[907] = '97acbd'
    draw.coloured.cache_clear()
    items, arrows, ends = [], [], []
    for i, key in enumerate(view['ports']):
        route = plan['routes'][key]
        pose = leads.ends(key, route, parts)[1]
        out = pose[:3, 2]
        name = leads.register(f'plug{i}', (key, route, parts), 1, view['pull'])
        items.append((name, route['colour'], np.eye(4), np.zeros(3)))
        # From the socket mouth to just before the tip of the housing.
        arrows.append((pose[:3, 3] + 4 * out, pose[:3, 3] + (view['pull'] - 27) * out))
        ends += [pose[:3, 3] - 12 * out, pose[:3, 3] + (view['pull'] + 40) * out]
    stay = [(leads.register(f'stay{key}', (key, plan['routes'][key], parts), 1), 907, np.eye(4))
            for key in view.get('stay', [])]
    flat = np.array(ends) @ draw.camera(view['eye']).T
    lo, hi = flat[:, :2].min(0) - view['margin'], flat[:, :2].max(0) + view['margin']
    return draw.step(dest, None, [*parts.values(), *stay], items, view['eye'], boxparts=[],
                     focus=(lo, hi), arrows=arrows, W=W, H=H, tags=view['tags'])


def detail(step, parts, dest, plan):
    """The two rows of ports side by side."""
    W, H = 640, 560
    sheet = Image.new('RGB', (2*W + 30, H + 24), 'white')
    for i, view in enumerate(step['plugs']):
        sheet.paste(plugs(view, parts, dest, plan, W, H), (12 + i*(W + 6), 12))
    pen = ImageDraw.Draw(sheet)
    pen.line((W + 15, 24, W + 15, H), fill=(201, 216, 229), width=3)
    pen.rounded_rectangle((2, 2, sheet.width-3, sheet.height-3), 14, outline=(120, 200, 165), width=4)
    sheet.save(dest, quality=91, method=4)


def ways(fixed, unit, offset, gap):
    """One arrow for each pin that leaves its hole, outwards. Its head stops in front of the unit."""
    both = [*fixed.values(), *unit.values()]
    table = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in both]
    path = [(list(range(len(fixed), len(both))), offset)]
    out = np.array(offset) / np.linalg.norm(offset)
    return [(np.array(b), np.array(a) - gap * out) for a, b in draw._p.pull(leads.g.lib, table, path)[1]]


def picture(plan, parts, step, dest):
    """Units on the move in full colour, the rest of the robot pale."""
    n = number(plan, step['id'])
    draw.tube = leads.register
    draw.coloured.cache_clear()
    fixed, unit = state(plan, parts, step)
    options = dict(W=step.get('width', 1100), H=880, boxparts=[], cables=wires(plan, parts, step),
                   tags=step.get('tags', []))
    arrows = [(np.array(a, float), np.array(b, float)) for a, b in step.get('arrows', [])]
    if 'pull' in step:
        offset = np.array(step['pull'], float)
        items = [(*p, offset) for p in unit.values()]
        arrows += [(b, a) if step.get('back') else (a, b) for a, b in ways(fixed, unit, offset, step['gap'])]
    else:
        at = place(plan, step.get('to'))
        items = [(p, c, at @ m, np.zeros(3)) for p, c, m in unit.values()]
    if step.get('lift'):
        # The open lid stands straight above its place.
        up = np.array([0, -step['lift'], 0], float)
        items = [(p, c, m, v + up) if p == LID else (p, c, m, v) for p, c, m, v in items]
    image = draw.step(dest, n, list(fixed.values()), items, step['eye'], arrows=arrows,
                      **options, **({'focus': 'new'} if step.get('near') else {}))
    if step.get('near'):
        whole = [(*p, False) for p in fixed.values()]
        whole += [(p, c, leads.g.shift(*v) @ m, True) for p, c, m, v in items]
        small = draw.straight(whole, step['eye'], 400, 330)
        if not draw.inset(image, small, np.any(np.asarray(image) < 252, axis=2)):
            # Give the whole robot a column of its own beside the close view.
            sheet = Image.new('RGB', (image.width + 440, image.height), 'white')
            sheet.paste(image)
            sheet.paste(small, (image.width + 20, 130))
            ImageDraw.Draw(sheet).rounded_rectangle((image.width + 16, 126, image.width + 424, 464), 14,
                                                    outline=(120, 200, 165), width=4)
            image = sheet
    return image


def render(folder, plan, parts, n, finish):
    """Write picture n and its detail."""
    step = plan['batteries']['steps'][n - len(plan['steps']) - 1]
    if 'plugs' in step:
        draw.tube = leads.register
        detail(step, parts, folder / f'{n}-d.webp', plan)
    dest = folder / f'{n}.webp'
    picture(plan, parts, step, dest).save(dest, quality=91, method=4)
    finish(dest)
    print(n, step['id'], flush=True)
