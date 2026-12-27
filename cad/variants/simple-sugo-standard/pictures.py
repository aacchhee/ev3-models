"""Draw the resolved JSON steps. All placements come from the two LDraw files."""
import numpy as np
from PIL import Image, ImageDraw

import assembly as g
import draw
from draw import REPORT, raster, straight, tick
from steps import FRAMES, PLAN, PARTS, pieces, scene


def motor_depth(detail):
    """Side view parallel to the floor, cut through the axle centre."""
    from PIL import ImageFilter
    motor, beam, axle = (PARTS[detail[key]] for key in ("motor", "beam", "axle"))
    width, height = detail["size"]
    eye, up = detail["eye"], (0, -1, 0)
    scale = detail["scale"]
    centre = axle[2][:3, 3]
    x, y = detail["offset"]
    box = (x, centre[1] + y - height / (2 * scale), scale)
    items = [(*motor, True), (*beam, False)] + [(*part, True) for part in pieces(detail["pins"])]
    k = 3
    def view(parts):
        pixels, mask = raster(parts, eye, width, height, box, k, up)
        return Image.fromarray(pixels.astype(np.uint8)), mask
    image, _ = view(items)
    # Suppress the raster outline that wraps from the motor at the opposite edge.
    image.paste("white", (width - 3, 0, width, height))
    # Axle section shown in the final position through the beam and into the drive hub.
    def section(parts, ink):
        surface, mask = view(parts)
        silhouette = Image.fromarray(mask.astype(np.uint8) * 255)
        image.paste(surface, mask=silhouette.resize(image.size, Image.LANCZOS))
        edge = mask & ~np.asarray(silhouette.filter(ImageFilter.MinFilter(13)), dtype=bool)
        stroke = Image.fromarray(edge.astype(np.uint8) * 255).resize(image.size, Image.LANCZOS)
        image.paste(ink, (0, 0, width, height), stroke)
    section([(*beam, False)], (64, 75, 84))
    # The red drive hub is a nested LDraw part, already seated inside the motor.
    hub = next(m for name, m in g.lib.refs(motor[0] + ".dat") if name == detail["hub"] + ".dat")
    section([(detail["hub"], 4, motor[2] @ hub, True)], (147, 37, 38))
    section([(*axle, True)], (64, 75, 84))
    return image


def panels(detail):
    eye, size = detail["eye"], detail["size"]
    if detail["kind"] == "rim":
        rim = PARTS[detail["rim"]]
        mid = detail["centre"]
        holes = [g.placed(np.array([(a + b) / 2]), rim[2])[0] for a, b in g.lib.holes(rim[0] + ".dat")[:6]]
        marks = [((mid[0], h[1], h[2]), "ring") for h in holes if abs(h[2] - mid[2]) >= 1]
        marks.extend([(mid, "line"), (mid, "cross")])
        return [straight([(*rim, True)], eye, size, size, marks)]
    views = []
    for angle in (0, detail["angle"]):
        rotation = g.rotation(angle, "x", detail["pivot"])
        turned = []
        for key in detail["parts"]:
            part, colour, matrix = PARTS[key]
            turned.append((part, colour, rotation @ matrix if key in detail["pins"] else matrix, True))
        views.append(tick(straight(turned, eye, size, size, zoom=detail["zoom"]), angle == 0))
    return views


def add_detail(file, number, detail):
    with Image.open(file) as source:
        page = Image.new("RGB", (1500, 1200), "white")
        page.paste(source, (0, 0))
    if detail["kind"] == "cutaway":
        image = motor_depth(detail)
        left = page.width - image.width - 24
        border = (left - 4, 20, left + image.width + 4, 24 + image.height + 4)
        if page.crop(border).getextrema() != ((255, 255),) * 3:
            raise ValueError(f"Step {number} needs room for the axle depth view")
        page.paste(image, (left, 24))
        ImageDraw.Draw(page).rounded_rectangle(border, 12, outline=(120, 200, 165), width=4)
        REPORT[number] = (*REPORT[number], "in main view. Check the seated axle in the side cutaway.")
    else:
        views = panels(detail)
        y = 60 if len(views) > 1 else 330
        for image in views:
            left = page.width - image.width - 24
            page.paste(image, (left, y))
            ImageDraw.Draw(page).rounded_rectangle(
                (left - 4, y - 4, page.width - 20, y + image.height + 4),
                14, outline=(120, 200, 165), width=4,
            )
            y += image.height + 30
    page.save(file)


def cover(file):
    spec = PLAN["cover"]
    draw.step(file, None, [], [(*q, np.zeros(3)) for q in pieces(spec["refs"])], spec["eye"], boxparts=[])


def frames(directory, numbers):
    REPORT.clear()
    for number in numbers:
        frame = FRAMES[number - 1]
        old, groups, eye, options = scene(frame)
        file = directory / f"{number}.png"
        render = draw.auto if groups else draw.step
        render(file, number, old, groups, eye, **options)
        if "detail" in frame.step:
            add_detail(file, number, frame.step["detail"])
