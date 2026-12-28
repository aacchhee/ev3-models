"""Make the last inspection panels directly from the seated H25 parts."""
from PIL import Image, ImageDraw
import draw


def checks(plate, step, pieces):
    scenes = {
        'set-level': [
            ((191, 194, 200, 223, 232, *range(233, 249)), [0, 0, -1], 'A   •   0 kg'),
            ((36, 37, 38, 39, 40, 41, 42), [.36, -1, -.73], '1   •   ON')],
        'first-check': [
            ((36, 37, 38, 39, 40, 41, 42), [.36, -1, -.73], '1   •   ON'),
            ((160, 259, 260, *range(279, 285)), [-1, 0, .32], '3   ≥   32%')],
        'send-only': [
            ((7,), [.1, -1, .04], 'EV3'),
            ((7, 276), [0, -.15, -1], 'PC   •   USB')],
        'clear-path': [
            ((7,), [.1, -1, .04], 'EV3'),
            ((191, 194, 200, 223, 232, *range(233, 249)), [1, -.15, -.21], 'A   •   0 kg')],
        'start-empty': [
            ((7,), [.1, -1, .04], 'EV3'),
            (('C',), None, 'C   •   10°')]
    }
    width, height = plate.size
    out = Image.new('RGB', (width, height + 412 + (88 if step in ("send-only", "clear-path", "start-empty") else 0)), 'white')
    out.paste(plate)
    pen = ImageDraw.Draw(out)
    for i, (ids, eye, text) in enumerate(scenes[step]):
        if ids == (7,):
            view = button_panel(pieces[7], back_only=step != 'start-empty')
        elif ids == ('C',):
            # The first move to expect once the program starts.
            view = first_moves(pieces, 'watch-return', 402)[0]
        else:
            view = draw.straight([(*pieces[k], True) for k in ids], eye, width // 2 - 40, 314)
        x = i * (width // 2)
        out.paste(view, (x + 20, height + 10))
        pen.rounded_rectangle((x + 6, height + 4, x + width // 2 - 6, out.height - 12),
                              14, outline=(120, 200, 165), width=4)
        pen.text((x + width // 4, out.height - 52), text, fill=draw.DARK,
                 font=draw.F(40), anchor='mm')
    return out


def closed(pieces, angle):
    """Solve both jaws for one crank angle. Each link stays two pitches long."""
    import assembly
    import numpy as np

    def place(pivot, end, new_pivot, new_end):
        """Carry one bar from its old pair of joints to the new pair."""
        old, new = [np.arctan2(*(q-p)[1::-1]) for p, q in ((pivot, end), (new_pivot, new_end))]
        return assembly.shift(*(new_pivot-pivot)) @ assembly.rotation(np.degrees(new-old), 'z', pivot)

    centre = pieces[200][2][:3, 3]
    turned = assembly.rotation(angle, 'z', centre)
    out = {k: turned @ pieces[k][2] for k in (199, 200, 201, 232)}
    # Finger, crank pin, finger pin and link. Front pair, then the pair facing the base.
    for finger, first, last, link in ((233, 234, 235, 236), (241, 242, 243, 244),
                                      (237, 238, 239, 240), (245, 246, 247, 248)):
        hinge, crank, joint = [pieces[k][2][:3, 3] * [1, 1, 0] for k in (finger, first, last)]
        moved = (turned @ [*crank, 1])[:3]
        lever, bar = np.linalg.norm(joint-hinge), np.linalg.norm(joint-crank)
        gap = moved-hinge
        reach = np.linalg.norm(gap)
        along = (lever**2 - bar**2 + reach**2) / (2*reach)
        across = np.sqrt(lever**2 - along**2) * np.array([-gap[1], gap[0], 0]) / reach
        ends = [hinge + along*gap/reach + sign*across for sign in (1, -1)]
        end = min(ends, key=lambda p: np.linalg.norm(p-joint))
        out[finger] = place(hinge, joint, hinge, end) @ pieces[finger][2]
        out[link] = place(crank, joint, moved, end) @ pieces[link][2]
        out[first] = assembly.shift(*(moved-crank)) @ pieces[first][2]
        out[last] = assembly.shift(*(end-joint)) @ pieces[last][2]
    return out


def turned(angle):
    """The base swings about the vertical axis through the turntable."""
    import assembly
    return assembly.rotation(-angle, 'y', [0, 0, 0])


# Everything that turns with the turntable, including the second side support and both panels.
ARM = [*range(111, 276), *range(279, 285)]
ABOVE = [0, -1, 0], [0, 0, -1]


def swept(number, pieces, shown, cables, size):
    """Look down on the start pose. The red area must stay clear while the arm swings."""
    import numpy as np
    from scipy.spatial import ConvexHull

    eye, up = ABOVE
    w, h = size
    items = [(*pieces[k], True) for k in shown]
    items += [(draw.tube(f'swept{i}', cable), 906, np.eye(4), True) for i, cable in enumerate(cables)]
    cam = draw.camera(eye, up)
    points = []
    for angle in range(0, 11, 2):
        for k in ARM:
            faces = draw.coloured(pieces[k][0] + '.dat')[0].reshape(-1, 3)
            at = turned(angle) @ pieces[k][2]
            points.append((faces @ at[:3, :3].T + at[:3, 3]) @ cam[:2].T)
    points = np.concatenate(points)
    edge = points[ConvexHull(points).vertices]
    # A hand's width around every pose, with round corners.
    ring = np.array([[np.cos(a), np.sin(a)] for a in np.linspace(0, 2*np.pi, 48, endpoint=False)])
    edge = (edge[:, None] + 90*ring).reshape(-1, 2)
    edge = edge[ConvexHull(edge).vertices]
    lo, hi = draw.frame(items, eye, 0, up)
    lo, hi = np.minimum(lo, edge.min(0)), np.maximum(hi, edge.max(0))
    scale = min((w-40)/(hi[0]-lo[0]), (h-40)/(hi[1]-lo[1]))
    corner = (lo+hi)/2 - np.array([w, h])/(2*scale)
    out = Image.new('RGB', size, 'white')
    pen = ImageDraw.Draw(out)
    pen.polygon([tuple(p) for p in (edge-corner)*scale], fill=(255, 226, 220), outline=(211, 34, 34), width=5)
    colour, covered = draw.raster(items, eye, w, h, (*corner, scale), 2, up)
    alpha = covered.reshape(h, 2, w, 2).mean((1, 3))
    out.paste(Image.fromarray(colour.astype('uint8')), (0, 0), Image.fromarray((255*alpha).astype('uint8')))
    pen.text((36, 22), str(number), font=draw.F(84), fill=draw.DARK)
    return out


def first_moves(pieces, step, height=None):
    """One panel for each move of the empty test. Pale is the start, full colour is after."""
    import assembly
    import numpy as np

    def wrist(angle):
        joint = pieces[249][2][:, 3]
        return assembly.shift(*(assembly.rotation(angle, 'x', pieces[167][2][:3, 3]) @ joint - joint)[:3])

    # The 40-tooth gears 177 and 269 turn with the crank.
    links = [*range(160, 185), *range(186, 261), 269, *range(279, 285)]
    lower, upper = [assembly.rotation(6, 'x', pieces[k][2][:3, 3]) for k in (167, 146)]
    if not np.allclose(upper @ pieces[250][2][:, 3], wrist(6) @ pieces[250][2][:, 3]):
        raise ValueError('Wrist pivots must translate together')

    def dipped(i):
        if i <= 177 or 251 <= i <= 254 or i >= 269:
            return lower
        return wrist(6) if 186 <= i <= 250 else upper

    jaws = closed(pieces, 35)
    # Outer edge of both front fingers, just above the tips.
    tips = [(side, (pieces[k][2] @ [0, 0, 88, 1])[:3]) for side, k in ((1, 241), (-1, 233))]
    base = [k for k in pieces if 7 <= k <= 110 or 276 <= k <= 278]
    tower = [*base, *(k for k in ARM if k not in links)]
    level = {k: pieces[k][2] for k in pieces}
    away = {k: turned(10) @ level[k] for k in ARM}
    down = {k: dipped(k) @ level[k] for k in links}
    arc = [turned(d)[:3, :3] @ [0, -300, -372] for d in np.linspace(0, 10, 21)]
    fall = [(wrist(d) @ [0, -430, -338, 1])[:3] for d in (0, 6)]
    grip = [194, 199, 200, 201, 208, 215, 223, 232, *range(233, 249)]
    side, front = ([-1, 0, 0], [0, -1, 0]), ([0, 0, -1], [0, -1, 0])
    # Label, fixed parts, moving parts before and after, camera with up, height and arrow paths.
    scenes = {
        'watch-return': [
            ('C   •   10°', base, ARM, level, away, ABOVE, 640, [arc]),
            ('C   •   1  ON', base, ARM, away, level, ABOVE, 640, [arc[::-1]])],
        'watch-lift': [
            ('B   •   6°', tower, links, level, down, side, 660, [fall]),
            ('A', grip, jaws, level, jaws, front, 660, [[tip + [s*d, 0, 0] for d in (52, 14)] for s, tip in tips]),
            ('B   •   0°', tower, links, down, level, side, 660, [fall[::-1]])]
    }
    views = []
    for number, (label, still, moving, start, end, (eye, up), h, arrows) in enumerate(scenes[step], 1):
        w, h = 650, height or h
        pale = [(*pieces[k], False) for k in still] + [(*pieces[k][:2], start[k], False) for k in moving]
        solid = [(*pieces[k][:2], end[k], True) for k in moving]
        cam = draw.camera(eye, up)
        lo, hi = draw.frame(pale + solid, eye, 0, up)
        ends = [cam @ p for path in arrows for p in path]
        lo = np.minimum(lo, np.min(ends, axis=0)[:2] - 6)
        hi = np.maximum(hi, np.max(ends, axis=0)[:2] + 6)
        room = h if height else h - 70
        scale = min((w-40)/(hi[0]-lo[0]), (room-30)/(hi[1]-lo[1]))
        corner = (lo+hi)/2 - np.array([w, room])/(2*scale)
        box = (*corner, scale)
        view = Image.fromarray(draw.raster(pale, eye, w, room, box, 2, up)[0].astype('uint8'))
        colour, covered = draw.raster(solid, eye, w, room, box, 2, up)
        alpha = covered.reshape(room, 2, w, 2).mean((1, 3))
        view.paste(Image.fromarray(colour.astype('uint8')), (0, 0),
                   Image.fromarray((255*alpha).astype('uint8')))
        pen = ImageDraw.Draw(view)
        for path in arrows:
            arrow(pen, [((cam @ p)[:2] - corner)*scale for p in path])
        if height:
            views.append(view)
            continue
        out = Image.new('RGB', (w, h), 'white')
        out.paste(view)
        pen = ImageDraw.Draw(out)
        pen.text((w//2, h-36), label, anchor='mm', font=draw.F(40), fill=draw.DARK)
        pen.ellipse((12, 12, 64, 64), fill=draw.DARK)
        pen.text((38, 38), str(number), anchor='mm', font=draw.F(34), fill='white')
        views.append(out)
    return views


def arrow(pen, path):
    """One blue movement arrow with a white edge. Green stays reserved for insertion."""
    import numpy as np

    path = np.array(path)
    tip, heading = path[-1], path[-1]-path[-2]
    heading = heading/np.linalg.norm(heading)
    side = np.array([-heading[1], heading[0]])
    shaft = [p for p in path if (tip-p) @ heading > 14] or [path[0]]
    for ink, edge in (('white', 4), ('#' + draw.PAL[901], 0)):
        pen.line([tuple(p) for p in [*shaft, tip-14*heading]], fill=ink, width=9+2*edge, joint='curve')
        pen.polygon([tuple(p) for p in (tip+edge*heading, tip-24*heading+(14+edge)*side,
                                        tip-24*heading-(14+edge)*side)], fill=ink)


def button_panel(brick, *, back_only=False):
    """Show the stock EV3 keypad upright, looking straight at its face."""
    import draw
    import numpy as np
    from PIL import ImageDraw

    part, colour, _ = brick
    image = draw.straight([(part, colour, np.eye(4), True)], [0, -1, 0], 640, 400, up=(0, 0, 1))
    pen = ImageDraw.Draw(image)
    for name, x, y, dx, ink in [('Back', 253, 200, -1, '#C42B27'), ('Enter', 320, 253, 1, '#077258')]:
        if back_only and name == "Enter":
            continue
        end = 157 if dx < 0 else 481
        pen.ellipse((x-28, y-28, x+28, y+28), width=5, outline=ink)
        pen.line([(x + 28*dx, y), (end, y)], width=5, fill=ink)
        pen.text((end + dx*9, y), name, font=draw.F(38), fill=ink, anchor='rm' if dx < 0 else 'lm')
    return image
