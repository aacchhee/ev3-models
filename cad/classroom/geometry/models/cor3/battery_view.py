"""Draw the last section, which takes the EV3 off to change AA batteries.

`apart` in plan.json names the pieces that come off in a step, how far they are drawn
from their place and the green arrows. The arrows point the way the pieces go.
"""
import numpy as np
from PIL import Image, ImageDraw

EV3 = 161
# The ports on each end of the EV3 and the side from which the plugs are drawn.
ENDS = [(('tool', 'left', 'right'), [-.35, -.75, 1]), (('touch', 'colour'), [.35, -.75, -1])]


def with_lid(items):
    """Show the EV3 with the lid for AA batteries in place of the rechargeable pack."""
    _, colour, matrix = items[EV3]
    return {**items, EV3: ('95646', colour, matrix)}


def moved(items, spec):
    return [(*items[i], np.array(spec['offset'], float)) for i in spec['parts']]


def opened(items):
    """The EV3 lies on its screen. Its lid is lifted off."""
    from assembly import lib, rotation, shift
    _, colour, matrix = items[EV3]
    over = rotation(180, 'z', matrix[:3, 3]) @ matrix
    lid = next(m for name, m in lib.refs('95646.dat') if name == '99143.dat')
    lift = np.array([0, -150, 0], float)
    seat = over @ lid
    # From the two slots in the near wall up to the two clips of the lid.
    slots = [(seat @ [80, -34, z, 1])[:3] for z in (-50, 50)]
    arrows = [(slot, slot + lift * .93) for slot in slots]
    return [('99141c01', colour, over, np.zeros(3)), ('99143', 71, seat, lift)], arrows


def unplugged(routes, items):
    """Both ends of the EV3 with every plug pulled straight out of its port."""
    import draw
    from assembly import shift
    from leads import lead, profile
    from flat_cable import surface

    width, height = 560, 380
    panel = Image.new('RGB', (2 * width + 10, height), 'white')
    for n, (names, eye) in enumerate(ENDS):
        camera = draw.camera(eye)
        poses = [lead(routes, name, items)[1][1] for name in names]
        middle = np.mean([pose[:3, 3] + 25 * pose[:3, 2] for pose in poses], axis=0)
        scale = 2.5
        corner = (camera @ middle)[:2] - np.array([width, height]) / (2 * scale)
        scene, marks = [(*items[EV3], False)], []
        for name, pose in zip(names, poses):
            colour = routes[name]['colour']
            out = pose[:3, 2] * 62
            _, rings = profile(lead(routes, name, items))
            # Follow the lead from its plug until the whole ribbon has left the frame.
            flat = ((rings[::-1] + out) @ camera.T)[..., :2] - corner
            outside = np.all((flat < 0) | (flat > np.array([width, height]) / scale), axis=1).any(axis=1)
            neck = surface(rings[-outside.argmax() - 1:] if outside.any() else rings)
            label = 'unplugged-' + name
            draw.TUBE[label + '.dat'] = neck, np.full(len(neck), 16)
            scene += [('933c01', colour, shift(*out) @ pose, True),
                      (label, colour, shift(*out), True)]
            marks.append((pose, colour, routes[name]['port']))
        pixels, _ = draw.raster(scene, eye, width, height, (*corner, scale), 2)
        tile = Image.fromarray(pixels.astype('uint8'))
        pen = ImageDraw.Draw(tile)
        for pose, colour, port in marks:
            a, b = [((camera @ (pose[:3, 3] + pose[:3, 2] * z))[:2] - corner) * scale for z in (-14, 34)]
            along = (b - a) / np.linalg.norm(b - a)
            side = np.array([-along[1], along[0]])
            pen.line((tuple(a), tuple(b - 8 * along)), width=9, fill='white')
            pen.line((tuple(a), tuple(b - 8 * along)), width=6, fill=draw.GREEN)
            pen.polygon([tuple(b), *(tuple(b - 18 * along + h * side) for h in (-10, 10))], fill=draw.GREEN)
            x, y = a - 30 * along
            pen.rounded_rectangle((x - 22, y - 22, x + 22, y + 22), 10, fill='#' + draw.PAL[colour])
            pen.text((x, y), port, font=draw.F(30), fill='white', anchor='mm')
        panel.paste(tile, (n * (width + 10), 0))
    return panel
