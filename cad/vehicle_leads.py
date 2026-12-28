"""Vehicle lead geometry, plugged in at both ends or with one end still free."""

from functools import cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from flat_cable import sweep, surface
from assembly import lib, placed, shift


@cache
def sockets(design):
    """Locate single and ganged sockets in the actual LDraw subassembly."""
    if Path(design).name == '54732bs01.dat':
        return [np.eye(4)]
    return [matrix @ pose for name, matrix in lib.refs(design)
            for pose in sockets(name)]


def plug(part, port=None):
    """Seat a 933c01 plug. Its cable leaves along local +Z."""
    design, _, placement = part
    poses = sockets(design + '.dat')
    if port is not None and port not in tuple("ABCD1234"):
        raise ValueError(f"Unknown EV3 port {port!r}")
    if port is None:
        socket, = poses
    else:
        row = 'ABCD' if port.isalpha() else '1234'
        side = [m for m in poses if (m[2, 2] < 0) == port.isalpha()]
        socket = sorted(side, key=lambda m: m[0, 3])[row.index(port)]
    return placement @ socket @ shift(0, -17, 9) @ np.diag([1, -1, -1, 1])


def wire_end(matrix):
    return matrix[:3, 3] + 14 * matrix[:3, 2]


def free(points):
    """A free plug follows the end of the drawn run, with its latch on top."""
    z = np.subtract(points[-2], points[-1], dtype=float)
    z /= np.linalg.norm(z)
    x = np.cross((0, 1, 0), z)
    if np.linalg.norm(x) < 1e-8:
        x = np.cross((1, 0, 0), z)
    x /= np.linalg.norm(x)
    matrix = np.eye(4)
    matrix[:3, :3] = np.column_stack([x, np.cross(z, x), z])
    matrix[:3, 3] = points[-1] - 14 * z
    return matrix


def lead(route, items, brick_id):
    """Return points and plug poses, with a twist reference only for routes specifying one."""
    first = shift(*route.get('shift', (0, 0, 0))) @ plug(items[route['device']], route.get('firstPort'))
    points = np.array(route['points'], float)
    last = free(points) if route.get('loose') else plug(items[brick_id], route['port'])
    points = points[:-1] if route.get('loose') else points
    cable = np.array([wire_end(first), *points, wire_end(last)]), (first, last)
    if 'twist_near' in route:
        return (*cable, route['twist_near'])
    return cable


def profile(cable):
    """Sample at about one LDU and clamp the centreline to the two plug exits."""
    points, (first, last), *reference = cable
    knots = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    spline = CubicSpline(knots, points, bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    centres = spline(np.linspace(0, knots[-1], int(np.ceil(knots[-1])) + 1))
    return centres, sweep(centres, first, last, *reference)


def cable_mesh(cable):
    _, rings = profile(cable)
    plugs = [placed(lib.triangles('933c01.dat'), matrix) for matrix in cable[1]]
    return surface(rings), plugs


def register(name, cable, detail=None):
    """Register a flat cable in the variant renderer. Detail 0 or 1 isolates one end."""
    import draw

    _, rings = profile(cable)
    ends = cable[1]
    if detail is not None:
        if detail not in (0, 1):
            raise ValueError("Choose an end of the cable")
        rings = rings[:110] if detail == 0 else rings[-110:]
        ends = [ends[detail]]
    wire = surface(rings)
    plug, colours = draw.coloured("933c01.dat")
    shells = [placed(plug, pose) for pose in ends]
    housing = np.where(colours == 16, 47, colours)
    draw.TUBE[name + ".dat"] = (
        np.concatenate([wire, *shells]),
        np.concatenate([np.full(len(wire), 16), *([housing] * len(shells))]),
    )
    draw.coloured.cache_clear()
    return name
