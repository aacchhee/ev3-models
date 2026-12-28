"""Flat EV3 cables with a keyed 933c01 plug in each socket, for models drawn with cad/variants/draw.py.

A route in plan.json holds the centreline of a cable as control points, with its length, colour and:
    "from": placement id and "to": [EV3 placement id, port]   sockets that hold the two plugs
    "flat": {"3": [x, y, z]}   direction of the width of the cable at that control point
    "level": [x, y, z]         side of the latch of a plug that is still loose
Leave out "from" or "to" for a loose plug. It then sits on that end of the points.
"""
from functools import cache

import numpy as np
from scipy.interpolate import CubicSpline

import assembly as g
from flat_cable import surface, sweep, unit

PLUG = '933c01.dat'
SOCKET = '54732bs01.dat'
# Sockets of the EV3 brick by their X position. A to D are at +Z, 1 to 4 at -Z.
PORTS = {'A': -57, 'B': -29, 'C': -1, 'D': 27, '1': -57, '2': -19, '3': 19, '4': 57}
HOUSING = 31  # LDU from the tip of a plug to its cable.


@cache
def sockets(design):
    if design.split('/')[-1].split('\\')[-1] == SOCKET:
        return [np.eye(4)]
    return [m @ pose for name, m in g.lib.refs(design) for pose in sockets(name)]


def seated(part, port=None):
    """Plug pose in a socket. Local Z leaves the socket, X is the width, +Y the latch."""
    design, _, at = part
    poses = sockets(design + '.dat')
    if port:
        side = 1 if port in 'ABCD' else -1
        poses = [p for p in poses if abs(p[0, 3] - PORTS[port]) < .1 and p[2, 3] * side > 0]
    pose, = poses
    return at @ pose @ g.shift(0, -17, 9) @ np.diag([1, -1, -1, 1])


def tail(pose):
    return pose[:3, 3] + 14 * pose[:3, 2]


def loose(points, level):
    """A plug on the last of these points, in line with the cable. Its latch looks along level."""
    z = unit(points[-2] - points[-1])
    x = unit(np.cross(level, z))
    pose = np.eye(4)
    pose[:3] = np.column_stack([x, np.cross(z, x), z, points[-1]])
    return pose


def ends(route, parts):
    points = np.array(route['points'], float)
    level = route.get('level', [0, -1, 0])
    first = seated(parts[route['from']]) if 'from' in route else loose(points[::-1], level)
    last = seated(parts[route['to'][0]], route['to'][1]) if 'to' in route else loose(points, level)
    return first, last


def lead(route, parts, offsets=(0, 0)):
    """Centreline, cable rings and the two plug poses. offsets move the two plugs with a unit that is pulled out."""
    first, last = (g.shift(*(np.zeros(3) + move)) @ pose for pose, move in zip(ends(route, parts), offsets))
    points = np.array(route['points'], float)
    # Start and finish on the cable stubs of the moulded plugs.
    points[0], points[-1] = tail(first), tail(last)
    for i, j, end in ((0, 1, first), (-1, -2, last)):
        axis = end[:3, 2]
        points[j] = points[i] + axis * max(6, (points[j] - points[i]) @ axis)
    stations = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
    curve = CubicSpline(stations, points, bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    sample = np.linspace(0, stations[-1], int(stations[-1] / 2) + 2)
    centres = curve(sample)
    # Share the twist by length between the places where the width is given.
    rings, start, frame = [], 0, first
    turns = [(int(np.abs(sample - stations[int(k)]).argmin()), width) for k, width in route.get('flat', {}).items()]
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
    return centres, np.concatenate(rings), [first, last]


def bends(centres, rings):
    """Length with both plugs in cm, least bend radius over the flat and on edge in mm."""
    arc = np.r_[0, np.linalg.norm(np.diff(centres, axis=0), axis=1).cumsum()]
    along = unit(np.gradient(centres, arc, axis=0))
    bend = np.gradient(along, arc, axis=0)
    width = unit(rings[:, 4] - rings[:, 13])
    edge = (bend * width).sum(1)
    flat = np.linalg.norm(bend - edge[:, None] * width, axis=1)
    return (arc[-1] + 2*HOUSING) / 25, .4/flat.max(), .4/abs(edge).max()


def solid(draw, name, centres, rings, plugs):
    """Give the shared renderer one coloured piece with the cable and both moulded plugs."""
    shell, inks = draw.coloured(PLUG)
    # Narrow facets keep the shading of a turning cable even.
    after = np.roll(rings, -1, axis=1)
    fine = [rings + (after - rings) * i / 5 for i in range(5)]
    wire = surface(np.stack(fine, axis=2).reshape(len(rings), -1, 3))
    # Clear housings, gold contacts and a cable stub in the colour of the cable.
    inks = np.where(inks == 16, 47, np.where(inks == 0, 16, inks))
    draw.TUBE[name + '.dat'] = (np.concatenate([wire, *(g.placed(shell, pose) for pose in plugs)]),
                                np.concatenate([np.full(len(wire), 16), *[inks] * len(plugs)]))
    return name


def scene(triangles):
    import open3d as o3d
    corners = np.concatenate([np.reshape(t, (-1, 3)) for t in triangles]).astype(np.float32)
    view = o3d.t.geometry.RaycastingScene()
    view.add_triangles(o3d.core.Tensor(corners), o3d.core.Tensor(
        np.arange(len(corners), dtype=np.uint32).reshape(-1, 3)))
    return view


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


def solids(rings, plugs):
    """Triangles of a cable and its two plugs, for the check against other cables."""
    shell = g.lib.triangles(PLUG)
    return [surface(rings), *(g.placed(shell, pose) for pose in plugs)]


def check(name, route, parts, view, offsets=(0, 0)):
    """Stop when a cable is too short, bends too sharply or touches a part."""
    centres, rings, plugs = lead(route, parts, offsets)
    length, flat, edge = bends(centres, rings)
    free = gap(view, rings)
    print(f"{name}: {length:.1f} of {route['cm']} cm from tip to tip, bends {flat:.1f} mm over the flat and "
          f"{edge:.1f} mm on edge, {free:.1f} mm from the parts")
    if length > route['cm'] or flat < 3.5 or edge < 8 or free <= .5:
        raise ValueError(f'Check cable {name}')
    return rings, plugs
