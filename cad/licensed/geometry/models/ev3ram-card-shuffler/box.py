"""Add step numbers, part counts, length badges and image credits."""
from functools import cache
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
original_path = sys.path.copy()
previous = {name: sys.modules.pop(name) for name in ("sight", "pull") if name in sys.modules}
sys.path[:0] = [str(ROOT / loc) for loc in ("cad/variants", "tools/hole-marks", "cad")]
import draw
import lengths
from lead_tray import add_leads
from battery_detail import cells
sys.path[:] = original_path
sys.path.append(str(ROOT / "cad/variants"))
for name in ("sight", "pull"):
    sys.modules.pop(name, None)
sys.modules.update(previous)


@cache
def icon(name, colour):
    img = draw.thumb(name, colour, px=118, long=180)
    pixels = np.array(img)
    mask = Image.fromarray(((pixels >= 254).all(-1) * 255).astype(np.uint8))
    for x in (0, img.width-1):
        for y in (0, img.height-1):
            if mask.getpixel((x, y)) == 255:
                ImageDraw.floodfill(mask, (x, y), 128)
    pixels[np.asarray(mask) == 128] = [223, 242, 232]
    return Image.fromarray(pixels), lengths.length(draw.g.lib.text(name+".dat").splitlines()[0])


def font(size):
    return ImageFont.truetype("DejaVuSans-Bold.ttf", size)


def save(image, destination, reader):
    credit = Image.Exif()
    credit[0x8298] = reader["credit"][0]+" "+reader["source"]
    image.save(destination, quality=94, method=4, exif=credit)


def views(step):
    """The secondary camera and section go into separate reader slots."""
    return standard_views(step) + {"plug-a": 1, "plug-d": 1, "plug-4": 2}.get(step["id"], 0)


def standard_views(step):
    return sum(bool(step.get(k)) for k in ("second", "turned", "detail"))


def separate(image, step, number, destination, reader):
    """Separate the lossless panels along the 3 px grey divider from buildsteps.beside."""
    count = standard_views(step)
    if not count:
        return image
    pixels = np.asarray(image)
    for axis in (0, 1):
        row = np.moveaxis(pixels, axis, 0)
        grey = np.all(row == 200, axis=2).sum(axis=1)
        edges = np.where(grey > 32)[0]
        if len(edges) < 3:
            continue
        start = int(edges[0])
        panels = row[start+18:]
        ink = np.any(panels < 253, axis=(0, 2))
        runs = np.flatnonzero(np.diff(np.r_[False, ink, False])).reshape(-1, 2)
        if len(runs) != count:
            continue
        for index, (left, right) in enumerate(runs, 1):
            panel = panels[:, left:right]
            used = np.where(np.any(panel < 253, axis=(1, 2)))[0]
            crop = np.moveaxis(panel[used[0]:used[-1]+1], 0, axis)
            dest = destination.with_name(f"{number}-d{index if index > 1 else ''}.webp")
            detail = Image.fromarray(crop)
            if step.get("turned") and step.get("detail") and index == 2:
                detail = bush_clearance(detail, step["detail"])
            save(detail, dest, reader)
        return Image.fromarray(np.moveaxis(row[:start], 0, axis))
    raise ValueError(f"Check the secondary views for step {number}")


def bush_clearance(section, spec):
    """Dimension the recessed half hole between the hub face and 6L axle tip."""
    width = section.width
    lo, hi = spec["window"]
    scale = (width-20) / (hi-lo+2*spec["overhang"])
    face, tip = (50, 60) if lo > 0 else (-50, -60)
    x, y = sorted(round(10+(v-lo+spec["overhang"])*scale) for v in (face, tip))
    panel = Image.new("RGB", (width, section.height+60), "white")
    panel.paste(section)
    ink = (49, 73, 89)
    pen = ImageDraw.Draw(panel)
    bottom = section.height+30
    pen.line((x, bottom, y, bottom), fill=ink, width=3)
    for pos in (x, y):
        pen.line((pos, section.height//2+32, pos, bottom+10), fill=ink, width=3)
    pen.text((x-12 if lo>0 else y+12, bottom), "½", fill=ink,
             font=font(42), anchor="rm" if lo>0 else "lm")
    return panel


def page(source, number, step, reader, destination):
    image = Image.open(source).convert("RGB")
    if number == "cover":
        save(image, destination, reader)
        return
    if step["id"] in {"remove-aa", "replace-aa"}:
        image = cells(step["id"] == "remove-aa", latches=False)
    image = separate(image, step, number, destination, reader)
    tray = reader["steps"][number-1]["parts"].split()
    entries = []
    for pair in tray:
        token, count = pair.split(":")
        name, colour = token.split("-")
        if name not in {"11145", "11146", "11147"}:
            pic, badge = icon(name, int(colour))
            entries.append((pic, badge, count, max(90, pic.width+22)))
    size = 84
    x = int(font(size).getlength(str(number))) + 56
    w = sum(t[-1] for t in entries)+20
    h = max((t[0].height for t in entries), default=0)
    height = 58+h+50*any(t[1] for t in entries)
    top = max(154, height+42)
    output = Image.new("RGB", (max(image.width+24, x+w+25, 780), top+image.height+14), "white")
    output.paste(image, ((output.width-image.width)//2, top))
    pen = ImageDraw.Draw(output)
    pen.text((20, 12), str(number), font=font(size), fill=draw.DARK)
    if entries:
        pen.rounded_rectangle((x, 18, x+w, 18+height), 14, fill=(223, 242, 232), outline=(120, 200, 165), width=3)
        x += 10
        for pic, badge, count, width in entries:
            cx = x + width//2
            output.paste(pic, (cx-pic.width//2, 26+(h-pic.height)//2))
            pen.text((cx, 30+h), count+"×", font=font(34), fill=draw.DARK, anchor="ma")
            if badge:
                lengths.badge(pen, cx, 94+h, badge, font(29), 22)
            x += width
    if step.get("cables"):
        key = next(iter(step["cables"]))
        spec = {"leadTrays": {step["id"]: [{"11145": 25, "11146": 35, "11147": 50}[key], 1]}}
        output = add_leads(output, number, spec, {"id": step["id"], "refs": []})
    save(output, destination, reader)
