"""Assembly views for the two separate vertical joins and the IR lead."""
from PIL import Image, ImageDraw
import numpy as np

# Steps drawn here, with the number of enlarged views beside the main picture.
VIEWS = {"join-140-223": 1, "join-ev3": 2, "plug-4": 2, "release-4": 1}
LEGS = [*range(140, 225), 226]
FRONT = [*range(2, 112), 228]
EV3 = list(range(112, 140))
# The two L beams 174 and 179 carry the back of the EV3. These parts hold them.
UPRIGHTS = [*range(151, 165), *range(175, 179), *range(180, 184), 188, 191]


def panel(path, index):
    return path.with_name(f"{path.stem}-panel-{index}.png")


def pair(files):
    images = [Image.open(f).convert("RGB") for f in files]
    width = max(pic.width for pic in images)
    height = max(pic.height for pic in images)
    combined = Image.new("RGB", (width*2+16, height), "white")
    ImageDraw.Draw(combined).line((width+8, 0, width+8, height), fill=(187, 207, 204), width=3)
    for j, pic in enumerate(images):
        combined.paste(pic, (j*(width+16)+(width-pic.width)//2, (height-pic.height)//2))
    return combined


def draw(step, parts, render, source, file, routed):
    tasks = []

    def pose(k, move=(0, 0, 0)):
        name, colour, pos, matrix = parts[k-1]
        return [name, 0 if name == '933c01' else colour, (np.array(pos)+move).tolist(), matrix]

    def shot(path, eye, fixed, moving, move, arrows=(), rings=(), focus=None, size=720):
        rows = [pose(k) for k in fixed] + [pose(k, move) for k in moving]
        tasks.append([str(path), eye, rows, len(fixed), True, arrows, False, rings, focus, size])
        return path

    if step in {"join-140-223", "join-ev3"}:
        if step == "join-ev3":
            base, body, shift, pins = LEGS+FRONT, EV3, [0, -80, 0], [114, 115]
        else:
            base, body, shift, pins = LEGS, FRONT, [0, -69, -1.231], [2, 4, 5, 10, 19, 20, 26, 27]
        points = [pose(k)[2] for k in pins]
        arrows = [[[x, y+shift[1]+14, z+shift[2]], [x, y, z]] for x, y, z in points]
        shot(file, [1, -.25, .45], base, body, shift, arrows, size=1200)
        tips = [[[x, y+19, z], [0, 1, 0]] for x, y, z in points]
        holes = [[p, [0, -1, 0]] for p in points]
        close = [shot(panel(file, "pins"), [0, 1, .06], [], body, [0, 0, 0], rings=tips, focus=points),
                 shot(panel(file, "holes"), [0, -1, .06], [], LEGS, [0, 0, 0], rings=holes, focus=points)]
        if step == "join-ev3":
            shot(panel(file, 2), [.5, .12, 1], UPRIGHTS + [112], [174, 179], [0, 0, 0],
                 focus=[[40, -340, 130], [200, -240, 130]])
        render(tasks, source)
        pair(close).save(panel(file, 1))
    else:
        # Keep the complete, fitted cable in the main view. In the enlarged
        # views only the plug moves, so no cable bend is implied at the latch.
        rows = [pose(k) for k in range(2, 232)]
        rows = routed(rows, ["A", "D", "B", "1"])
        fixed = len(rows)
        rows = routed(rows + [pose(232), pose(233)], ["4"])
        tasks.append([str(file), [.95, -.34, -.27], rows, fixed, True, [], False, [], None, 1200])
        # The sensor end goes in first and stays in when the batteries are changed.
        ends = [232, 233] if step == "plug-4" else [233]
        for i, k in enumerate(ends, 1):
            delta = np.reshape(parts[k-1][3], (3, 3)) @ [0, 0, 35 if k == 232 else 44]
            pos = np.array(pose(k)[2])
            lens = [.65, -.34, -.6] if k == 232 else [.68, -.68, -.48]
            offset = 68*np.array(lens)
            arrow = [(pos+offset+delta).tolist(), (pos+offset+delta*.28).tolist()]
            if step == "release-4":
                arrow.reverse()
            shot(panel(file, i), lens, [171] if k == 232 else [112], [k], delta, [arrow],
                 focus=[pos.tolist(), (pos+delta).tolist()])
        render(tasks, source)
