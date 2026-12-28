"""Seat a keyed 933c01 plug in each socket and sweep a flat EV3 cable between them."""
from functools import cache
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(CAD), str(CAD / 'variants'), str(CAD / 'variants/simple-sugo-standard')]
import assembly as g
import draw
from flat_cable import sweep, surface

PLUG = '933c01.dat'
# Device, then EV3 port by the X position of its socket.
ENDS = {'A': (73, 57), 'D': (49, -27), 'C': (126, 1), '1': (240, 57), '2': (118, 19),
        '3': (136, -19), '4': (276, -57)}
# Leads drawn before their EV3 end is plugged in, and the two that start at the EV3.
LOOSE = {'gyro': '2', 'touch': '3', 'D-free': 'D', 'colour-free': '1', 'range-free': '4',
         **{f'{p}-{state}': p for p in '23' for state in ('lift', 'swing')},
         **{f'{p}-rest': p for p in 'ACD2314'}}


@cache
def sockets(design):
    if Path(design).name == '54732bs01.dat':
        return [np.eye(4)]
    return [m @ pose for name, m in g.lib.refs(design) for pose in sockets(name)]


def seated(part, x=None):
    """Plug pose in a socket. Local Z leaves the socket, X is the width, +Y the latch."""
    design, _, at = part
    poses = [at @ pose for pose in sockets(design + '.dat')]
    if x is not None:
        side = -1 if x[1] in 'ABCD' else 1
        poses = [p for p in poses if abs(p[0, 3] - x[0]) < .01 and p[2, 3] * side > 0]
    pose, = poses
    return pose @ g.shift(0, -17, 9) @ np.diag([1, -1, -1, 1])


def tail(pose):
    return pose[:3, 3] + 14 * pose[:3, 2]


def port(key):
    return LOOSE.get(key, key)


def ends(key, route, parts):
    """Plug poses at both ends of a lead, in the order of its control points."""
    name = port(key)
    device, x = ENDS[name]
    points = np.array(route['points'], float)
    # A route may name the place where the EV3 is held or laid down.
    brick = np.reshape(route.get('brick', np.eye(4)), (4, 4)) @ seated(parts[205], (x, name))
    if key == name:
        return seated(parts[device]), brick
    first = brick if key in ('colour-free', 'range-free', '1-rest', '4-rest') else seated(parts[device])
    # A loose plug follows the end of the drawn lead. Its width lies level.
    z = points[-2] - points[-1]
    z /= np.linalg.norm(z)
    x = np.cross(route.get('level', [0, 1, 0]), z)
    x /= np.linalg.norm(x)
    last = np.eye(4)
    last[:3, :3] = np.column_stack([x, np.cross(z, x), z])
    last[:3, 3] = points[-1]
    return first, last


def lead(key, route, parts, offset=np.zeros(3)):
    """Centreline, cable rings and the two placed plugs of a lead."""
    first, last = ends(key, route, parts)
    points = np.array(route['points'], float)
    # Start and finish on the cable stubs of the moulded plugs.
    points[0], points[-1] = tail(first), tail(last)
    for i, j, end in ((0, 1, first), (-1, -2, last)):
        axis = end[:3, 2]
        points[j] = points[i] + axis * max(6, (points[j] - points[i]) @ axis)
    stations = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
    curve = CubicSpline(stations, points, bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    count = int(stations[-1] / 2) + 2
    sample = np.linspace(0, stations[-1], count)
    centres = curve(sample)
    # A route can turn the ribbon flat at a control point. Share the twist
    # by length between these places instead of over the whole lead.
    rings, start, frame = [], 0, first
    turns = [(int(np.abs(sample - stations[int(k)]).argmin()), np.array(width, float))
             for k, width in route.get('flat', {}).items()]
    for stop, width in [*turns, (count - 1, None)]:
        if width is None:
            following = last
        else:
            z = centres[stop-1] - centres[stop+1]
            z /= np.linalg.norm(z)
            x = width - z * (z @ width)
            x /= np.linalg.norm(x)
            following = np.eye(4)
            following[:3, :3] = np.column_stack([x, np.cross(z, x), z])
        part = sweep(centres[start:stop+1], frame, following)
        rings.append(part if not start else part[1:])
        # Seen from the next stretch the same section faces the other way.
        start, frame = stop, following @ np.diag([1, -1, -1, 1])
    rings = np.concatenate(rings)
    move = g.shift(*offset)
    return centres + offset, rings + offset, [move @ first, move @ last]


def register(name, lead_spec, end=None, pull=0):
    """Give the shared renderer a flat cable with both moulded plugs as one coloured piece.

    For a close-up keep one plug and the start of its cable, drawn back along the socket.
    """
    centres, rings, plugs = lead(*lead_spec)
    if end is not None:
        plugs = [plugs[end]]
        out = pull * plugs[0][:3, 2]
        rings = (rings[:26] if end == 0 else rings[-26:]) + out
        plugs = [g.shift(*out) @ plugs[0]]
    shell, inks = draw.coloured(PLUG)
    # Narrow facets keep the shading of a turning ribbon even.
    after = np.roll(rings, -1, axis=1)
    fine = [rings + (after - rings) * i / 5 for i in range(5)]
    wire = surface(np.stack(fine, axis=2).reshape(len(rings), -1, 3))
    # Clear housings, gold contacts and a cable stub in the colour of the lead.
    inks = np.where(inks == 16, 47, np.where(inks == 0, 16, inks))
    draw.TUBE[name + '.dat'] = (np.concatenate([wire, *(g.placed(shell, pose) for pose in plugs)]),
                                np.concatenate([np.full(len(wire), 16), *[inks] * len(plugs)]))
    return name
