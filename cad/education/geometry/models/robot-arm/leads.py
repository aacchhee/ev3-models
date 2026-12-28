"""Place a keyed 933c01 in each H25 socket and sweep the flat cable between them."""
from functools import cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

import assembly
import draw
from flat_cable import sweep, surface


@cache
def sockets(design):
    if Path(design).name == "54732bs01.dat":
        return [np.eye(4)]
    return [m @ pose for name, m in assembly.lib.refs(design) for pose in sockets(name)]


def seated(part, target):
    design, _, at = part
    # 54732bs01 mouth centre. Select the exact port in a ganged socket.
    socket, = [at @ pose for pose in sockets(design + ".dat")
               if np.allclose((at @ pose @ [0, -18, 0, 1])[:3], target)]
    return socket @ assembly.shift(0, -17, 9) @ np.diag([1, -1, -1, 1])


def tail(pose):
    return pose[:3, 3] + 14 * pose[:3, 2]


def route(spec, pieces, loose=False):
    points = np.array(spec["points"], float)
    first = seated(pieces[spec["device"]], points[0])
    if loose:
        # The loose plug continues the free end through step 43.
        free = spec["free"]
        points = np.vstack([points[:free["until"]], free["tail"]])
        z = points[-2] - points[-1]
        z /= np.linalg.norm(z)
        x = np.cross([0, 1, 0], z)
        x /= np.linalg.norm(x)
        last = assembly.shift(*(points[-1] - 14 * z))
        last[:3, :3] = np.column_stack([x, np.cross(z, x), z])
    else:
        last = seated(pieces[7], points[-1])
    for i, j, end in ((0, 1, first), (-1, -2, last)):
        points[i] = tail(end)
        axis = end[:3, 2]
        points[j] = points[i] + axis * ((points[j] - points[i]) @ axis)
    return points, first, last


def moved(cable, offset):
    """Carry a lead and both plugs along with a loose half."""
    points, first, last = cable
    shift = assembly.shift(*offset)
    return points + offset, shift @ first, shift @ last


def geometry(points, first, last):
    """Clamp the tangent at each end to the cable stub in the moulded plug."""
    stations = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    spline = CubicSpline(stations, points, axis=0,
                         bc_type=((1, first[:3, 2]), (1, -last[:3, 2])))
    sample = np.linspace(0, stations[-1], int(stations[-1]/2) + 2)
    centres = spline(sample)
    rings = sweep(centres, first, last)
    plug, _ = draw.coloured("933c01.dat")
    shells = [assembly.placed(plug, pose) for pose in (first, last)]
    return centres, rings, shells


def register(name, cable, detail=None):
    """Attach the actual latch, housing, contacts and strain relief to the cable."""
    _, rings, shells = geometry(*cable)
    if detail is not None:
        # A remote loop can cross the line of sight to a plug. Keep only
        # this end and the first part of its run in a connector close-up.
        rings = rings[:58] if detail == 0 else rings[-58:]
        shells = [shells[detail]]
    wire = surface(rings)
    _, inks = draw.coloured("933c01.dat")
    housing = np.where(inks == 16, 47, inks)
    draw.TUBE[name + ".dat"] = (np.concatenate([wire, *shells]),
                                 np.concatenate([np.full(len(wire), 16), *([housing] * len(shells))]))
    return name
