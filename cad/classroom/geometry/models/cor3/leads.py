"""COR3 lead geometry. Both plugs keep their moulded shape in every view."""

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
    design, _, placement = part
    found = [placement @ pose for pose in sockets(design + '.dat')]
    if port is None:
        socket, = found
    else:
        row = 'ABCD' if port.isalpha() else '1234'
        group = [m for m in found if (m[2, 2] < 0) == port.isalpha()]
        socket = sorted(group, key=lambda m: m[0, 3])[row.index(port)]
    # 933c01 in the socket frame. Its cable leaves along local +Z.
    return socket @ shift(0, -17, 9) @ np.diag([1, -1, -1, 1])


def wire_end(matrix):
    return matrix[:3, 3] + 14 * matrix[:3, 2]


def lead(routes, name, items, offset=(0, 0, 0)):
    """Return the two rigid plug poses and a flexible run between them."""
    route = routes[name]
    main = routes[route['lead']] if 'lead' in route else route
    first = plug(items[main['device']])
    points = [wire_end(first), *main['points']]
    if 'lead' in route:
        points = np.array(points[:1 + route['until']] + route['tail'], float)
        # The free plug continues the last straight segment.
        z = points[-2] - points[-1]
        z /= np.linalg.norm(z)
        x = np.cross([0, 1, 0] if abs(z[1]) < .9 else [0, 0, 1], z)
        x /= np.linalg.norm(x)
        last = shift(*(points[-1] - 14 * z))
        last[:3, :3] = np.stack([x, np.cross(z, x), z], axis=1)
    else:
        last = plug(items[161], main['port'])
        points = np.array(points + [wire_end(last)], float)
    move = shift(*offset)
    return points + offset, (move @ first, move @ last)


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
