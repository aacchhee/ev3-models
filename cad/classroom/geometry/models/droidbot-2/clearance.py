"""DroidBot 2.0 ground and wiring checks using the drawing meshes and flat cables."""
from math import asin, atan2, hypot, sin, cos, degrees
from pathlib import Path

import numpy as np

import assembly
import draw
import keyed_leads


def clearances(rows, routes):
    geometry, origins, parts = {}, {}, {}
    for key, line in rows.items():
        part, matrix = assembly.reference(line.split())
        geometry[key] = assembly.placed(draw.coloured(part)[0], matrix)
        origins[key] = matrix[:3, 3]
        parts[key] = Path(part).stem, 0, matrix

    # Solve the common tangent for 56 mm tyres and the 18 mm caster ball.
    centre = origins[1]
    dx, dy, _ = origins[216] - centre
    tilt = asin((70 - 22.5) / hypot(dx, dy)) - atan2(dy, -dx)
    normal = np.array([-sin(tilt), cos(tilt), 0])
    gap = {key: (70 - ((part - centre) @ normal).max()) * .4
           for key, part in geometry.items()}
    if min(gap.values()) < -.06 or {k for k, g in gap.items() if g < .1} != {1, 137, 216}:
        raise ValueError('Check support plane and underside clearance')
    print(f'Pitch {degrees(tilt):.2f}°, sensor cases {gap[203]:.1f}, {gap[127]:.1f} mm above floor')

    # The battery back is the lower half of the EV3.
    brick = assembly.placed(draw.coloured('95646c01.dat')[0], parts[73][2])
    pack_gap = (70 - ((brick - centre) @ normal).max()) * .4
    if pack_gap <= 0:
        raise ValueError('The rechargeable battery reaches the floor')
    print(f'EV3 with rechargeable battery {pack_gap:.1f} mm above floor')
    solids, fitted = keyed_leads.scene([*geometry.values(), brick]), {}
    for name, route in routes.items():
        rings, plugs = keyed_leads.check(name, route, parts, solids)
        body = keyed_leads.scene(keyed_leads.solids(rings, plugs))
        for other, (scene, line) in fitted.items():
            if min(keyed_leads.gap(scene, rings), keyed_leads.gap(body, line)) <= .5:
                raise ValueError(f'Cables too close: {name}, {other}')
        fitted[name] = body, rings
