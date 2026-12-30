"""Size the supervised foam exercise from H25 placements, in millimetres.

This is a design calculation. Transmission loss, mass distribution, friction,
backlash and foam preload are assumptions. Check the actual build in START.md.
"""

from functools import cache
from itertools import product
from math import cos, radians, sin

import numpy as np
from scipy.spatial import ConvexHull

from plates_h25 import HERE, assembly, draw
from initial_pose import closed
import step_plan


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


_, rows, _ = step_plan.load(HERE)
pieces = {i: (s.split()[-1], int(s.split()[1]), assembly.reference(s.split())[1])
          for i, s in rows.items()}
feet = (11, 12, 17, 18, 65, 66, 72, 73)
fingers = (233, 237, 241, 245)


def origin(i):
    return pieces[i][2][:3, 3]*.4


@cache
def mesh(name):
    return draw.coloured(name)[0].reshape(-1, 3)


def vertices(i, transforms=None):
    name, _, pose = pieces[i]
    return assembly.placed(mesh(name), transforms[i] if transforms else pose)*.4


def geometry():
    # Parallel links translate the jaw hub, which sits two holes beyond
    # the wrist pivots. Start from the actual swivel centre and two jaws.
    length = origin(167)[2] - origin(249)[2]
    radius = origin(43)[2] - np.mean([origin(i)[2] for i in fingers])
    require(abs(length-168) < .01 and abs(radius-113.6) < .01, "arm reach")

    def down(count):
        return length*sin(radians(count/5))

    pick = radius - length*(1-cos(radians(30/5)))
    place = radius - length*(1-cos(radians(34/5)))
    angle = radians(78/3)
    print(f"Pick radius {pick:.2f}, place {place:.2f}. Second centre from first "
          f"{place*sin(angle):.2f} away from EV3, {pick-place*cos(angle):.2f} towards base.")
    # Worst allowed encoder readings. Allow a further 2 mm vertical loss
    # to play and compliance. Use foam 43 x 46 x 52, each dimension ±0.5.
    rise = down(28)-down(4)-2
    require(rise > 10 and down(32) >= down(30+2), "raise and reseat")
    print(f"Minimum estimated loaded clearance {rise:.2f}, nominal seating travel "
          f"{down(34)-down(30):.2f} beyond pickup.")
    widths = []
    for angle in range(-41, 42):
        rotated = closed(pieces, angle)
        pads = [vertices(i, rotated) for i in fingers]
        # Only the tips reach the foam, even at +36 counts and 2 mm sag.
        contact = [v[v[:, 1] >= -(52.5+down(36)+2)] for v in pads]
        distances = [abs(v[:, 0]).min() for v in contact]
        require(abs(distances[0]-distances[1]) < .01 and
                abs(distances[2]-distances[3]) < .01, "front and rear grip")
        if abs(angle) <= 6:
            # Up to 2 mm lateral placement error and 1 mm over the top.
            require(min(distances) > 43.5/2+2, "entry gap")
            require(min(-v[:, 1].max() for v in pads)-down(4)-2 > 53.5, "empty return")
        if abs(angle) >= 29:
            widths.append(distances[0]+distances[2])
            for v in contact:
                inward = v[np.argmin(abs(v[:, 0]))]
                require(-inward[1]-down(28)+2 < 51.5, "tip above foam")
                require(abs(inward[2]+radius) < 45.5/2-2, "tip beyond foam")
    # ±2 motor counts and an additional ±4° crank uncertainty (both senses).
    require(27 < min(widths) and max(widths) < 39, "check the foam compression range")
    print(f"Closed gaps {min(widths):.2f} to {max(widths):.2f}, including crank play.")
    return widths


def base_clearance():
    # Bound the rotating block throughout the arc by a larger box extending
    # from the table to 80 mm high. Test the fixed parts against it in
    # the block frame. Omit detached loads 1–6. Overbound each part with
    # its eight box corners so faces between vertices cannot escape the test.
    corners = []
    for i in range(7, 111):
        if i in (39, 40, 41, 42, 43, 91):  # rotate with the arm
            continue
        v = vertices(i)
        corners.append(list(product(*zip(v.min(0), v.max(0)))))
    gaps = []
    for yaw in range(29):
        local = np.array(corners) @ assembly.rotation(yaw, 'y', [0, 0, 0])[:3, :3].T
        limits = np.maximum(local.min(1)-[26, 0, -86], [-26, -80, -140]-local.max(1))
        gaps.append(limits.max(1).min())
    require(min(gaps) > 1, "block intersects base")
    print(f"Minimum sampled base clearance to enlarged load envelope {min(gaps):.2f}.")


def loads(widths):
    # Force per side includes both fingers on that side. The foam must
    # sustain this range over the measured compression, including creep.
    g, payload, mu, minimum, maximum = 9.81, .0025, .20, .20, .75
    load = 2*g*payload  # twice static weight for starting and stopping
    reserve = 2*minimum*mu/load
    torque = max(abs(np.diff(widths)))*maximum/(1000*radians(1))
    require(reserve > 1.5 and torque < .08*.75, "grip margin")
    # Nominal operating torque assumptions, not stall values. Use the
    # wrist's 184 mm reach and put the link mass 90 mm from the shoulder.
    arm = g*((.120+payload)*.184+.095*.090)
    require(arm*1.5 < .20*5*.65, "lift margin")
    print(f"Grip capacity {1000*minimum*mu/g:.2f} g at 2g, reserve {reserve:.2f}x. "
          f"Estimated maximum jaw demand {torque:.3f} Nm vs 0.060 Nm.")
    print(f"Lift static {arm:.3f} Nm including {payload*g*.184:.4f} Nm payload, "
          f"1.5x demand {1.5*arm:.3f} vs 0.650 Nm. Ideal static motor load {arm/5:.3f} Nm.")

    def centre(i):
        v = vertices(i)
        return (v.max(0)+v.min(0))[[0, 2]]/2

    # Estimated lumped masses in g. Count the eight support centres,
    # excluding the axle head and any incidental beam contact.
    supports = ConvexHull([origin(i)[[0, 2]] for i in feet]).equations
    fixed = [(220, centre(7)), (76, centre(26))]
    moving = [(76, centre(125)), (130, [0, 0]), (95, [0, -15]),
              (120, centre(202)), (payload*1000, [0, -113])]
    mass = sum(m for m, _ in fixed+moving)
    margins = []
    for yaw in range(29):
        rotate = assembly.rotation(-yaw, 'y', [0, 0, 0])[[0, 2]][:, [0, 2]]
        cg = (sum(m*r for m, r in fixed)+sum(m*(rotate@r) for m, r in moving))/mass
        margins.append(min(-supports[:, :2]@cg-supports[:, 2]))
    # Subtract 10 mm centroid error then compare with 2 m/s² acting on the
    # moving mass at 150 mm height. Rocking, slipping or cable pull disqualify.
    restoring = mass/1000*g*(min(margins)-10)/1000
    tipping = sum(m for m, _ in moving)/1000*2*.15
    require(restoring > tipping, "tipping margin")
    print(f"Estimated support margin {min(margins):.2f} mm, restoring {restoring:.3f} Nm "
          f"after allowance vs {tipping:.3f} Nm overturning.")


if __name__ == "__main__":
    loads(geometry())
    base_clearance()
