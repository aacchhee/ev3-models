"""Draw the Core Set Rover with the shared vehicle renderer and flat leads."""
from dataclasses import replace

import numpy as np
from PIL import Image, ImageDraw

from steps import FRAMES, PARTS, PLAN
from vehicles import generate as vehicle
from vehicles.generate import draw
from vehicles.connectors import append_wiring

CREDIT = ("Drawn by Brick Studio. Model inspired by Fllcasts. CC BY-SA 4.0. "
          "Parts from LDraw.org, CC BY 2.0 and 4.0.")
REPORT = {}


def cover(file):
    spec = PLAN["cover"]
    parts = [PARTS[key] for key in spec["refs"]] + vehicle.cables(PLAN, spec, PARTS)
    image = draw.straight([(*part, True) for part in parts], spec["eye"], 1490, 1230)
    vehicle.trim(image).save(file)


def view(frame, side=0, eye=None):
    """Keep both modules in place while fitting a bracket. Split mirrored additions by side."""
    step = dict(frame.step)
    standing = step.get("join", [])
    before = list(frame.before)
    pulls = []
    for keys, offset in frame.pull:
        if standing and keys == standing and not any(offset):
            before.extend(keys)
            continue
        if side:
            keys = [key for key in keys if PARTS[key][2][0, 3] * side >= 0]
        if keys:
            pulls.append((keys, offset))
    if side:
        step.update(eye=eye, alone=True,
                    arrows=[pair for pair in step.get("arrows", []) if side * pair[0][0] > 0])
    return replace(frame, step=step, before=before, pull=pulls)


def plate(file, frame, settings):
    scene = vehicle.view(frame, PARTS, settings)
    if scene[-1]:
        raise ValueError(f"Check {frame.step['id']} visibility: {scene[-1]}")
    # Start the axle arrows a little outside the rims so the cross marks stay visible.
    if gap := settings.get("rimGap"):
        arrows = scene[3]
        for start, tip in arrows[:-len(frame.step["arrows"])]:
            start[0] += gap if tip[0] > start[0] else -gap
    if front := settings.get("front"):
        # Include the sensor face as well as both entrances and the common depth.
        section = settings.pop("section")
        assembled = [(*PARTS[k], k in frame.step["refs"]) for k in frame.assembled]
        small = draw.straight(assembled, front, 460, 385)
        detail = below(vehicle.trim(small), vehicle.section(section, PARTS))
        main = sensor_mount(file, scene, settings)
        return vehicle.beside(main, detail)
    return vehicle.draw_step(file, PLAN, PARTS, frame, settings, scene, False)


def sensor_mount(file, scene, settings):
    """Show the hidden sensor foot before lowering it between the two blocks."""
    old, additions, marks, arrows, eyes, _ = scene
    lift = np.array(settings["lift"])
    sensor, *axles = additions
    if sensor[0] != "95652" or len(axles) != 2:
        raise ValueError("Expected the loose ultrasonic sensor and two shafts")
    common = dict(W=settings["size"][0], H=settings["size"][1], boxparts=[])
    raised = [(c + lift if hole.part == sensor[0] else c, n, hole) for c, n, hole in marks]
    place = draw.step(file, None, old, [(*sensor[:3], lift)], eyes[1], rings=raised,
                      arrows=[([20, -60, -150], [20, 18, -150])], **common)
    hidden = set(draw.step.hidden)
    lock = draw.step(file, None, old, additions, eyes[0], rings=marks, arrows=arrows, **common)
    if missing := hidden.intersection(draw.step.hidden):
        raise ValueError(f"Unmarked sensor mount holes: {missing}")
    return vehicle.beside(vehicle.trim(place), vehicle.trim(lock))


def install_pack(file, eye):
    """Hook the pack into the EV3 with the charging socket toward ports 1–4."""
    _, colour, body = PARTS[PLAN["brick"]]
    hinge = vehicle.assembly.rotation(-42, "y", [-82.5, 0, 54.5])
    pack = hinge @ body @ vehicle.assembly.shift(0, 90, 0)
    arrows = [((hinge @ [75, y, 60, 1])[:3], [75, y, 65]) for y in (-50, 50)]
    image = draw.step(file, None, [("99141c01", colour, body)], [("95656", 71, pack, np.zeros(3))],
                      eye, W=840, H=750, arrows=arrows, boxparts=[])
    draw.mark_latches(image, body)
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((8, 8, 140, 68), 12, fill=(223, 242, 232))
    pen.text((74, 38), "EV3", font=draw.F(36), anchor="mm", fill=draw.DARK)
    return vehicle.trim(image)


def below(page, panel):
    width = max(page.width, panel.width + 30)
    image = Image.new("RGB", (width, page.height + panel.height + 30), "white")
    image.paste(page, ((width - page.width) // 2, 0))
    x, y = (width - panel.width) // 2, page.height + 15
    image.paste(panel, (x, y))
    ImageDraw.Draw(image).rounded_rectangle((x-6, y-6, x+panel.width+6, y+panel.height+6),
                                            12, outline=(120, 200, 165), width=4)
    return image


def build(file, frame):
    step = frame.step
    settings = dict(PLAN["drawing"][step["id"]])
    section = settings.get("section")
    orientation = settings.pop("orientation", None)
    if section and not section.get("covered"):
        settings.pop("section")
    if settings.get("split"):
        eyes = [step["eye"], settings.pop("second")]
        sides = settings["split"]
        views = [view(frame, side, eye) for side, eye in zip(sides, eyes, strict=True)]
        keys = sorted({key for item in views for ids, _ in item.pull for key in ids})
        if keys != sorted(step["refs"]):
            raise ValueError("Check the additions on both sides")
        page = vehicle.beside(*(plate(file, item, settings) for item in views))
    else:
        page = plate(file, view(frame), settings)
    if section and not section.get("covered"):
        page = below(page, vehicle.section(section, PARTS))
    if eye := settings.get("install"):
        page = vehicle.beside(install_pack(file, eye), page)
    if orientation:
        page = below(page, vehicle.orientation(orientation, PARTS))
    if wiring := settings.get("wiring"):
        page = append_wiring(page, PLAN, PARTS, wiring, settings.get("tray"))
    return page


def frames(directory, numbers):
    REPORT.clear()
    for number in numbers:
        frame = FRAMES[number - 1]
        file = directory / f"{number}.png"
        build(file, frame).save(file)
        REPORT[number] = (frame.step["id"], "clear")
