"""Show the actual tool, the sleeve cross, gravity and the start mark in one side projection."""
import numpy as np
from PIL import Image, ImageDraw
import draw


# The dark block on the button side, its pins, the red L and the post below it.
MARK = 74
AROUND = (70, 72, 73, 145, 147)


def angle_view(items, step):
    """Compare both sleeve positions at the same scale and centre height."""
    from assembly import rotation
    arm = {1: 201, 2: 231, 3: 251}[step['optional']]
    detail = step['detail']
    key = detail['shaft']
    pivot = items[key][2][:3, 3]
    if not np.allclose(pivot[1:], items[arm][2][1:3, 3]):
        raise ValueError('Arm must turn with the sleeve')
    eye = detail['eye']
    travel = detail['travel']
    scale = 1.76
    origin = np.array([326, 53])
    box = (draw.camera(eye) @ pivot)[:2] - origin / scale
    base = [(*items[i], i == MARK) for i in (MARK, *AROUND)]
    mark = ((draw.camera(eye) @ front_end(items).mean(axis=0))[:2] - box) * scale
    panel = Image.new('RGB', (1140, 428), 'white')
    for start, turn in ((0, 0), (640, travel)):
        motion = rotation(-turn, 'x', pivot)
        fitted = {i: (part, colour, motion @ at)
                  for i in (key, arm, arm+1, arm+2, arm+3)
                  for part, colour, at in (items[i],)}
        angle = detail['angle'] - turn
        for i, axis in ((arm, 2), (key, 1)):
            direction = draw.camera(eye) @ fitted[i][2][:3, axis]
            if not np.isclose(np.degrees(np.arctan2(-direction[0], direction[1])),
                              angle, atol=.01):
                raise ValueError('Long leg and sleeve angles differ')
        pixels, _ = draw.raster(base + [(*part, True) for part in fitted.values()], eye,
                                500, 428, (*box, scale), 2)
        pose = Image.fromarray(pixels.astype('uint8'))
        pose.paste(socket(fitted, key, 155), (8, 9))
        pen = ImageDraw.Draw(pose)
        x, y = origin
        for h in range(y, 395, 18):
            pen.line(((x, h), (x, h+10)), fill=draw.DARK, width=4)
        end = origin + 310 * direction[:2]
        pen.line((tuple(origin), tuple(end)), fill='white', width=10)
        pen.line((tuple(origin), tuple(end)), fill=draw.GREEN, width=6)
        pen.arc((x-150, y-150, x+150, y+150), 90, 90 + angle, fill=draw.DARK, width=4)
        pen.text((x + 66, y + 150), f'{round(angle)}°', font=draw.F(42),
                 fill=draw.DARK, anchor='mm')
        if not turn:
            for radius, width, ink in ((27, 9, 'white'), (25, 5, draw.GREEN)):
                pen.ellipse((*(mark - radius), *(mark + radius)), width=width, outline=ink)
        panel.paste(pose, (start, 0))
    pen = ImageDraw.Draw(panel)
    pen.text((570, 134), f'{travel}°', font=draw.F(40), fill=draw.DARK, anchor='mm')
    for y, sign in ((186, 1), (251, -1)):
        tip = 570 + sign * 74
        base = tip - sign * 29
        pen.line((570 - sign * 74, y, base, y), width=10, fill=draw.GREEN)
        pen.polygon([(tip, y), (base, y - 16), (base, y + 16)], fill=draw.GREEN)
    return panel


def front_end(items):
    """The top and bottom front corner of the block, on the side facing the viewer."""
    from assembly import lib, placed
    part, _, matrix = items[MARK]
    points = placed(lib.triangles(part + '.dat'), matrix).reshape(-1, 3)
    low, high = points.min(axis=0), points.max(axis=0)
    return np.array([[low[0], low[1], high[2]], [low[0], high[1], high[2]]])


def start_mark(items, step):
    """Enlarge the start mark. The arm covers the top corner, not the bottom one.

    check_fit.py measures between which two angles this holds.
    """
    arm = {1: 201, 2: 231, 3: 251}[step['optional']]
    eye = step['detail']['eye']
    camera = draw.camera(eye)
    corners = (camera @ front_end(items).T)[:2].T
    size, scale = np.array([640, 280]), 8.4
    box = corners.mean(axis=0) - size * [.46, .5] / scale
    scene = [(*items[i], i in (MARK, arm)) for i in (MARK, *AROUND, arm)]
    pixels, _ = draw.raster(scene, eye, *size, (*box, scale), 2)
    tile = Image.fromarray(pixels.astype('uint8'))
    pen = ImageDraw.Draw(tile)
    for corner, inward in zip((corners - box) * scale, (1, -1)):
        x, y = corner
        path = [(x + 52, y), (x, y), (x, y + 52 * inward)]
        pen.line(path, fill='white', width=19, joint='curve')
        pen.line(path, fill=draw.GREEN, width=11, joint='curve')
    return tile


def place_mark(image, tile):
    """Put the start mark at full size beside the step number and move the robot down to fit."""
    ink = np.any(np.asarray(image) < 248, axis=2)
    left = image.width - tile.width - 16
    ink[:120, :left] = False  # the step number
    if not (top := np.flatnonzero(ink.any(axis=1))[0]) >= 120:
        raise ValueError('The robot reaches beside the step number')
    lower = max(0, tile.height + 40 - top)
    page = Image.new('RGB', (image.width, image.height + lower), 'white')
    page.paste(image.crop((0, 0, image.width, 120)))
    page.paste(image.crop((0, 120, *image.size)), (0, 120 + lower))
    page.paste(tile, (left, 16))
    ImageDraw.Draw(page).rounded_rectangle(
        (left - 4, 12, left + tile.width + 4, 20 + tile.height), 12,
        outline=(120, 200, 165), width=4)
    return page


def socket(items, key, size):
    """Look straight into the open end. Both gear angles use the same local axes."""
    part, colour, at = items[key]
    eye = [np.sign(at[0, 3]), 0, 0]
    tile = draw.straight([(part, colour, at, True)], eye, size, size)
    centre = np.array([size, size]) / 2
    pen = ImageDraw.Draw(tile)
    for index in (0, 1):
        axis = (draw.camera(eye) @ at[:3, index])[:2]
        a, b = (tuple(centre + s * size * .28 * axis) for s in (-1, 1))
        pen.line((a, b), fill='white', width=size // 13)
        pen.line((a, b), fill=draw.GREEN, width=size // 21)
    return tile


def mounting(cutaway, items, key):
    height = cutaway.height
    tile = Image.new('RGB', (cutaway.width + height, height), 'white')
    tile.paste(cutaway)
    tile.paste(socket(items, key, height), (cutaway.width, 0))
    return tile
