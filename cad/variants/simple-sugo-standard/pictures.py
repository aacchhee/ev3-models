"""Draw the resolved JSON steps. All placements come from the two LDraw files."""
import numpy as np
from PIL import Image, ImageDraw, ImageChops

import assembly as g
import draw
from draw import REPORT, raster, straight, tick
from steps import FRAMES, PLAN, PARTS, leads, pieces, positioned, scene

# A cable reaches draw.step as the centreline, rings and plugs of leads.lead.
draw.tube = lambda name, cable: leads.solid(draw, f"{name}-{len(draw.TUBE)}", *cable)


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


def axle_section(file, section, frame):
    """Show the shoulder and exposed length at the end of this step."""
    new = frame.step["refs"] + frame.step.get("join", [])
    width, height = section["size"]
    x, y = section["at"]
    eye = section["eye"]
    body = [(*PARTS[index], "window" in section and index in new) for index in section["parts"]]
    key = section["axle"]
    shaft = [(*positioned(key, frame.end_offsets), key in new or "window" in section)]
    if "motor" in section:
        motor = PARTS[section["motor"]]
        hub = next(m for name, m in g.lib.refs(motor[0] + ".dat") if name == section["hub"] + ".dat")
        body.append((section["hub"], 4, motor[2] @ hub, True))
    shaft.extend((*pin, True) for pin in pieces(section.get("pins", [])))
    if "window" in section:
        # A local section can include the edge of a large part such as the EV3.
        low, high = np.asarray(section["window"])
    else:
        low, high = draw.frame(body + shaft, eye)
    if "route" in section:
        # Show the cable between the two pins only. Exclude the long loop
        # in front of the section, which would mask the channel.
        route = PLAN["routes"][section["route"]]
        centres, rings, _ = leads.lead(route, PARTS)
        middle = np.mean([PARTS[k][2][:3, 3] for k in (key, *section["pins"])], axis=0)
        away = np.linalg.norm(centres - middle, axis=1)
        start = stop = int(away.argmin())
        while away[start] < section["reach"]:
            start -= 1
        while away[stop] < section["reach"]:
            stop += 1
        # Close both ends of the cut stretch.
        caps = centres[[start, stop], None].repeat(rings.shape[1], axis=1)
        cut = np.concatenate([caps[:1], rings[start:stop + 1], caps[1:]])
        body.append((draw.tube("section", (None, cut, [])), route["colour"], np.eye(4), True))
    scale = min((width - 32) / (high[0] - low[0]), (height - 32) / (high[1] - low[1]))
    cx, cy = (low + high) / 2
    box = (cx - width / scale / 2, cy - height / scale / 2, scale)
    pixels, _ = raster(body, eye, width, height, box, 2)
    if "opening" in section:
        # Cut away the near and far rails across the clear span of the frame.
        rim, left, right = section["opening"]
        inner = [item for key, item in zip(section["parts"], body) if key != rim]
        columns = box[0] + (np.arange(width) + .5) / scale
        span = (columns > left) & (columns < right)
        if inner:
            interior, _ = raster(inner, eye, width, height, box, 2)
            pixels[:, span] = interior[:, span]
        else:
            pixels[:, span] = 255
    panel = Image.fromarray(pixels.astype(np.uint8))
    pixels, mask = raster(shaft, eye, width, height, box, 2)
    panel.paste(Image.fromarray(pixels.astype(np.uint8)),
                mask=Image.fromarray(mask.astype(np.uint8) * 255).resize(panel.size, Image.LANCZOS))
    with Image.open(file) as source:
        page = source.copy()
    if section.get("extendHeader"):
        # Leave the tray and the new side view level, without obscuring the build.
        # Trays have different heights, especially where an axle has a length badge.
        split = 110 + int(np.flatnonzero(np.all(np.asarray(page)[110:] == 255, axis=(1, 2)))[0])
        extra = max(0, y + height + 22 - split)
        extended = Image.new("RGB", (page.width, page.height + extra), "white")
        extended.paste(page.crop((0, 0, page.width, split)))
        extended.paste(page.crop((0, split, page.width, page.height)), (0, split + extra))
        page = extended
    border = (x - 4, y - 4, x + width + 4, y + height + 4)
    if page.crop(border).getextrema() != ((255, 255),) * 3:
        raise ValueError("The axle detail would hide part of the main view")
    page.paste(panel, (x, y))
    ImageDraw.Draw(page).rounded_rectangle(border, 12, outline=(120, 200, 165), width=4)
    page.save(file)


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
        y = 74
        if len(views) > 1:
            # Compare the two alignments side by side above the mirrored mounts.
            combined = Image.new("RGB", (1500, 1510), "white")
            combined.paste(page.crop((0, 126, 1500, page.height)), (0, 436))
            combined.paste(page.crop((0, 0, 150, 126)))
            page = combined
            y = 12
        left = page.width - sum(image.width + 24 for image in views)
        for image in views:
            page.paste(image, (left, y))
            ImageDraw.Draw(page).rounded_rectangle(
                (left - 4, y - 4, left + image.width + 4, y + image.height + 4),
                14, outline=(120, 200, 165), width=4,
            )
            left += image.width + 24
    page.save(file)


def cover(file):
    spec = PLAN["cover"]
    cables = [(leads.lead(route, PARTS), route["colour"], route["cm"])
              for route in (PLAN["routes"][key] for key in spec["routes"])]
    draw.step(file, None, [], [(*q, np.zeros(3)) for q in pieces(spec["refs"])], spec["eye"],
              boxparts=[], cables=cables)


def flag_motion(spec):
    """Right profile with travel measured from the upright flag about its drive axle."""
    width, height = spec["size"]
    eye = spec["eye"]
    pivot = PARTS[PLAN["flagDrive"]["axle"]][2][:3, 3]
    frame = next(f for f in FRAMES if f.step["id"] == "flag-cable")
    base = PLAN["cover"]["refs"]
    fixed = [(*part, False) for part in pieces(base + PLAN["flagDrive"]["fixed"])]
    flag = pieces([key for key in frame.before if key not in base and key not in PLAN["flagDrive"]["fixed"]])
    poses = {}
    for angle in (*spec["angles"], 0):
        # +Z is forward and +Y is down, so a forward lean turns about -X.
        turn = g.rotation(-angle, "x", pivot)
        poses[angle] = [(part, colour, turn @ matrix, True) for part, colour, matrix in flag]

    low, high = draw.frame(fixed + [item for pose in poses.values() for item in pose], eye)
    scale = min((width - 40) / (high[0] - low[0]), (height - 94) / (high[1] - low[1]))
    origin = (low + high) / 2 - np.array([width, height + 46]) / (2 * scale)
    box = (*origin, scale)
    centre = ((draw.camera(eye) @ pivot)[:2] - origin) * scale
    pixels, _ = raster(fixed, eye, width, height, box, 2)
    image = Image.fromarray(pixels.astype(np.uint8))
    for angle, items in poses.items():
        pixels, _ = raster(items, eye, width, height, box, 3)
        # Tint the moving parts, keeping the upright reference most distinct.
        tint = .45 if angle else .70
        layer = Image.fromarray((255 + tint * (pixels - 255)).astype(np.uint8))
        image.paste(layer, mask=Image.fromarray(np.any(pixels < 255, axis=2)))

    k = 3
    overlay = Image.new("RGBA", (width * k, height * k))
    pen = ImageDraw.Draw(overlay)
    length = centre[1] - (low[1] - origin[1]) * scale
    radius = .68 * length
    for angle in spec["angles"]:
        a = np.radians(np.linspace(6 * np.sign(angle), angle - 6 * np.sign(angle), 80))
        arc = (centre + radius * np.column_stack((np.sin(a), -np.cos(a)))) * k
        trim = round(6 * k / np.linalg.norm(arc[1] - arc[0]))
        pen.line(list(map(tuple, arc[trim:-trim])), fill=draw.GREEN, width=5 * k)
        for end, near in ((arc[0], arc[1]), (arc[-1], arc[-2])):
            direction = (near - end) / np.linalg.norm(near - end)
            side = np.array([-direction[1], direction[0]])
            pen.polygon([tuple(end), *(tuple(end + k * (14 * direction + i * side))
                                      for i in (-8, 8))], fill=draw.GREEN)
    for angle in poses:
        a = np.radians(angle)
        position = centre + length * np.array([np.sin(a), -np.cos(a)])
        position += [40, -66] if angle < 0 else [36 if angle else 0, -37]
        label = f"{angle:+}°".replace("-", "−") if angle else "0°"
        pen.text(tuple(position * k), label, font=draw.F(33 * k), fill=(48, 60, 70), anchor="mm")
    overlay = overlay.resize(image.size, Image.LANCZOS)
    image.paste(overlay, mask=overlay)
    return image


def beside(file, detail):
    with Image.open(file) as page:
        width = page.width + detail.width + 48
        result = Image.new("RGB", (width, page.height), "white")
        result.paste(page, (0, 0))
        x, y = page.width + 8, (page.height - detail.height) // 2
    result.paste(detail, (x, y))
    ImageDraw.Draw(result).rounded_rectangle((x, y, x + detail.width, y + detail.height),
                                            14, outline=(120, 200, 165), width=4)
    result.save(file)


def cable_detail(directory, frame, old, options, spec):
    eye = spec["eye"]
    centre = (draw.camera(eye) @ spec["centre"])[:2]
    half = np.asarray(spec["span"]) / 2
    w, h = spec["size"]
    new, arrows = [], []
    if "move" in spec:
        # Bring the block in just past the pin tip, under C. Both leads stay seated.
        _, block = frame.step["refs"]
        old = pieces([key for key in frame.assembled if key != block])
        new = [(*PARTS[block], spec["move"])]
        origin = PARTS[block][2][:3, 3]
        arrows = [(origin + spec["move"], origin + spec["target"])]
        left, right = (PLAN["routes"][key] for key in ("left", "right"))
        cables = [(leads.lead(route, PARTS), route["colour"], True) for route in (left, right)]
        tags = spec["tags"]
    else:
        tags = [spec["tag"]]
        cables = [(path, colour, colour == spec["tag"][-1])
                  for path, colour, _ in options["cables"]]
    return draw.step(directory / (frame.step["id"] + ".png"), None, old, new, eye,
                     W=w, H=h, focus=(centre - half, centre + half), boxparts=[],
                     arrows=arrows, cables=cables, tags=tags)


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
        settings = PLAN.get("drawing", {}).get(frame.step["id"], {})
        if spec := settings.get("approach") or settings.get("socket"):
            detail = cable_detail(directory, frame, old, options, spec)
            beside(file, detail)
        if motion := settings.get("motion"):
            beside(file, flag_motion(motion))
        section = settings.get("section")
        if section:
            axle_section(file, section, frame)
        # Some tall subassemblies fill the height but leave a wide blank side strip.
        with Image.open(file) as page:
            right = ImageChops.difference(page, Image.new("RGB", page.size, "white")).getbbox()[2]
            if right + 60 < page.width:
                page.crop((0, 0, right + 32, page.height)).save(file)
