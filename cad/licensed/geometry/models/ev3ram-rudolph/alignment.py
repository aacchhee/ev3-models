"""Assembly views for the two separate vertical joins and the IR lead."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np


def panel(path, index):
    return path.with_name(f"{path.stem}-panel-{index}.png")


def pair(files, numbered=False):
    images = [Image.open(f).convert("RGB") for f in files]
    width = max(pic.width for pic in images)
    height = max(pic.height for pic in images)
    pad = 58 if numbered else 0
    combined = Image.new("RGB", (width*2+16, height+pad), "white")
    pen = ImageDraw.Draw(combined)
    pen.line((width+8, 0, width+8, height+pad), fill=(187, 207, 204), width=3)
    for j, pic in enumerate(images):
        x = j*(width+16)
        combined.paste(pic, (x+(width-pic.width)//2, pad+(height-pic.height)//2))
        if numbered:
            pen.text((x+10, 0), str(j+1), font=ImageFont.truetype("DejaVuSans-Bold.ttf", 48),
                     fill=(24, 48, 43))
    return combined


def draw(n, parts, render, source, file, routed):
    tasks = []

    def pose(k, move=(0, 0, 0)):
        name, colour, pos, matrix = parts[k-1]
        return [name, 0 if name == '933c01' else colour, (np.array(pos)+move).tolist(), matrix]

    def shot(key, eye, fixed, moving, move, arrows=(), rings=(), focus=None, size=720):
        path = panel(file, key)
        rows = [pose(k) for k in fixed] + [pose(k, move) for k in moving]
        tasks.append([str(path), eye, rows, len(fixed), True, arrows, False, rings, focus, size])
        return path

    if n == 195:
        legs = list(range(140, 225)) + [226]
        front = list(range(2, 112)) + [228]
        rear = list(range(112, 140))
        shots = []
        for i, (base, body, shift, pins) in enumerate((
                (legs, front, [0, -69, -1.231], [2, 4, 5, 10, 19, 20, 26, 27]),
                (legs+front, rear, [0, -80, 0], [114, 115])), 1):
            points = [pose(k)[2] for k in pins]
            arrows = [[[x, y+shift[1]+14, z+shift[2]], [x, y, z]] for x, y, z in points]
            shots.append(shot(f"drop-{i}", [1, -.25, .45], base, body, shift, arrows,
                              size=820))
            normal = [0, 1, 0]
            tips = [[[x, y+19, z], normal] for x, y, z in points]
            holes = [[p, [0, -1, 0]] for p in points]
            bottom = shot(f"pins-{i}", [0, 1, .06], [], body, [0, 0, 0],
                          rings=tips, focus=points)
            top = shot(f"holes-{i}", [0, -1, .06], [], legs, [0, 0, 0],
                       rings=holes, focus=points)
            render(tasks, source)
            tasks.clear()
            pair([bottom, top]).save(panel(file, i))
        pair(shots, True).save(file)
    else:
        # Keep the complete, fitted cable in the main view. In the enlarged
        # views only the plug moves, so no cable bend is implied at the latch.
        rows = [pose(k) for k in range(2, 232)]
        rows = routed(rows, ["A", "D", "B", "1"])
        fixed = len(rows)
        rows = routed(rows + [pose(232), pose(233)], ["4"])
        tasks.append([str(file), [.95, -.34, -.27], rows, fixed, True, [], False, [], None, 1200])
        ends = [232, 233] if n == 200 else [233, 232]
        for i, k in enumerate(ends, 1):
            delta = np.reshape(parts[k-1][3], (3, 3)) @ [0, 0, 35 if k == 232 else 44]
            pos = np.array(pose(k)[2])
            lens = [.65, -.34, -.6] if k == 232 else [.68, -.68, -.48]
            offset = 68*np.array(lens)
            arrow = [(pos+offset+delta).tolist(), (pos+offset+delta*.28).tolist()]
            if n == 201:
                arrow.reverse()
            shot(i, lens, [171] if k == 232 else [112], [k], delta, [arrow],
                 focus=[pos.tolist(), (pos+delta).tolist()])
        render(tasks, source)
