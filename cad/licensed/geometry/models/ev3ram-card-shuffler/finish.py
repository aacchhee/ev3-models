"""Fitted cards and the three device plugs. All coordinates in LDraw units."""
from itertools import product

import numpy as np
from PIL import Image, ImageDraw
import lesson
import ribbon
from box import draw


def device(port, parts, route):
    """Look towards the catch on the device plug, pulled out along its own axis."""
    owner = {"A": 1, "D": 89, "4": 212}[port]
    _, _, plugs = lesson.lead(route, parts)
    plug = plugs[0].copy()
    across, latch, axis = plug[:3, :3].T
    eye = .62 * axis - .95 * across + .8 * latch
    centre = plug[:3, 3] + 32 * axis + 4 * latch
    camera = draw.camera(eye)
    x, y = (camera @ centre)[:2]
    scale = 4.1 if port == "4" else 5
    name, colour, where, turn = parts[owner]
    pose = np.eye(4)
    pose[:3, :3] = np.reshape(turn, (3, 3))
    pose[:3, 3] = where
    at = plug[:3, 3].copy()
    plug[:3, 3] += 67 * axis
    pixels, _ = draw.raster([(name, colour, pose, False), ("933c01", 0, plug, True)],
                             eye, 820, 504, (x-410/scale, y-252/scale, scale), 2)
    result = Image.fromarray(pixels.astype("uint8"))
    pen = ImageDraw.Draw(result)
    ink = "#" + draw.PAL[route["colour"]]
    pen.rounded_rectangle((6, 6, 814, 498), 18, outline=ink, width=5)
    pen.rounded_rectangle((18, 18, 104, 86), 12, fill=ink)
    pen.text((61, 52), port, font=draw.F(42), fill="white", anchor="mm")

    def project(distance):
        return (camera @ (at + distance * axis - centre))[:2] * scale + [410, 252]

    a, b = project(48), project(4)
    along = (b-a) / np.linalg.norm(b-a)
    side = np.array([-along[1], along[0]])
    for margin, colour in [(3, "white"), (0, draw.GREEN)]:
        pen.line([tuple(a), tuple(b-12*along)], fill=colour, width=11+2*margin)
        pen.polygon([tuple(b+margin*along), tuple(b-26*along+(14+margin)*side),
                     tuple(b-26*along-(14+margin)*side)], fill=colour)
    return result


def loaded(plan, parts):
    items = []
    for key in plan["cover"]["refs"]:
        name, colour, at, turn = parts[key]
        transform = np.eye(4)
        transform[:3] = np.column_stack([np.reshape(turn, (3, 3)), at])
        items.append((name, colour, transform, True))

    def mesh(name, quads, colour):
        triangles = np.array(quads)[:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3, 3)
        draw.TUBE[name+".dat"] = triangles, np.full(len(triangles), 16)
        items.append((name, colour, np.eye(4), True))

    for key in plan["cover"]["routes"]:
        route = plan["routes"][key]
        _, rings, _ = lesson.lead(route, parts)
        mesh("wire-"+key, [np.array(q.split()[2:], float).reshape(4, 3)
                            for q in ribbon.quads(rings)], route["colour"])

    # Local X points into the tray. Card centre is 4 mm towards the EV3.
    def sheet(x, y, z, width, height, depth, colour):
        vertices = np.array(list(product((x, x+width), (y, y+height), (z, z+depth))))
        vertices[:, 0] = axle + direction * vertices[:, 0]
        faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1],
                 [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        mesh("sheet-"+str(len(items)), vertices[faces], colour)

    top = parts[84][2][1] + draw.coloured("44309.dat")[0][:, :, 1].min()
    for ref, direction in ((82, 1), (170, -1)):
        axle = parts[ref][2][0]
        sheet(-205, top, -175, 175, 2, 30, 19)
        sheet(-217.5, top-.75, -228.75, 220, .75, 157.5, 14)
        sheet(-221, top-1.5, -228.75, 220, .75, 157.5, 19)
        for z in (-250.25, -51):
            sheet(-101, top-31, z, 100, 30, 1.25, 2)
        sheet(-1, top-31.05, -275, 2, 30, 250, 2)
        sheet(-1, top-31.05, -275, 7.5, 2, 250, 2)
    return draw.straight(items, [.22, -1.25, -1], 1520, 960)
