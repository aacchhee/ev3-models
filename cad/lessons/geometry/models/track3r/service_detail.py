"""TRACK3R details for the beacon, lifted tool leads and AA door."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import buildsteps as b
import lesson
from battery_detail import cells


def handset(source, tmp):
    """LEGO p. 90. Keep the screw at the bottom in both rear views."""
    # 72156 includes the case 76607c01, slider 11237, door 76609 and screw.
    # Look squarely into the back to distinguish the two AAA cells.
    back = [0, 1, .001]
    first, open_case, front = (tmp / f"track3r-step-{name}.png" for name in ("screw", "holder", "slider"))
    closed = [["72156", 15]]
    opened = [["76607c01", 15], ["11237", 4, [0, -5, 0]], ["76609", 71, [96, 49, 0]]]
    targets = {"left": [-13.5, 40, 0], "right": [13.5, 40, 0]}
    rear, holder, slider = b.render([
        [str(first), back, closed, 0, True, [], True, [], None, 520, {"screw": [0, 36, 70]}],
        [str(open_case), back, opened, 0, True, [], True, [], None, 572, targets],
        [str(front), [0, -1, .001], closed, 0, True, [], False, [], None, 520,
         {"selector": [0, -12, 26]}],
    ], source)
    shut, case, face = (Image.fromarray(b.read(path)[0]) for path in (first, open_case, front))
    green = "#008657"
    x, y = rear["labels"]["screw"]
    pen = ImageDraw.Draw(shut)
    pen.arc((x-56, y-56, x+56, y+56), 197, 359, green, 10)
    pen.polygon([(x-67, y-21), (x-36, y-17), (x-54, y+7)], green)

    for side, sign in (("left", 1), ("right", -1)):
        aaa(case, holder["labels"][side], holder["scale"], sign)

    x, y = slider["labels"]["selector"]
    pen = ImageDraw.Draw(face)
    pen.rounded_rectangle((x-38, y-55, x+38, y+55), radius=10, outline=green, width=8)
    for direction in (1, -1):
        pen.line((x, y+direction*62, x, y+direction*91), fill=green, width=9)
        pen.polygon([(x-18, y+direction*87), (x+18, y+direction*87), (x, y+direction*115)], green)
    return [b.framed(np.asarray(panel)) for panel in (shut, case, face)]


def aaa(case, centre, scale, sign):
    """Show an AAA cell (10.5 × 44.5 mm) over its slot in the straight rear view."""
    x, y = centre
    pen = ImageDraw.Draw(case)

    def box(half, a, b):
        low, high = sorted((sign*a, sign*b))
        return (x-half*scale, y+low*scale, x+half*scale, y+high*scale)

    pen.rounded_rectangle(box(5, 50, 55.6), radius=3, fill="#596671")
    pen.rounded_rectangle(box(12.8, -55.6, 52), radius=6, fill="#495b6a")
    for j in range(-36, 37):
        value = int(224-60*((j+6)/42)**2)
        px = x+j*scale/3
        pen.line((px, y-sign*54*scale, px, y+sign*50*scale), (value-8, value, value+8), 2)
    copper = "#b45519"
    pen.rectangle(box(12, 24, 50), fill=copper)
    for pos, color in ((37, "white"), (-41, "#243347")):
        cy = y + sign*pos*scale
        pen.line((x-20, cy, x+20, cy), color, 8)
        if pos > 0:
            pen.line((x, cy-20, x, cy+20), color, 8)
    pen.text((x, y), "AAA", fill="#243347", font=ImageFont.truetype("DejaVuSans-Bold.ttf", 26),
             anchor="mm")


def lift(path, source, tmp, parts, step):
    """Pair the base close-up with a cutaway of the two additional leads."""
    # Only the EV3 and the plugs at its end move. The motor and sensor
    # are fixed. Use the existing service routes with the same 7 cm lift.
    def raised(ref):
        name, colour, at, rotation = parts[ref-1]
        return ["95646" if ref == 28 else name, colour,
                np.add(at, step["off"][0][1]).tolist(), rotation]

    rows = [raised(28), parts[149-1], parts[600-1],
            raised(243), parts[244-1], raised(613), parts[614-1]]
    wires = tmp / "track3r-step-slack.png"
    view, = b.render([[str(wires), [-.4, .38, 1], lesson.routed(rows, ["A-up", "3-up"]),
                       3, False, [], False, [], None, 640,
                       {"A": [154, -224, 100], "3": [-215, -246, -60]}]], source)
    panel = b.framed(lesson.annotate(b.read(wires)[0], view["labels"]))
    # b.draw already placed the second view below the lift. Preserve it and
    # use the space alongside for the A and 3 loop positions.
    main, chunks = b.read(path)
    occupied = np.all(main[-1] == b.FRAME, axis=1)
    divider = np.flatnonzero(np.all(main[:, occupied] == 200, axis=(1, 2)))
    if len(divider) != 3:
        raise ValueError("Expected one framed view below the battery lift")
    start = np.flatnonzero(np.all(main[:, occupied] == b.FRAME, axis=(1, 2)))[0]
    previous = main[start:]
    b.write(path, main[:divider[0]], chunks)
    b.beside(path, [previous[:, occupied], panel])


def lid(source, tmp):
    """Face the pair of latches towards the bottom, as in the cell view."""
    rotation = [0, 0, -1, 0, 1, 0, 1, 0, 0]
    rows = [["95646", 15, [0, 0, 0], rotation]]
    # On the seated 99143, both latch grips face +X in lid coordinates.
    grips = {"left": [-50, 78, 87], "right": [50, 78, 87]}
    catches = tmp / "track3r-step-tabs.png"
    view, = b.render([[str(catches), [0, 1, .42], rows, 0, True, [], True, [], None, 550, grips]], source)
    door = Image.fromarray(b.read(catches)[0])
    # Make room for clear arrows without covering the grips.
    panel = Image.new("RGB", (door.width, door.height + 46), "white")
    panel.paste(door)
    pen = ImageDraw.Draw(panel)
    for x, y in view["labels"].values():
        pen.line((x, y+22, x, y+96), fill="white", width=19)
        pen.line((x, y+22, x, y+96), fill="#008657", width=13)
        pen.polygon([(x-24, y+30), (x+24, y+30), (x, y-4)], "white")
        pen.polygon([(x-19, y+27), (x+19, y+27), (x, y)], "#008657")
    return [b.framed(np.asarray(panel)), b.framed(np.asarray(cells()))]


def add_service_views(folder, source, parts, steps, jobs):
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        for n, file, *_ in jobs:
            step = steps[n-1]
            if step["id"] == "claw-remote":
                b.beside(folder/file, handset(source, tmp))
            elif step["id"] == "handset":
                b.beside(folder/file, handset(source, tmp)[:2])
            elif step["id"] == "mission-five":
                b.beside(folder/file, handset(source, tmp)[2:])
            elif step["id"] == "battery-lift":
                lift(folder/file, source, tmp, parts, step)
            elif step["id"] == "battery-open":
                b.beside(folder/file, lid(source, tmp))
