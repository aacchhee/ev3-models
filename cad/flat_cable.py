"""A flat EV3 cable between two 933c01 plug poses. Coordinates in LDraw units."""
import numpy as np


def unit(vector):
    length = np.linalg.norm(vector, axis=-1, keepdims=True)
    if np.any(length < 1e-8):
        raise ValueError("Degenerate cable segment or frame")
    return vector / length


def sweep(centres, first, last, twist_near=None):
    """Transport the wide axis along a sampled curve, sharing twist by arc length.

    A cable takes the shortest twist to its other plug. While a unit moves, that twist can jump by a
    full turn. Give one twist_near in radians, within half a turn of every pose, to keep the winding.
    """
    centres = np.asarray(centres, float)
    tangent = unit(np.gradient(centres, axis=0))
    tangent[0] = first[:3, 2]
    tangent[-1] = -last[:3, 2]
    width = np.empty_like(tangent)
    width[0] = first[:3, 0]
    for i in range(1, len(centres)):
        t = tangent[i]
        prev = width[i - 1]
        width[i] = unit(prev - t * (t @ prev))
    normal = np.cross(tangent, width)
    length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(centres, axis=0), axis=1))]
    # The other plug points the opposite way. Matching both X axes reverses
    # its normal, putting the two catches on opposite faces of the ribbon.
    end = last[:3, 0]
    twist = np.arctan2(normal[-1] @ end, width[-1] @ end)
    if twist_near is not None:
        twist += 2 * np.pi * round((twist_near - twist) / (2 * np.pi))
    angle = (length * twist / length[-1])[:, None]
    width = np.cos(angle) * width + np.sin(angle) * normal
    normal = np.cross(tangent, width)
    # The 932 section in 933c01's s/933s02.dat has two semicircles of
    # radius 3, centred at ±5. The cable exits at local (0, 0, 14).
    arc = np.linspace(-np.pi / 2, np.pi / 2, 9)
    x, y = 5 + 3 * np.cos(arc), 3 * np.sin(arc)
    return (centres[:, None] + width[:, None] * np.r_[x, -x][:, None]
            + normal[:, None] * np.r_[y, -y][:, None])


def surface(rings):
    """Triangulate between consecutive rings. The two plugs close the ends."""
    other = np.roll(rings, -1, axis=1)
    faces = np.stack((rings[:-1], other[:-1], rings[1:],
                      other[:-1], other[1:], rings[1:]), axis=2)
    return faces.reshape(-1, 3, 3)
