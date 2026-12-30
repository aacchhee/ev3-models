"""Red band on the two ball-pin necks. Distances in LDU."""
from math import cos, sin, pi


def loop(half_span):
    # The centre line of the band wraps around the 4 LDU necks.
    lines, rings = [], []
    for side in [1, -1]:
        for j in range(25):
            a = j*pi/24 - pi/2
            x, y = side*cos(a), side*sin(a)
            ring = []
            for k in range(12):
                r = 5.5 + 1.5*cos(k*pi/6)
                point = [side*half_span + r*x, r*y, 1.5*sin(k*pi/6)]
                ring.append(" ".join(f"{coord:.5f}" for coord in point))
            rings.append(ring)
    for j, ring in enumerate(rings):
        prior = rings[j-1]
        for k in range(12):
            lines.append(" ".join(["4 16", prior[k-1], prior[k], ring[k], ring[k-1]]))
    return lines
