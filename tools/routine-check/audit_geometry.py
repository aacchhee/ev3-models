"""Geometry helpers. Units are LDU (0.4 mm).

setup(LIBRARY_ZIP) uses the connections.py next to this file. Needs numpy and open3d.
"""
import itertools
import sys
from functools import cache
from pathlib import Path

import numpy as np
import open3d as o3d

from connections import placed

sys.dont_write_bytecode = True
# Fixed directions for the ray test. All five must agree that a point is inside.
RAYS = np.array([[.577, .31, .756], [-.62, .71, -.33], [.21, -.83, -.52],
                 [.83, -.27, .41], [-.31, .12, .94]])
RAYS /= np.linalg.norm(RAYS, axis=1)[:, None]


def setup(library):
    global lib, _reference
    from connections import Library, reference
    lib, _reference = Library(Path(library)), reference


@cache
def _triangles(part):
    """Triangles wound outward according to the BFC statements."""
    out, ccw, invert = [], True, False
    for line in lib.text(part).splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "0":
            if len(f) > 2 and f[1] == "BFC":
                invert |= "INVERTNEXT" in f
                ccw = True if "CCW" in f else False if "CW" in f else ccw
        elif f[0] == "1" and len(f) >= 15:
            name, matrix = _reference(f)
            sub = _triangles(lib.resolve(name, None) if lib.text(name) is not None else name)
            if len(sub):
                sub = placed(sub, matrix)
                out.append(sub[:, ::-1] if (np.linalg.det(matrix[:3, :3]) < 0) != invert else sub)
            invert = False
        elif f[0] in ("3", "4"):
            v = np.array(f[2:], float).reshape(-1, 3)
            v = v if ccw else v[::-1]
            out.append(v[None, :3])
            if len(v) == 4:
                out.append(v[None, [0, 2, 3]])
            invert = False
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


@cache
def _mesh(part):
    t = _triangles(part + ".dat").astype(float)
    scene = o3d.t.geometry.RaycastingScene(nthreads=1)
    scene.add_triangles(o3d.core.Tensor(t.reshape(-1, 3).astype(np.float32)),
                        o3d.core.Tensor(np.arange(len(t) * 3, dtype=np.uint32).reshape(-1, 3)))
    corners = t.reshape(-1, 3)
    box = np.array(list(itertools.product(*zip(corners.min(0), corners.max(0)))))
    return scene, np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), box


def bounds(part, matrix):
    w = placed(_mesh(part)[2], matrix)
    return w.min(0), w.max(0)


def inside(part, matrix, points):
    inverse = np.eye(4)
    inverse[:3, :3] = matrix[:3, :3].T
    inverse[:3, 3] = -matrix[:3, :3].T @ matrix[:3, 3]
    points = placed(points, inverse)
    scene, normals, _ = _mesh(part)
    result = np.ones(len(points), bool)
    for d in RAYS:
        rays = np.concatenate([points, np.broadcast_to(d, points.shape)], 1).astype(np.float32)
        hits = scene.list_intersections(o3d.core.Tensor(rays))
        winding = np.zeros(len(points))
        np.add.at(winding, hits["ray_ids"].numpy(), np.sign(normals[hits["primitive_ids"].numpy()] @ d))
        result &= winding > .5
    return result


def shared(a, b):
    """(volume, low corner, high corner) of the space both parts occupy, or None."""
    (la, ha), (lb, hb) = bounds(*a), bounds(*b)
    lo, hi = np.maximum(la, lb), np.minimum(ha, hb)
    if (hi - lo < 3).any():
        return None
    h = max(1.5, (np.prod(hi - lo) / 60000) ** (1 / 3))
    axes = [np.arange(l + h / 2 + .013, u, h) for l, u in zip(lo, hi)]
    p = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    p = p[inside(*a, p)]
    if len(p):
        p = p[inside(*b, p)]
    return (round(len(p) * h ** 3), p.min(0).round().tolist(), p.max(0).round().tolist()) if len(p) else None


def rotation(degrees, axis, pivot):
    a = np.radians(degrees)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    m = np.eye(4)
    m[i, i] = m[j, j] = np.cos(a)
    m[i, j], m[j, i] = -np.sin(a), np.sin(a)
    m[:3, 3] = np.array(pivot, float) - m[:3, :3] @ np.array(pivot, float)
    return m


def shift(x, y, z):
    m = np.eye(4)
    m[:3, 3] = x, y, z
    return m
