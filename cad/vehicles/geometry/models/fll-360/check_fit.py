"""Check cart clearances against the installed parts, including both EV3 battery options."""
from pathlib import Path
import sys

import numpy as np
import open3d as o3d
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
sys.path[:0] = [str(CAD), str(CAD.parent / "tools/routine-check"), str(CAD / "variants")]

from assembly import lib, placed, reference
from geometry import init
from insert import TOL, World
from step_plan import load
from vehicle_leads import lead


def scene(triangles):
    faces = np.concatenate(list(triangles)).reshape(-1, 3).astype(np.float32)
    model = o3d.t.geometry.RaycastingScene()
    model.add_triangles(o3d.core.Tensor(faces), o3d.core.Tensor(np.arange(len(faces), dtype=np.uint32).reshape(-1, 3)))
    return model


def gap(model, points):
    samples = np.asarray(points, dtype=np.float32).reshape(-1, 3)
    return float(model.compute_distance(o3d.core.Tensor(samples)).numpy().min())


def plugs(plan, items, meshes):
    """Sweep both plugs. Check the release lip with neighbouring plugs seated."""
    plugs = {}
    for key, route in plan["routes"].items():
        _, poses = lead(route, items, plan["brick"])
        for end, owner in enumerate((route["device"], plan["brick"])):
            pose = poses[end]
            plugs[key, end] = owner, pose, placed(lib.triangles("933c01.dat"), pose)
    for key, (owner, pose, shell) in plugs.items():
        rest = [mesh for i, mesh in meshes.items() if i != owner]
        rest.extend(tri for k, (_, _, tri) in plugs.items() if k != key)
        elsewhere = scene(rest)
        vertices = np.unique(shell.reshape(-1, 3), axis=0)
        sweep = vertices + np.linspace(0, 32, 33)[:, None, None] * pose[:3, 2]
        clearance = gap(elsewhere, sweep)
        # The release lip is offset to one side. Test top and side access.
        shaft = scene([meshes[owner]])
        pads = {"top": np.mgrid[2:10,20:45,14:19], "left": np.mgrid[-34:10,20:30,14:19],
                "right": np.mgrid[2:46,20:30,14:19]}
        access = []
        for side, grid in pads.items():
            pad = placed(grid.reshape(3, -1).T, pose)
            if min(gap(elsewhere, pad), gap(shaft, pad)) > .5:
                access.append(side)
        if clearance < .5 or not access or gap(shaft, vertices) > .1:
            raise ValueError((key, owner, clearance, access))
        print(key, "plug clearance", round(clearance, 2), "LDU, latch", access, flush=True)



def wheels(items, meshes):
    """Check both complete wheel stacks and the tangent plane of all three supports."""
    def centre(i):
        return items[i][2][:3, 3]

    def radius(i):
        offset = meshes[i].reshape(-1, 3) - centre(i)
        return np.linalg.norm(offset[:, 1:], axis=1).max()

    def span(mesh, side):
        x = mesh[..., 0] * side
        return x.min(), x.max()

    if not np.isclose(centre(76)[0] - centre(74)[0], 300):
        raise ValueError("The wheel track must be 120 mm")
    for side, motor, axle, bush, rim, tyre, outer in [(-1, 31, 69, 70, 73, 74, 77),
                                                       (1, 32, 71, 72, 75, 76, 78)]:
        # A 7L axle spans the double hub, the inner bush, rim and outer bush.
        # LDraw rounds the two tips 0.5 LDU in from the nominal axle ends.
        start, end = span(meshes[axle], side)
        hub = placed(lib.triangles("99617c01.dat"), items[motor][2])
        inner, face = span(hub, side)
        a, b = span(meshes[bush], side)
        c, d = span(meshes[outer], side)
        if not np.allclose([start, face, b, c, end],
                           [inner, a, side * centre(rim)[0]-20, side * centre(rim)[0]+20, d], atol=.6):
            raise ValueError("Axle or collar depth", motor, inner, face, start, end)
        for i in (motor, axle, bush, rim, outer):
            if not np.allclose(centre(i)[1:], centre(tyre)[1:]):
                raise ValueError("Off-axis wheel", i)
        if not np.isclose(radius(tyre), 70, atol=.05):
            raise ValueError("Expected a 56 mm tyre")
        # Enclose the revolving tyre and rim by a cylinder, and each fixed
        # triangle by its box. Their separation is a conservative lower bound.
        x1, x2 = span(meshes[tyre], side)
        stationary = np.concatenate([m for k, m in meshes.items() if k not in (axle, bush, rim, tyre, outer)])
        low = stationary.min(axis=1)
        high = stationary.max(axis=1)
        x = stationary[..., 0] * side
        across = np.maximum(0, np.maximum(x.min(axis=1)-x2, x1-x.max(axis=1)))
        yz = np.maximum(0, np.maximum(low-centre(tyre), centre(tyre)-high))[:, 1:]
        around = np.maximum(0, np.linalg.norm(yz, axis=1) - radius(tyre))
        distance = np.hypot(across, around).min()
        print(motor, "tyre sweep clearance at least", round(distance * .4, 2), "mm", flush=True)
        if distance < 4.9:
            raise ValueError("Tyre clearance", tyre, distance)

    # LDraw Y points down. Pitch the floor normal until the steel ball and
    # tyres touch the same plane. The ball is a sphere, the rollers are round.
    ball = np.linalg.norm(meshes[68].reshape(-1, 3) - centre(68), axis=1).max()
    hub = centre(74)
    r = radius(74)

    def normal(pitch):
        return np.array([0, np.cos(pitch), np.sin(pitch)])

    pitch = brentq(lambda a: (centre(68)-hub) @ normal(a) + ball - r, -.1, .1)
    down = normal(pitch)
    floor = hub @ down + r
    if abs(centre(76) @ down + radius(76) - floor) > .05:
        raise ValueError("Uneven drive wheels")
    for roller in (81, 85):
        height = (floor - centre(roller) @ down - radius(roller)) * .4
        print(roller, "roller height", round(height, 2), "mm", flush=True)
        if not 1 <= height <= 2:
            raise ValueError("Roller clearance", height)
    for i, mesh in meshes.items():
        if i not in (68, 74, 76, 81, 85) and (mesh @ down).max() >= floor:
            raise ValueError("Unexpected floor contact", i)


def modules(frames, items):
    """Sweep preassembled units as one piece along their mounting pins."""
    body = World([(key, 0, *part) for key, part in items.items()])
    for frame in frames:
        step = frame.step
        if step["id"] not in ("mount-motors", "mount-tees", "mount-braces", "mount-rollers"):
            continue
        # The four roller pins are pressed into the EV3 before the beams.
        fixed = set(frame.before) | set(step["refs"])
        for ids, offset in frame.pull:
            if not set(ids) <= set(step["join"]):
                continue
            travel = np.linalg.norm(offset)
            volume, moving, obstacle, at = body.path(ids, fixed, np.asarray(offset) / travel, reach=travel)
            if volume > TOL:
                raise ValueError("Blocked insertion", step["id"], moving, obstacle, at, volume)
            print(step["id"], ids, "maximum additional overlap", volume, "LDU³", flush=True)
            fixed.update(ids)


def main():
    init(lib.zip.filename)
    plan, rows, frames = load(HERE)
    items = {}
    for i in frames[-1].assembled:
        fields = rows[i].split()
        name, matrix = reference(fields)
        items[i] = Path(name).stem, int(fields[1]), matrix
    for design in ("95646", "95646c01"):
        print("EV3", design, flush=True)
        items[1] = design, items[1][1], items[1][2]
        meshes = {i: placed(lib.triangles(p + ".dat"), pose) for i, (p, _, pose) in items.items()}
        wheels(items, meshes)
        modules(frames, items)
        plugs(plan, items, meshes)


if __name__ == "__main__":
    main()
