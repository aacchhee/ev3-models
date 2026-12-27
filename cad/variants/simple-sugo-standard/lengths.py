"""Lengths and badges for the parts tray."""

import re

BLUE = (0, 85, 191)
BLACK = (20, 24, 28)


def length(text):
    t = re.sub(r"\s+", " ", text.lstrip("0 ~=").strip())
    m = re.match(r"Technic Beam (\d+)(?= x 0\.5|$| with|\s*\()", t)
    if m and int(m[1]) >= 5 and "x 0.5" not in t and "Bent" not in t:
        return m[1]
    m = re.match(r"Technic Axle (\d+(?:\.5)?)(?=$| |\()", t)
    if m and float(m[1]) >= 3:
        return m[1]


def badge(d, x, y, n, font, r=20):
    w = max(r, int(d.textlength(n, font=font) / 2) + 7)
    d.rectangle((x - w, y - r, x + w, y + r), fill="white", outline=BLACK, width=4)
    d.text((x, y), n, font=font, fill=BLUE, anchor="mm")
