"""Change AA batteries. The EV3 leaves with the upright and the brace on the touch sensor's side."""
import numpy as np
from PIL import Image, ImageDraw

import assembly as g
import wiring

# The EV3 with its pin, then the upright, then the brace with its spacer and pins.
UNIT = (45, 46, 48, 50, 51, 52, 53, 54, 55)
SENSOR = 63
# The pins reach 20 LDU into the EV3, the upright and the frame. The pictures leave more room.
PINS, ASIDE, OUT = 24, 56, 190
UNPLUG = 40
# The top of the table, and the middle of the EV3 on it with the outputs towards the robot.
TABLE = 110
SCREEN = 19
LYING = [230, TABLE-SCREEN, -430]
LID = 110


def places():
    """Where the EV3 is in each picture, as a move from its place in the robot."""
    aside = g.shift(ASIDE, 0, 0)
    seat = wiring.placed()[45][1]
    lying = np.eye(4)
    lying[:3, :3] = np.diag([-1., -1., 1.])
    lying[:3, 3] = LYING
    return {'unplug': np.eye(4), 'aside': aside, 'out': g.shift(*(-OUT*wiring.AXIS)) @ aside,
            'table': lying @ np.linalg.inv(seat)}


def leads(plan, place):
    """The four leads at their real length. Only lead 3 is loose."""
    result = {}
    for name in ('touch', 'colour', 'drive', 'feeder'):
        spec = plan['routes'][name]
        points = plan['batteryRoutes'][place].get(name)
        if points:
            fixed = {'colour', 'port', 'stock'} | (set() if name == 'colour' and place != 'unplug' else {'device'})
            spec = {**{k: v for k, v in spec.items() if k in fixed}, 'points': points}
        pulled = UNPLUG if place == 'unplug' and name == 'colour' else 0
        result[name] = wiring.Lead(spec, dy=pulled, brick=places()[place]), spec['colour']
    return result


def scene(parts, plan, place, lid=0):
    """The finished robot with the EV3 in colour. It has the AA lid on, or raised above its bay."""
    from insets import ribbon
    move, items = places()[place], []
    for i, (p, c, m) in parts.items():
        if i < 33:
            continue
        if i == 45:
            items.append(('99141c01', c, move @ m, True))
            items.append(('99143', 71, move @ m @ g.shift(0, 90+lid, 0), True))
        else:
            items.append((p, c, move @ m if i in UNIT else m, i in UNIT or (i == SENSOR and place == 'unplug')))
    for name, (lead, colour) in leads(plan, place).items():
        items.append((ribbon(f'{place}-{name}', lead), colour, np.eye(4), True))
    return items


# The middle of the picture, the scale, the size and an arrow from start to end.
FRAMED = 1460, 830
BESIDE = 1030, 830
VIEWS = {
    'battery-lead': ('unplug', [20, -40, -200], 1.75, BESIDE, ([-170, -5, -286], [-170, 55, -286])),
    'battery-aside': ('aside', [60, -60, -200], 2, FRAMED, ([225, -120, -240], [315, -120, -240])),
    'battery-out': ('out', [60, -55, -230], 1.45, FRAMED, ([56, -42, -471], [56, -102, -551])),
    'battery-lid': ('table', [150, 15, -330], 1.65, FRAMED, ([360, 0, -430], [360, -90, -430])),
    'battery-back': ('out', [60, -70, -230], 1.3, BESIDE, ([56, -102, -551], [56, -42, -471])),
}


def view(parts, plan, place, eye, centre, scale, size, ends):
    from treads import arrow, panel
    image, point = panel(scene(parts, plan, place, LID if place == 'table' else 0), eye, centre, scale, *size)
    start, end = (np.array(point(v)) for v in ends)
    arrow(ImageDraw.Draw(image), *start, *(end-start))
    return image


def cards(parts, plan, spec):
    """Close-ups beside the picture, the first one on top."""
    from insets import connector, through_frame
    if spec['id'] == 'battery-lead':
        both = connector(parts, plan, 'colour', 1, spec['eye'], unplug=True)
        return [both.crop((x, 0, x+392, both.height)) for x in (4, 404)]
    if spec['id'] == 'battery-back':
        # Lead 3 goes in first. At the end the EV3 slides back onto its pins.
        card = through_frame(parts, plan)
        eye = next(s['eye'] for s in plan['steps'] if s['id'] == 'battery-aside')
        return [card.resize((392, card.height*392//card.width), Image.LANCZOS),
                view(parts, plan, 'aside', eye, [115, -40, -200], 1.05, (392, 330), ([290, -120, -240], [220, -120, -240]))]
    return []


def picture(parts, plan, number, spec):
    import draw
    place, centre, scale, size, ends = VIEWS[spec['id']]
    page = Image.new('RGB', (1500, 1000), 'white')
    ink = ImageDraw.Draw(page)
    ink.text((36, 22), str(number), font=draw.F(84), fill=draw.DARK)
    tiles = [(20, 150, view(parts, plan, place, spec['eye'], centre, scale, size, ends))]
    y = 150
    for card in cards(parts, plan, spec):
        tiles.append((1480-card.width, y, card))
        y += card.height+30
    for x, y, tile in tiles:
        page.paste(tile, (x, y))
        ink.rounded_rectangle((x-4, y-4, x+tile.width+4, y+tile.height+4), 14, outline=(120, 200, 165), width=4)
    return page
