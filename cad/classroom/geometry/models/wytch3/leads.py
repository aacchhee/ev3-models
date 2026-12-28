"""Wytch3 lead geometry. Both plugs keep their moulded shape in every view."""

from functools import cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from flat_cable import sweep, surface
from assembly import lib, placed, shift

BRICK = 28  # part ID of the EV3 in model.ldr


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


def lead(route, items):
    """Return the points of the flexible run and the two rigid plug poses."""
    first = plug(items[route['device']])
    last = plug(items[BRICK], route['port'])
    return np.array([wire_end(first), *route['points'], wire_end(last)], float), (first, last)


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
