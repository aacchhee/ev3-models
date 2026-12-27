"""Show the actual tool, the sleeve cross and gravity in the same side projection."""
import numpy as np
from PIL import Image, ImageDraw
import draw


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
        pixels, _ = draw.raster([(*part, True) for part in fitted.values()], eye,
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
        panel.paste(pose, (start, 0))
    pen = ImageDraw.Draw(panel)
    pen.text((570, 134), f'{travel}°', font=draw.F(40), fill=draw.DARK, anchor='mm')
    for y, sign in ((186, 1), (251, -1)):
        tip = 570 + sign * 74
        base = tip - sign * 29
        pen.line((570 - sign * 74, y, base, y), width=10, fill=draw.GREEN)
        pen.polygon([(tip, y), (base, y - 16), (base, y + 16)], fill=draw.GREEN)
    return panel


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
