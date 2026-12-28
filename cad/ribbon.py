"""The curve of a flat EV3 cable between two 933c01 plugs, and its checks. Coordinates in LDraw units, 25 LDU are 1 cm.

Points are control points of the centreline. flat = {"3": [x, y, z]} gives the direction of the width at point 3.
"""
import numpy as np
from scipy.interpolate import CubicSpline

from flat_cable import sweep, unit

HOUSING = 31  # LDU from the tip of a plug to its cable.


def tail(pose):
    return pose[:3, 3] + 14 * pose[:3, 2]


def loose(points, level):
    """A plug on the last of these points, in line with the cable. Its latch looks along level."""
    z = unit(points[-2] - points[-1])
    x = unit(np.cross(level, z))
    pose = np.eye(4)
    pose[:3] = np.column_stack([x, np.cross(z, x), z, points[-1]])
    return pose


def cable(points, first, last, flat={}, stub=6):
    """Centreline and cross-sections of a cable between two plug poses. It leaves both plugs straight for stub LDU."""
    points = np.array(points, float)
    # Start and finish on the cable stubs of the moulded plugs.
    points[0], points[-1] = tail(first), tail(last)
    for i, j, end in ((0, 1, first), (-1, -2, last)):
        axis = end[:3, 2]
        points[j] = points[i] + axis * max(stub, (points[j] - points[i]) @ axis)
    stations = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
    curve = CubicSpline(stations, points, bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    sample = np.linspace(0, stations[-1], int(stations[-1] / 2) + 2)
    centres = curve(sample)
    # Share the twist by length between the places where the width is given.
    rings, start, frame = [], 0, first
    turns = [(int(np.abs(sample - stations[int(k)]).argmin()), width) for k, width in flat.items()]
    for stop, width in [*sorted(turns, key=lambda t: t[0]), (len(sample) - 1, None)]:
        following = last
        if width is not None:
            z = unit(centres[stop-1] - centres[stop+1])
            x = unit(np.array(width, float) - z * (z @ np.array(width, float)))
            following = np.eye(4)
            following[:3, :3] = np.column_stack([x, np.cross(z, x), z])
        part = sweep(centres[start:stop+1], frame, following)
        rings.append(part if not start else part[1:])
        # Seen from the next stretch the same section faces the other way.
        start, frame = stop, following @ np.diag([1, -1, -1, 1])
    return centres, np.concatenate(rings)


def bends(centres, rings):
    """Length with both plugs in cm, least bend radius over the flat and on edge in mm."""
    arc = np.r_[0, np.linalg.norm(np.diff(centres, axis=0), axis=1).cumsum()]
    along = unit(np.gradient(centres, arc, axis=0))
    bend = np.gradient(along, arc, axis=0)
    width = unit(rings[:, 4] - rings[:, 13])
    edge = (bend * width).sum(1)
    flat = np.linalg.norm(bend - edge[:, None] * width, axis=1)
    return (arc[-1] + 2*HOUSING) / 25, .4/flat.max(), .4/abs(edge).max()


def twist(centres, rings):
    """How fast the cable turns about itself, in degrees per mm. Measured over 20 mm."""
    arc = .4*np.r_[0, np.linalg.norm(np.diff(centres, axis=0), axis=1).cumsum()]
    along, width = unit(np.gradient(centres, arc, axis=0)), unit(rings[:, 4] - rings[:, 13])
    rate = np.degrees((np.gradient(width, arc, axis=0) * np.cross(along, width)).sum(1))
    turned = np.r_[0, ((rate[1:] + rate[:-1]) / 2 * np.diff(arc)).cumsum()]
    ends = np.minimum(arc + 20, arc[-1])
    return float(abs(np.interp(ends, arc, turned) - np.interp(np.maximum(ends-20, 0), arc, turned)).max() / 20)


def scene(triangles):
    import open3d as o3d
    corners = np.concatenate([np.reshape(t, (-1, 3)) for t in triangles]).astype(np.float32)
    view = o3d.t.geometry.RaycastingScene()
    view.add_triangles(o3d.core.Tensor(corners), o3d.core.Tensor(
        np.arange(len(corners), dtype=np.uint32).reshape(-1, 3)))
    return view


def seen(view, point, eye):
    """Whether a camera on the side eye sees this point past the solids in view."""
    import open3d as o3d
    ray = np.r_[point, unit(np.array(eye[:3], float))].astype(np.float32)[None]
    return bool(np.isinf(view.cast_rays(o3d.core.Tensor(ray))['t_hit'].numpy()[0]))


def gap(view, rings):
    """Least distance in mm from the cable to the solids in view, 0 if it runs through one."""
    import open3d as o3d
    # Close each 18-point section with points across its two flat faces. The first and last 8 LDU stay in the plugs.
    t = np.linspace(0, 1, 6)[1:-1, None]
    faces = [rings[:, i, None] * (1-t) + rings[:, j, None] * t for i, j in ((8, 9), (17, 0))]
    skin = np.concatenate([rings, *faces], axis=1)[4:-4]
    rays = np.concatenate([skin[:-1], np.diff(skin, axis=0)], axis=2).reshape(-1, 6).astype(np.float32)
    if (view.cast_rays(o3d.core.Tensor(rays))['t_hit'].numpy() < 1).any():
        return 0.
    return .4 * float(view.compute_distance(o3d.core.Tensor(skin.reshape(-1, 3).astype(np.float32))).numpy().min())


def quads(rings):
    """The cable as LDraw lines, for renderers that read a parts library."""
    for ring, after in zip(rings, rings[1:]):
        for i in range(len(ring)):
            face = [ring[i-1], ring[i], after[i], after[i-1]]
            yield "4 16 " + " ".join(f"{v:.3f}" for v in np.ravel(face))
