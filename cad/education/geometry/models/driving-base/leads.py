"""Seat a keyed 933c01 plug at each end of a flat EV3 lead and sweep the ribbon between them.

A route names the device by part ID and the EV3 port by its label. Its points
are the free waypoints between the two plugs, in the coordinates of model.ldr.
With `loose`, that end is not connected yet and the outermost point is where
the cable leaves the spare plug. `moved` is the offset of a device that is not in place yet,
and `out` how far the other plug is pulled out of its port.
"""
from functools import cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from assembly import lib, placed, shift
from flat_cable import surface, sweep, unit

PLUG = "933c01.dat"
BRICK = 73
# The nose is at local z = -19, the cable leaves at z = 14. The latch is on +Y.
EXIT = 14
PLUG_LENGTH = 33
SEAT = shift(0, -17, 9) @ np.diag([1., -1., -1., 1.])


@cache
def sockets(design):
    """Frames of the EV3 sockets moulded into a part."""
    if Path(design).name == "54732bs01.dat":
        return [np.eye(4)]
    return [m @ pose for name, m in lib.refs(design) for pose in sockets(name)]


@cache
def ports(design):
    """Match the sockets of 99141c01 to its labels, seen from the front with the screen up."""
    found = sorted(sockets(design), key=lambda m: m[0, 3])
    rear = [m for m in found if m[2, 2] > 0]
    front = [m for m in found if m[2, 2] < 0]
    if (len(rear), len(front)) != (4, 4):
        raise ValueError("Expected four inputs and four outputs")
    return dict(zip("1234", rear)) | dict(zip("ABCD", front))


def seated(name, matrix, port=None):
    socket = ports(name)[port] if port else sockets(name)[0]
    if not port and len(sockets(name)) != 1:
        raise ValueError(f"Choose a socket on {name}")
    return matrix @ socket @ SEAT


def held(brick, offset, degrees=0):
    """The motion that takes the EV3 off its pins into the hand. It can turn end over end."""
    a = np.radians(degrees)
    turn = np.eye(4)
    turn[1:3, 1:3] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    # The middle of the brick, 35 LDU below the plane of its own origin.
    centre = brick[:3, 3] + 35*brick[:3, 1]
    turn[:3, 3] = centre - turn[:3, :3] @ centre + offset
    return turn


def unplugged(port, brick, reach=420):
    """A lead just pulled out of its port, with its cable running straight out of the picture."""
    seat = seated(*brick, port=port)
    out = 45
    start = tail(seat @ shift(0, 0, out))
    # The cable sinks a little on the way.
    points = [start + seat[:3, 2]*d + np.array([0, .0012*d*d, 0]) for d in (reach, .7*reach, .4*reach, .15*reach)]
    return {"port": port, "loose": "device", "points": np.array(points), "out": out}


def battery_leads(step, routes):
    """The connected leads at a step of the battery section. Each one follows the unit it is plugged into."""
    units = step.get("off", []) + step.get("back", [])
    pose = step.get("ev3") or next(({"offset": by} for ids, by in units if BRICK in ids), None)
    found = {}
    for name in dict.fromkeys(["B", "C", *step.get("leads", {})]):
        route = found[name] = dict(routes[name])
        if name in step.get("leads", {}):
            route["points"] = step["leads"][name]
            route.pop("roll", None)
        if pose:
            route["ev3"] = pose
        for ids, by in units:
            if route["device"] in ids:
                route["moved"] = by
    return found


def tail(pose):
    return pose[:3, 3] + EXIT * pose[:3, 2]


def centreline(points, first, last):
    """Leave each fixed plug straight along its cable stub."""
    knots = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    ends = [(2, np.zeros(3)) if pose is None else (1, sign * pose[:3, 2])
            for pose, sign in ((first, 1), (last, -1))]
    curve = CubicSpline(knots, points, bc_type=tuple(ends))
    return curve(np.linspace(0, knots[-1], int(np.ceil(knots[-1])) + 1))


def pose(at, axis, width):
    """A plug-like frame. Its cable side points along `axis`."""
    m = np.eye(4)
    m[:3, :3] = np.column_stack([width, np.cross(axis, width), axis])
    m[:3, 3] = at - EXIT * axis
    return m


def carry(centres, width):
    """Transport the wide axis along the curve without twisting the ribbon."""
    tangent = unit(np.gradient(centres, axis=0))
    widths = np.empty_like(tangent)
    for i, t in enumerate(tangent):
        width = widths[i] = unit(width - t * (t @ width))
    return tangent, widths


def geometry(route, parts):
    """Centre line, ribbon section and both plug poses. Parts give (name, matrix) by ID.

    `roll` turns the ribbon by some degrees at a waypoint, measured from the untwisted
    ribbon. Use it where a lead has to leave a plug sideways. With `ev3`, the brick is off the
    base with the lead still in its port, see `held`.
    """
    if "ev3" in route:
        name, seat = parts[BRICK]
        parts = {**parts, BRICK: (name, held(seat, **route["ev3"]) @ seat)}
    points = np.array(route["points"], float)
    loose = route.get("loose")
    first = last = None
    if loose != "device":
        first = shift(*route.get("moved", (0, 0, 0))) @ seated(*parts[route["device"]])
        points = np.vstack([tail(first), points])
    if loose != "port":
        last = seated(*parts[BRICK], port=route["port"]) @ shift(0, 0, route.get("out", 0))
        points = np.vstack([points, tail(last)])
    centres = centreline(points, first, last)
    if first is None:
        # Work from the connected end towards the spare plug.
        centres = centres[::-1]
    start = last if first is None else first
    tangent, widths = carry(centres, start[:3, 0])
    cuts, frames = [0], [start]
    for number, degrees in sorted(route.get("roll", []), reverse=first is None):
        i = int(np.argmin(np.linalg.norm(centres - route["points"][number], axis=1)))
        a = np.radians(degrees)
        width = np.cos(a) * widths[i] + np.sin(a) * np.cross(tangent[i], widths[i])
        cuts.append(i)
        frames.append((tangent[i], width))
    if loose:
        # The spare end hangs without a further twist, as a relaxed ribbon would.
        i = cuts[-1]
        width = frames[-1][1] if i else start[:3, 0]
        axis, ends = carry(centres[i:], width)
        end = pose(centres[-1], -axis[-1], ends[-1])
    else:
        end = last
    rings = []
    for k, i in enumerate(cuts):
        t, w = frames[k] if k else (start[:3, 2], start[:3, 0])
        begin = pose(centres[i], t, w)
        if k + 1 < len(cuts):
            j = cuts[k + 1]
            t, w = frames[k + 1]
            finish = pose(centres[j], -t, w)
        else:
            j, finish = len(centres) - 1, end
        rings.append(sweep(centres[i:j+1], begin, finish)[bool(k):])
    rings = np.concatenate(rings)
    if first is None:
        centres, rings = centres[::-1], rings[::-1]
        first = end
    else:
        last = end
    return centres, rings, (first, last)


def length(centres):
    """Millimetres from nose to nose, including both plugs."""
    return .4 * (np.linalg.norm(np.diff(centres, axis=0), axis=1).sum() + 2 * PLUG_LENGTH)


def shells(poses):
    return [placed(lib.triangles(PLUG), m) for m in poses]


def mesh(route, parts):
    _, rings, poses = geometry(route, parts)
    return surface(rings), shells(poses)
