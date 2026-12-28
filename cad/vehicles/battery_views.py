"""Illustrate the default pack and the backup AA lid on a horizontal EV3."""
import numpy as np
from PIL import ImageDraw
import assembly
import draw


def power_panel(target, body, *, aa=False, opening=False):
    from vehicles.generate import trim
    # Both covers engage on the +X side. The two release tabs are at -X.
    hinge = assembly.rotation(-38, "z", [82.5, 74.5, 0])
    cover = hinge @ body @ assembly.shift(0, 90, 0)
    arrows = [((hinge @ [-75, 80, z, 1])[:3], [-75, 82, z]) for z in (-50, 50)]
    if opening:
        arrows = [(b, .68 * a + .32 * np.array(b)) for a, b in arrows]
    part = "99143" if aa else "95656"
    image = draw.step(target, None, [("99141c01", 15, body)],
                      [(part, 71, cover, np.zeros(3))], [-1, .63, -.38],
                      W=890, H=820, arrows=arrows, boxparts=[])
    draw.mark_latches(image, body)
    pen = ImageDraw.Draw(image)
    title = "6× AA" if aa else "EV3"
    width = 325 if aa else 124
    pen.rounded_rectangle((8, 8, width, 76), 12, fill=(223, 242, 232))
    pen.text((22, 41), title, font=draw.F(39), anchor="lm", fill=draw.DARK)
    if aa:
        pen.rounded_rectangle((178, 21, 293, 63), 6, outline=draw.DARK, width=4)
        pen.rectangle((293, 33, 302, 52), fill=draw.DARK)
        pen.text((188, 40), "−   +", font=draw.F(34), anchor="lm", fill=draw.DARK)
    return trim(image)
