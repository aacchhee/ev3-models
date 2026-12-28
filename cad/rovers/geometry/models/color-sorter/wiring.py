"""Flat EV3 leads with a keyed 933c01 plug at each end. Coordinates in LDraw units.

A route names the EV3 port, the device by its part ID and the length sold in cm. Its
points lie between the two cable exits, starting at the EV3. A loose lead ends in a
spare plug, and its last point is where the cable leaves that plug.
"""
from functools import cache
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import BSpline, CubicSpline
from scipy.linalg import solveh_banded
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(CAD), str(CAD / 'variants'), str(CAD / 'variants/simple-sugo-standard')]
import assembly as g
from flat_cable import surface, sweep, unit

PLUG = '933c01.dat'
BRICK = 45
# X position of each socket on the EV3. Inputs face the front, outputs the back.
PORTS = {'1': 57, '3': -19, 'D': -27, 'A': 57}
# The nose of the plug is at local z = -19 and its cable leaves at z = 14. The latch is on +Y.
EXIT = 14
HOUSING = 33
# Out of the inputs. The outputs face the other way.
AXIS = np.array([0., .6, .8])
# Bending a flat strip across its width takes about four times the energy of twisting it.
EDGE = 4.5


@cache
def placed():
    """Design and pose of every part, by ID."""
    rows = [line.split() for line in (HERE / 'model.ldr').read_text().splitlines() if line.startswith('1 ')]
    return {i: g.reference(row) for i, row in enumerate(rows, 1)}


@cache
def sockets(design):
    if Path(design).name == '54732bs01.dat':
        return [np.eye(4)]
    return [m @ pose for name, m in g.lib.refs(design) for pose in sockets(name)]


@cache
def seated(part, port=None):
    """Pose of the plug clicked into a part. Local Z leaves the socket and X is its width."""
    design, at = placed()[part]
    poses = [at @ pose for pose in sockets(design)]
    if port:
        side = 1 if port in '1234' else -1
        poses = [p for p in poses if abs(p[0, 3]-PORTS[port]) < .01 and p[2, 2]*side < 0]
    pose, = poses
    return pose @ g.shift(0, -17, 9) @ np.diag([1., -1., -1., 1.])


def tail(pose):
    return pose[:3, 3] + EXIT*pose[:3, 2]


def even(curve, stop, spacing=2.):
    """Points at equal distances along a parametric curve."""
    fine = curve(np.linspace(0, stop, 1200))
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    marks = np.linspace(0, arc[-1], int(np.ceil(arc[-1]/spacing))+1)
    return np.array([np.interp(marks, arc, col) for col in fine.T]).T


def through(points, first, last):
    """Leave each fixed plug straight along its cable stub. A loose end is free."""
    knots = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    ends = (1, first[:3, 2]), (2, np.zeros(3)) if last is None else (1, -last[:3, 2])
    return even(CubicSpline(knots, points, bc_type=ends), knots[-1])


def feeder(a, b, length):
    """Store the slack high behind the chute, at the same length in every position."""
    t = -AXIS
    x = b[0]

    def path(height):
        controls = [a, a+t*24, a+t*98, [56, -320, -545], [0, 65-height, -545], [(a[0]+x)/2, -height, -421],
                    [x, -height, -340], b+t*147, b+t*24, b]
        return BSpline([0]*4+[1, 2, 3, 4, 5, 6]+[7]*4, controls, 3)

    def excess(height):
        return np.linalg.norm(np.diff(path(height)(np.linspace(0, 7, 400)), axis=0), axis=1).sum()-length

    return even(path(brentq(excess, 400, 900)), 7)


def lay(centres, first, last=None, moving=False):
    """Width of the ribbon along its path. It twists so that it bends over its flat faces."""
    tangent = unit(np.gradient(centres, axis=0))
    tangent[0] = first[:3, 2]
    if last is not None:
        tangent[-1] = -last[:3, 2]
    width = np.empty_like(tangent)
    width[0] = first[:3, 0]
    for i, t in enumerate(tangent[1:], 1):
        width[i] = unit(width[i-1] - t*(t @ width[i-1]))
    normal = np.cross(tangent, width)
    step = np.linalg.norm(centres[-1]-centres[-2])
    bend = np.gradient(tangent, axis=0)/step
    u, v = (bend*width).sum(1), (bend*normal).sum(1)
    count = len(centres)
    if last is None:
        targets = [None]
    else:
        end = last[:3, 0]
        twist = np.arctan2(normal[-1] @ end, width[-1] @ end)
        full = 2*np.pi
        # The moving lead keeps one sense of twist. Elsewhere take the easiest way round.
        targets = [twist % full - full] if moving else twist + full*np.array([-1, 0, 1])
    best = None
    for target in targets:
        for start in (0,) if moving else (0, -np.pi/2, np.pi/2):
            # Newton steps on the bending and twisting energy, with the plugs holding the ends.
            angle = np.linspace(0, start if target is None else target, count)
            if target is not None:
                angle += start*np.sin(np.linspace(0, np.pi, count))
            for _ in range(60):
                edge, flat = u*np.cos(angle)+v*np.sin(angle), -u*np.sin(angle)+v*np.cos(angle)
                force = np.zeros(count)
                turn = np.diff(angle)/step
                force[:-1] -= turn
                force[1:] += turn
                force += EDGE*edge*flat*step
                stiff = np.full(count, 2/step) + EDGE*flat**2*step
                stiff[-1] -= 1/step
                force[0] = 0
                stiff[0] = 1e9
                if target is not None:
                    force[-1] = 0
                    stiff[-1] = 1e9
                change = solveh_banded(np.vstack([np.full(count, -1/step), stiff]), -force)
                angle += change
                if abs(change).max() < 1e-5:
                    break
            edge = u*np.cos(angle)+v*np.sin(angle)
            energy = (EDGE*edge**2).sum()*step + (np.diff(angle)**2).sum()/step
            if best is None or energy < best[0]-1e-9:
                best = energy, angle
    angle = best[1][:, None]
    return tangent, np.cos(angle)*width + np.sin(angle)*normal


def pose(at, axis, width):
    """Frame of a plug whose cable starts at a point and leaves along an axis."""
    m = np.eye(4)
    m[:3, :3] = np.column_stack([width, np.cross(axis, width), axis])
    m[:3, 3] = at - EXIT*axis
    return m


class Lead:
    """One lead with the centre line, the sections of its ribbon and the poses of its plugs."""

    def __init__(self, spec, dx=0, dy=0, brick=np.eye(4)):
        first = brick @ seated(BRICK, spec['port'])
        move = g.shift(dx, dy, 0)
        last = move @ seated(spec['device']) if 'device' in spec else None
        if 'loop' in spec:
            centres = feeder(tail(first), tail(last), spec['stock']*25 - 2*HOUSING)
        else:
            points = [tail(first), *np.array(spec['points'], float)]
            if last is not None:
                points.append(tail(last))
            centres = through(np.array(points), first, last)
        tangent, width = lay(centres, first, last, 'loop' in spec)
        # Pass the turn of the ribbon to the shared sweep in short stretches.
        stops = np.linspace(0, len(centres)-1, max(2, len(centres)//12)).astype(int)
        rings, begin = [], first
        for i, j in zip(stops, stops[1:]):
            finish = last if j == stops[-1] and last is not None else pose(centres[j], -tangent[j], width[j])
            part = sweep(centres[i:j+1], begin, finish)
            rings.append(part if not i else part[1:])
            begin = pose(centres[j], tangent[j], width[j])
        self.centres, self.rings = centres, np.concatenate(rings)
        self.plugs = [first, finish]

    @property
    def millimetres(self):
        """From nose to nose, the way the leads are sold."""
        return .4*(np.linalg.norm(np.diff(self.centres, axis=0), axis=1).sum() + 2*HOUSING)

    def moved(self, offset):
        other = object.__new__(Lead)
        other.centres, other.rings = self.centres+offset, self.rings+offset
        other.plugs = [g.shift(*offset) @ m for m in self.plugs]
        return other

    def bends(self):
        """Least radius over the flat faces and across the width, at each point in LDU."""
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.centres, axis=0), axis=1))]
        along = unit(np.gradient(self.centres, arc, axis=0))
        bend = np.gradient(along, arc, axis=0)
        width = unit(self.rings[:, 4]-self.rings[:, 13])
        edge = (bend*width).sum(1)
        flat = np.linalg.norm(bend-edge[:, None]*width, axis=1)
        return 1/np.maximum(flat, 1e-9), 1/np.maximum(abs(edge), 1e-9)


def threading(spec):
    """A loose lead held straight out of its port, the way its free plug goes through the frame."""
    start = tail(seated(BRICK, spec['port']))
    length = spec['stock']*25 - 2*HOUSING
    return Lead({**spec, 'points': [start+AXIS*length*q for q in (.25, .5, .75, 1)]})
