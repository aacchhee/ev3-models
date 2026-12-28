"""Locate each keyed EV3 plug from its LDraw socket and sweep flat leads."""
from functools import cache
from pathlib import Path

import numpy as np

from pictures import parts, g, draw, plan
from flat_cable import sweep, surface


@cache
def sockets(name):
    if Path(name).name == '54732bs01.dat':
        return [np.eye(4)]
    return [m @ child for part, m in g.lib.refs(name) for child in sockets(part)]


def plug(key, port=None):
    name, _, pose = parts[key]
    choices = sockets(name + '.dat')
    if port is None:
        socket, = choices
    else:
        row = 'ABCD' if port.isalpha() else '1234'
        bank = sorted((s for s in choices if (s[2, 2] < 0) == port.isalpha()),
                      key=lambda s: s[0, 3])
        socket = bank[row.index(port)]
    seat = np.diag([1., -1., -1., 1.])
    seat[:3, 3] = 0, -17, 9
    return pose @ socket @ seat


def tail(transform):
    return transform[:3, 3] + 14 * transform[:3, 2]


def cable(route):
    """Interpolate smooth centre lines, tangent to both outgoing plug tails."""
    from scipy.interpolate import CubicSpline

    first, last = plug(route['part']), plug(23, route['port'])
    knots = np.array([tail(first), *route['via'], tail(last)])
    marks = np.r_[0., np.cumsum(np.linalg.norm(np.diff(knots, axis=0), axis=1))]
    spline = CubicSpline(marks, knots, bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    samples = np.linspace(0, marks[-1], int(np.ceil(marks[-1])) + 1)
    centres = spline(samples)
    return first, last, centres, sweep(centres, first, last)


def ribbon(name, rings, colour):
    """Draw the rounded flat section with the same mesh the route check samples."""
    faces = surface(rings)
    draw.TUBE[name + '.dat'] = faces, np.full(len(faces), 16, dtype=np.int32)
    return name, colour, np.eye(4), np.zeros(3)


def straight(name, pose, length, colour):
    """Show only the plug end for a loose lead."""
    direction = pose[:3, 2]
    tip = tail(pose)
    opposite = pose.copy()
    opposite[:3, 2] = -direction
    return ribbon(name, sweep([tip, tip + length * direction], pose, opposite), colour)


def fitted(frame, routes, tags):
    step = frame.step
    key = step['id']
    segment = plan['partial'].get(plan['retainedLead'].get(key, key))
    pieces, labels = [], []
    for name in routes:
        route = plan['routes'][name]
        device = route['part']
        colour = route['colour']
        mesh = f'lead-{key}-{name}'
        if segment:
            pose = plug(device)
            if not segment.get('loose'):
                for group, shift in frame.pull:
                    if device in group:
                        pose[:3, 3] += shift
            pieces.extend([('933c01', 47, pose, np.zeros(3)),
                           straight(mesh, pose, segment['length'], colour)])
        else:
            first, last, _, rings = cable(route)
            pieces.extend([('933c01', 47, pose, np.zeros(3)) for pose in (first, last)])
            pieces.append(ribbon(mesh, rings, colour))
            if name in tags:
                labels.append((route['port'], tail(last), 0, -63, colour))
    return pieces, labels
