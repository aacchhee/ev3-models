"""DroidBot Jr lead geometry, plugged in at both ends or with one end still free."""

from functools import cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from flat_cable import sweep, surface
from assembly import lib, placed, shift

BRICK = 90  # part ID of the EV3 in model.ldr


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
    z = np.subtract(points[-2], points[-1])
    z /= np.linalg.norm(z)
    x = np.cross((0, 1, 0), z)
    x /= np.linalg.norm(x)
    matrix = np.eye(4)
    matrix[:3, :3] = np.column_stack([x, np.cross(z, x), z])
    matrix[:3, 3] = points[-1] - 14 * z
    return matrix


def lead(route, items):
    """Return the points of the flexible run and the two rigid plug poses."""
    first = shift(*route.get('shift', (0, 0, 0))) @ plug(items[route['device']])
    points = np.array(route['points'], float)
    last = free(points) if route.get('loose') else plug(items[BRICK], route['port'])
    points = points[:-1] if route.get('loose') else points
    return np.array([wire_end(first), *points, wire_end(last)]), (first, last)


def profile(cable):
    """Sample at about one LDU and clamp the centreline to the two plug exits."""
    points, (first, last) = cable
    knots = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    spline = CubicSpline(knots, points, bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    centres = spline(np.linspace(0, knots[-1], int(np.ceil(knots[-1])) + 1))
    return centres, sweep(centres, first, last)


def cable_mesh(cable):
    _, rings = profile(cable)
    plugs = [placed(lib.triangles('933c01.dat'), matrix) for matrix in cable[1]]
    return surface(rings), plugs
