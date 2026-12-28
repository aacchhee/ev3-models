"""Count the leads and show the keyed plug entering and seated in each socket."""
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw

import draw
from assembly import shift
from vehicle_leads import lead, register

FRAME = (120, 200, 165)
TRAY = (223, 242, 232)
TILE = (288, 220)


def _end_views(key, plan, parts, end, unplug=False):
    route = plan["routes"][key]
    cable = lead(route, parts, plan["brick"])
    pose = cable[1][end]
    part, colour, matrix = parts[plan["brick"] if end else route["device"]]
    if not end:
        matrix = shift(*route.get("shift", [0, 0, 0])) @ matrix
    wire = register(f"end-{key}-{end}", cable, detail=end)
    # Plug local +Y is the offset latch side. Keep that edge facing up in
    # both views, including on motors that are inverted on the chassis.
    up = pose[:3, 1]
    direction = route.get("plugEye", [.88, .51, .56])
    eye = pose[:3, :3] @ direction
    camera = draw.camera(eye, up)
    width, height = TILE
    ink = "#" + draw.PAL[route["colour"]]
    tiles = []
    for offset in (52, 0):
        centre = pose[:3, 3] + (offset / 2 + 7) * pose[:3, 2]
        scale = width / (105 if offset else 83)
        origin = (camera @ centre)[:2] - np.array(TILE) / (2 * scale)
        items = [(part, colour, matrix, False),
                 (wire, route["colour"], shift(*(offset * pose[:3, 2])), True)]
        pixels, _ = draw.raster(items, eye, width, height, (*origin, scale), 2, up)
        tile = Image.fromarray(pixels.astype("uint8"))
        if offset:
            pen = ImageDraw.Draw(tile)
            # Project the keyed contour of 54732bs01 in the actual socket plane.
            rim = [(-13, -17), (13, -17), (13, 17), (-2, 17),
                   (-2, 8), (-13, 8), (-13, -17)]
            line = [tuple(((camera @ (pose @ [x, y, 9, 1])[:3])[:2] - origin) * scale)
                    for x, y in rim]
            pen.line(line, fill="white", width=7, joint="curve")
            pen.line(line, fill=draw.GREEN, width=4, joint="curve")
            a, b = [((camera @ (pose[:3, 3] + d * pose[:3, 2]))[:2] - origin) * scale for d in (32, 10)]
            if unplug:
                a, b = b, a
            along = (b - a) / np.linalg.norm(b - a)
            across = np.array([-along[1], along[0]])
            pen.line((tuple(a), tuple(b)), fill="white", width=10)
            pen.line((tuple(a), tuple(b - 8 * along)), fill=draw.GREEN, width=6)
            pen.polygon([tuple(b), *(tuple(b - 16 * along + d * across) for d in (-9, 9))],
                        fill=draw.GREEN)
            # Repeat the EV3 port at both ends so the drawing also works
            # in greyscale and the two motor leads cannot be confused.
            port = route.get("firstPort") or route["port"]
            pen.rounded_rectangle((5, 5, 53, 53), 9, fill=ink, outline="white", width=2)
            pen.text((29, 29), port, font=draw.F(34), anchor="mm", fill="white")
        tiles.append(tile)
    return tiles[::-1] if unplug else tiles


def _tray(canvas, routes):
    pen = ImageDraw.Draw(canvas)
    counts = Counter(route["cm"] for route in routes)
    for i, (cm, n) in enumerate(counts.items()):
        x = 10 + i * 350
        pen.rounded_rectangle((x, 6, x+335, 85), 13, fill=TRAY, outline=FRAME, width=3)
        pen.line((x+34, 45, x+108, 45), fill=draw.DARK, width=9)
        for dx in (19, 90):
            pen.rounded_rectangle((x+dx, 34, x+dx+32, 56), 4, fill=draw.DARK)
            pen.rectangle((x+dx+9, 29, x+dx+23, 33), fill=draw.DARK)
        pen.text((x+144, 45), f"{n}× {cm} cm", fill=draw.DARK, font=draw.F(33), anchor="lm")


def append_wiring(image, plan, parts, keys, tray_keys=None, *, unplug=False):
    """Add one approach/seat pair per newly plugged end. Count each cable once."""
    tray = [plan["routes"][k] for k in (keys if tray_keys is None else tray_keys)]
    pairs = []
    for key in keys:
        route = plan["routes"][key]
        for end in route.get("ends", [0] if route.get("loose") else [0, 1]):
            pairs.append(_end_views(key, plan, parts, end, unplug))
    if not pairs:
        return image
    columns = min(len(pairs), 2)
    rows = (len(pairs) + columns - 1) // columns
    w, h = TILE
    width, height = columns * (2*w + 24), rows * (h + 20)
    head = 94 if tray else 0
    canvas = Image.new("RGB", (max(width, image.width), head + image.height + height), "white")
    canvas.paste(image, ((canvas.width - image.width) // 2, head))
    pen = ImageDraw.Draw(canvas)
    _tray(canvas, tray)
    for index, views in enumerate(pairs):
        x = (canvas.width - width) // 2 + 10 + (index % columns) * (2*w + 24)
        y = head + image.height + 10 + (index // columns) * (h + 20)
        for j, tile in enumerate(views):
            canvas.paste(tile, (x + j*(w+4), y))
        pen.rounded_rectangle((x-5, y-5, x+2*w+8, y+h+4), 10, outline=FRAME, width=3)
    return canvas
