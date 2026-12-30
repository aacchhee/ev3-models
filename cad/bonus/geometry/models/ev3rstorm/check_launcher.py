"""Turn the crank of the ball launcher a full circle and look for parts in the way.

The launcher hangs on one pin in each red fork. The rod on the crank runs through its
middle and rocks it. Angles are in degrees, lengths in LDU (0.4 mm).
"""
import argparse
from math import asin, atan2, cos, degrees, hypot, radians, sin
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parents[1]), str(ROOT/"cad")]
from connections import Library, placed, reference
import step_plan

FORKS = {454: 463, 456: 439}  # each red fork and its light grey pin
CRANK, PINION, ROD = (444, 445, 452, 460, 461), (449, 450, 451), (458, 459)
LAUNCHER = (453, *FORKS, 455, 457, *range(483, 489))
BALLS = (484, 485, 486)
# Pins and axles in their own holes, and the two gears in mesh.
JOINTS = {(444, 438), (444, 441), (461, 462), (461, 465), (452, 459), (449, 446),
          (449, 390), (449, 477), (445, 450), *FORKS.items()}
# With its nose highest the launcher brushes both side beams and the gear teeth.
# Moving it by less than 0.4 mm, up or forwards, clears them.
TOUCH = {(453, 438): (0, -.9, 0), (453, 462): (0, -.9, 0), (445, 453): (0, .7, -.7)}
MESH = 15  # The drawings show all crosses upright. In mesh the small gear sits half a tooth on.


def rows():
    """Part name and placement by stable ID."""
    return {i: reference(line.split()) for i, line in step_plan.part_rows((HERE/"model.ldr").read_text().splitlines())}


def rock(parts, angle):
    """Angle of the launcher and position of the crank pin. The rod is always in line with the launcher."""
    at = {i: parts[i][1][:3, 3] for i in (439, 444, 452, 453)}
    ahead = parts[438][1][:3, 2]
    up = np.array([0, -ahead[2], ahead[1]])
    pin = at[444] + turn(angle)@(at[452]-at[444])
    y, z = (pin-at[439])@up, (pin-at[439])@ahead
    height, reach = (at[453]-at[439])@up, hypot(y, z)
    if reach <= height:
        raise ValueError(f"The rod cannot reach the crank at {angle} degrees")
    return degrees(atan2(-y, -z) + asin(height/reach)), pin


def turn(angle, axis=(1, 0, 0)):
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + sin(radians(angle))*k + (1-cos(radians(angle)))*k@k


def crossings(a, b, eps=1e-3):
    """Points where an edge of one mesh passes through a face of the other. Touching faces do not count."""
    near = [(t.max(axis=1) > o.min(axis=(0, 1))).all(axis=1) & (t.min(axis=1) < o.max(axis=(0, 1))).all(axis=1)
            for t, o in ((a, b), (b, a))]
    a, b = a[near[0]], b[near[1]]
    low, high = b.min(axis=1), b.max(axis=1)
    found = []
    for start in range(0, len(a), 96):
        part = a[start:start+96]
        i, j = np.nonzero(((part.max(axis=1)[:, None] > low+eps) & (part.min(axis=1)[:, None] < high-eps)).all(axis=2))
        for edges, faces in ((part[i], b[j]), (b[j], part[i])):
            origin, u, v = faces[:, 0], faces[:, 1]-faces[:, 0], faces[:, 2]-faces[:, 0]
            for k in range(3):
                p, way = edges[:, k], edges[:, (k+1) % 3]-edges[:, k]
                h = np.cross(way, v)
                size = np.einsum("ij,ij->i", h, u)
                f = 1/np.where(abs(size) > eps, size, np.nan)
                q = np.cross(p-origin, u)
                r = f*np.einsum("ij,ij->i", p-origin, h)
                s = f*np.einsum("ij,ij->i", way, q)
                t = f*np.einsum("ij,ij->i", v, q)
                hit = (r > eps) & (s > eps) & (r+s < 1-eps) & (t > eps) & (t < 1-eps)
                found.append(p[hit]+t[hit, None]*way[hit])
    return np.concatenate(found) if found else np.empty((0, 3))


def sweep(library, step=5):
    parts = rows()
    mesh = {i: placed(library.triangles(name), at) for i, (name, at) in parts.items()}
    pivot, centre, eye, shaft = (parts[i][1][:3, 3] for i in (439, 444, 452, 449))
    ahead = parts[438][1][:3, 2]
    groups = {i: g for g in (CRANK, PINION, ROD, LAUNCHER) for i in g}
    fixed = [i for i in parts if i not in groups]
    box = {i: (m.min(axis=(0, 1)), m.max(axis=(0, 1))) for i, m in mesh.items()}
    clash, shot, angles = {}, [], []
    for angle in range(0, 360, step):
        nod, pin = rock(parts, angle)
        angles.append(nod)
        ways = {CRANK: (turn(angle), centre, centre), PINION: (turn(3*angle+MESH, ahead), shaft, shaft),
                ROD: (turn(nod), eye, pin), LAUNCHER: (turn(nod), pivot, pivot)}
        now = {}
        for i, group in groups.items():
            rotate, start, end = ways[group]
            now[i] = (mesh[i]-start)@rotate.T + end
            box[i] = now[i].min(axis=(0, 1)), now[i].max(axis=(0, 1))
        moving = list(groups)
        pairs = [(i, j) for i in moving for j in fixed]
        pairs += [(i, j) for k, i in enumerate(moving) for j in moving[k+1:] if groups[i] != groups[j]]
        for i, j in pairs:
            if {(i, j), (j, i)} & JOINTS or (box[i][0] > box[j][1]).any() or (box[j][0] > box[i][1]).any():
                continue
            if len(crossings(now[i]+TOUCH.get((i, j), 0), now.get(j, mesh[j]))):
                if {i, j} == {458, BALLS[0]}:
                    shot.append(angle)
                else:
                    clash.setdefault((i, j), []).append(angle)
    return angles, shot, clash


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", type=int, default=5, help="degrees between two positions of the crank")
    args = parser.parse_args()
    angles, shot, clash = sweep(Library(ROOT/"ldraw/used-parts.zip"), args.step)
    if clash:
        raise SystemExit(f"Parts in the way at these crank angles: {clash}")
    if not shot or len(shot) == len(angles):
        raise SystemExit("The rod must push the lowest ball out and then make room for the next one")
    print(f"Full circle clear in {len(angles)} positions. The launcher rocks {min(angles):.0f} to {max(angles):.0f} degrees.")
    print(f"The rod reaches the lowest ball in {len(shot)} positions and leaves its place free in {len(angles)-len(shot)}.")
