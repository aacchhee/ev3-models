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
        'start-empty': [
            ((7,), [.1, -1, .04], 'EV3'),
            ((191, 194, 200, 223, 232, *range(233, 249)), [1, -.15, -.21], 'A   •   0 kg')]
    }
    width, height = plate.size
    out = Image.new('RGB', (width, height + 412 + (88 if step in ("send-only", "start-empty") else 0)), 'white')
    out.paste(plate)
    pen = ImageDraw.Draw(out)
    for i, (ids, eye, text) in enumerate(scenes[step]):
        view = draw.straight([(*pieces[k], True) for k in ids], eye, width // 2 - 40, 314)
        if ids == (7,):
            view = button_panel(pieces[7], back_only=step == 'send-only')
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


def first_moves(pieces):
    """Show which way each motor must move first. Pale is the start, full colour is after."""
    import assembly
    import numpy as np

    def wrist(angle):
        joint = pieces[249][2][:, 3]
        return assembly.shift(*(assembly.rotation(angle, 'x', pieces[167][2][:3, 3]) @ joint - joint)[:3])

    arm = [*range(111, 261), *range(279, 285)]
    links = [*range(160, 177), *range(178, 185), *range(186, 261), *range(279, 285)]
    lower, upper = [assembly.rotation(6, 'x', pieces[k][2][:3, 3]) for k in (167, 146)]
    if not np.allclose(upper @ pieces[250][2][:, 3], wrist(6) @ pieces[250][2][:, 3]):
        raise ValueError('Wrist pivots must translate together')

    def dipped(i):
        if i < 177 or 251 <= i <= 254 or i >= 279:
            return lower
        return wrist(6) if 186 <= i <= 250 else upper

    swing = assembly.rotation(-10, 'y', [0, 0, 0])
    jaws = closed(pieces, 35)
    # Outer edge of both front fingers, just above the tips.
    tips = [(side, (pieces[k][2] @ [0, 0, 88, 1])[:3]) for side, k in ((1, 241), (-1, 233))]
    base = [k for k in pieces if 7 <= k <= 110 or k == 276]
    # Motor, pale parts, moved parts, camera, up, size and the arrow paths of the first move.
    scenes = [
        ('C   •   10°', [*base, *arm], {k: swing @ pieces[k][2] for k in arm}, [0, -1, 0], [0, 0, -1],
         (650, 520), [[assembly.rotation(-d, 'y', [0, 0, 0])[:3, :3] @ [0, -300, -372]
                       for d in np.linspace(0, 10, 21)]]),
        ('B   •   6°', links, {k: dipped(k) @ pieces[k][2] for k in links}, [-1, 0, 0], [0, -1, 0],
         (650, 520), [[(wrist(d) @ [0, -430, -338, 1])[:3] for d in (0, 6)]]),
        ('A', [194, 199, 200, 201, 208, 215, 223, 232, *range(233, 249)], jaws, [0, 0, -1], [0, -1, 0],
         (650, 400), [[tip + [side*d, 0, 0] for d in (52, 14)] for side, tip in tips]),
    ]
    views = []
    for label, still, moved, eye, up, (w, h), arrows in scenes:
        pale = [(*pieces[k], False) for k in still]
        solid = [(*pieces[k][:2], m, True) for k, m in moved.items()]
        cam = draw.camera(eye, up)
        lo, hi = draw.frame(pale + solid, eye, 0, up)
        ends = [cam @ p for path in arrows for p in path]
        lo = np.minimum(lo, np.min(ends, axis=0)[:2] - 6)
        hi = np.maximum(hi, np.max(ends, axis=0)[:2] + 6)
        room = h - 70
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
        out = Image.new('RGB', (w, h), 'white')
        out.paste(view)
        ImageDraw.Draw(out).text((w//2, h-36), label, anchor='mm', font=draw.F(40), fill=draw.DARK)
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
