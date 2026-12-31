"""Steering, fit, insertion and lead access in LDraw units."""
from collections import Counter
from functools import cache
import json
import math
from pathlib import Path
import sys

import numpy as np
import open3d as o3d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / p) for p in ("cad", "cad/variants", "tools/routine-check", "ldraw")]
from assembly import lib, placed, reference
from step_plan import load, reader
from vehicle_leads import lead, wire_end

PLAN, LINES, FRAMES = load(HERE)
PARTS = {i: (s.split()[-1][:-4], int(s.split()[1]), reference(s.split())[1])
         for i, s in LINES.items()}
STEPS = {f.step["id"]: f for f in FRAMES}


def require(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def mesh(i):
    name, _, pose = PARTS[i]
    return placed(lib.triangles(name + ".dat"), pose)


def count():
    """Cross-check the retained LDraw STEP boundaries, plan refs and reader boxes."""
    groups = (HERE / PLAN["source"]).read_text().split("0 STEP")
    total = Counter()
    for group, frame in zip(groups, FRAMES, strict=True):
        ids = [int(line.split()[3]) for line in group.splitlines() if line.startswith("0 !BRICKSTUDIO ID ")]
        require(ids == frame.step["refs"], f"Incorrect STEP at {frame.step['id']}")
        total.update(PARTS[i][0].rstrip("ab") for i in ids)
    stock = json.loads((ROOT / "tools/routine-check/sets.json").read_text())["sets"]["45544"]
    missing = total - Counter(stock)
    require(sum(total.values()) == 83 and not missing, f"Check total and shortfalls {missing}")
    require(set(FRAMES[-1].assembled) == set(LINES) == set(PLAN["cover"]["refs"]), "Incomplete assembly")
    require(reader(PLAN, LINES)["ports"] == {"A": "medium", "B": "large"}, "Port roles")

    print(len(FRAMES), "steps,", sum(total.values()), "placements in one 45544")


def scene(meshes):
    triangles = np.concatenate(list(meshes)).astype("float32")
    target = o3d.t.geometry.RaycastingScene(nthreads=1)
    target.add_triangles(o3d.core.Tensor(triangles.reshape(-1, 3)),
                         o3d.core.Tensor(np.arange(len(triangles)*3, dtype="uint32").reshape(-1, 3)))
    return target


def gap(target, points):
    samples = o3d.core.Tensor(points.reshape(-1, 3).astype("float32"))
    return target.compute_distance(samples, nthreads=1).numpy().min()


def connectors():
    """Approach axes, keyed latch positions and space to unclip each seated plug."""
    require(set(PLAN["routes"]) == set(PLAN["cover"]["routes"]) ==
            set(FRAMES[-1].step["routes"]), "Missing cable on finished robot")
    terminals = []
    for name, route in PLAN["routes"].items():
        port = route["port"]
        require((route["device"], route["cm"]) ==
                {'A': (41, 25), 'B': (1, 25)}[port], "Check lead " + name)
        _, ends = lead(route, PARTS, PLAN["brick"])
        for i, pose in zip([route["device"], PLAN["brick"]], ends):
            shell = placed(lib.triangles("933c01.dat"), pose)
            terminals.append((port, i, pose, shell))
    body = scene(mesh(i) for i in PARTS)
    for port, i, pose, shell in terminals:
        label = f"{port}, part {i}"
        others = [m for _, _, p, m in terminals if p is not pose]
        stage = next(f for f in FRAMES if port in [PLAN["routes"][k]["port"] for k in f.step.get("routes", [])])
        chassis = scene(mesh(j) for j in stage.assembled if j != i)
        plugs = scene(others)
        pins = np.unique(shell.reshape(-1, 3), axis=0)
        path = pins + np.arange(0, 53)[:, None, None] * pose[:3, 2]
        free = min(gap(target, path) for target in (chassis, plugs))
        require(free > .5, "Obstructed plug path at " + label)
        # Local Y is the latch side. Sample a narrow pad just over the catch.
        pad = placed(np.mgrid[2:10, 20:45, 14:19].reshape(3, -1).T, pose)
        access = min(gap(target, pad) for target in (body, plugs))
        require(access > .5, "Blocked release latch at " + label)
        print(f"{label}: exit {wire_end(pose)}, approach gap {free:.1f}, latch gap {access:.1f} LDU")


def flat_leads():
    """Sweep both cables against the other leads and the fitted pack."""
    import vehicle_leads as leads
    from check_vehicle_leads import add, clearance

    items = dict(PARTS)
    items[76] = ("95646c01", *PARTS[76][1:])
    scene = o3d.t.geometry.RaycastingScene(nthreads=1)
    labels = {add(scene, placed(lib.triangles(name + ".dat"), matrix)): i
              for i, (name, _, matrix) in items.items()}
    issues = []
    for key, route in PLAN["routes"].items():
        port = route["port"]
        cable = leads.lead(route, items, PLAN["brick"])
        centres, rings = leads.profile(cable)
        width = rings[:, 4] - rings[:, 13]
        thick = rings[:, 8] - rings[:, 0]
        require(np.allclose(np.linalg.norm(width, axis=1), 16), f"{key} width")
        require(np.allclose(np.linalg.norm(thick, axis=1), 6), f"{key} thickness")
        for index, pose in zip((0, -1), cable[1]):
            require(np.allclose(width[index], 16 * pose[:3, 0]), f"{key} latch alignment")
            require(np.allclose(centres[index], leads.wire_end(pose)), f"{key} end")
        segments = np.diff(centres, axis=0)
        lengths = np.linalg.norm(segments, axis=1)
        tangent = segments / lengths[:, None]
        change = np.linalg.norm(np.diff(tangent, axis=0), axis=1)
        radius = np.min((lengths[:-1] + lengths[1:]) / (2 * np.maximum(change, 1e-9)))
        # Allow 33 LDU per plug from cable exit to plug nose.
        used = (lengths.sum() + 66) / 25
        slack = route["cm"] - used
        t = np.arange(.1, 1, .1)[None, :, None]
        sides = [rings[:, a, None] * (1-t) + rings[:, b, None] * t for a, b in ((8, 9), (17, 0))]
        samples = np.concatenate([rings, *sides, centres[:, None]], axis=1)
        gap, other, location = clearance(scene, labels, samples)
        print(f"{key} to {port} uses {used:.2f} cm, spare {slack:.2f} cm, "
              f"minimum radius {radius:.1f} LDU, gap {gap:.2f} LDU to {other} at {location}")
        if slack <= 0 or radius <= 8 or gap <= .5:
            issues.append(key)
        mesh, plugs = leads.cable_mesh(cable)
        labels[add(scene, np.concatenate([mesh, *plugs]))] = key
    require(not issues, f"Inspect cable length, bend or clearance on {issues}")


def clearance_test():
    from vehicle_leads import profile
    import audit_geometry
    from insert import World

    audit_geometry.setup(lib.zip.filename)
    for pack in ("95646", "95646c01"):
        parts = dict(PARTS)
        parts[76] = (pack, *parts[76][1:])
        world = World([(i, 0, *parts[i]) for i in parts])
        module = [76]
        volume, a, b, offset = world.path(module, set(parts) - set(module), -parts[76][2][:3, 1])
        print("Brick out", pack, volume)
        require(volume <= 350, f"Battery access {a} vs {b} at {offset}")

    # PC mini USB centre from 11033, 16 x 12 mm grip, 40 mm out.
    opening = PARTS[76][2] @ next(m for k, m in lib.refs("99141c01.dat") if k == "11033.dat")
    mouth = opening @ [0, -5, 0, 1]
    print("USB centre", mouth)
    leads = {}
    for key, route in PLAN["routes"].items():
        _, rings = profile(lead(route, PARTS, 76))
        leads[key] = rings.reshape(-1, 3)

    for key, points in [(i, mesh(i).reshape(-1, 3)) for i in PARTS if i != 76] + list(leads.items()):
        x, y, z = points.T
        dx, dy, dz = ((points - mouth[:3]) @ PARTS[76][2][:3, :3]).T
        overlap = (abs(dx) < 20) & (abs(dy) < 15) & (dz > 0) & (dz < 100)
        require(not overlap.any(), f"USB grip hits {key}")
    print("USB grip clears")


def moving():
    """Lower bounds on the yaw sweep, plus a full axle seating and retention check."""
    from scipy.spatial.transform import Rotation
    from insert import World

    pivot = np.array([0., 0., 440.])
    ids = list(range(52, 66)) + list(range(67, 75)) + list(range(80, 86))
    world = World([(i, 0, *parts) for i, parts in PARTS.items()])
    withdrawal = world.path(ids, set(PARTS) - set(ids), [0, 1, 0])
    print("Steering assembly removal", withdrawal)
    require(withdrawal[0] < 350, "Steering obstructed on insertion")
    for i in (67, 68):
        side = -1 if i == 67 else 1
        require(np.allclose(PARTS[i][2][:3, 3], [60*side, 20, 420]), "Stub alignment")
        require((mesh(i)[:, :, 0]*side).min() > 19, "Axles linked")
        for step, x in [(2, 25), (4, 60), (6, 75), (13, 85), (15, 85), (17, 95)]:
            require(np.allclose(PARTS[i+step][2][:3, 3], [x*side, 20, 420]), "Bearing stack")
    # Ground plane from rear tyre (28 mm) to front tyre (15.2 mm).
    pitch = math.atan2(70 - (20 + 38), 420)
    print("Deck pitches forward", round(math.degrees(pitch), 2), "degrees")
    ground = min((70 - p[:, 1] - p[:, 2] * math.tan(pitch)).min()
                 for i in ids if i not in (82, 83) for p in (mesh(i).reshape(-1, 3),))
    print("Lowest other part", round(ground * .4, 2), "mm above the floor")
    # Allow 1 mm tyre deflection, 0.5 mm end play and 0.4 mm from roll.
    require(ground * .4 - 1.9 > .8, "Steering head too low")
    # The round hole of the fixed bearing supports the shaft immediately under the socket.
    require(np.allclose(PARTS[79][2][:3, 3], [0, -60, 440]), "Bearing location")
    require(mesh(62)[:, :, 1].min() < -89, "Shaft insertion")
    clearance = math.inf
    for i in PARTS:
        if i in ids:
            continue
        tris = mesh(i) - pivot
        near = tris[(tris[:, :, 1].max(1) > -70) & (tris[:, :, 2].max(1) > -140)]
        if not len(near):
            continue
        for a in range(-12, 13):
            # Rotate each triangle into the tyre frame and use its bounding box.
            t = near @ Rotation.from_euler("y", a, degrees=True).as_matrix()
            for side in (-1, 1):
                delta = t - [85*side, 20, -20]
                dx, dy, dz = np.maximum(0, np.maximum(delta.min(1), -delta.max(1))).T
                clearance = min(clearance, np.hypot(np.maximum(0, dx-5),
                                                      np.maximum(0, np.hypot(dy, dz)-38)).min())
    # Max radius from yaw axis is below 115 LDU. Include the intervening half-degree.
    bound = min(clearance, 52) - 115 * math.radians(.5)
    print("Full tyre envelope", round(bound * .4, 2), "mm clear")
    require(bound > 9, "Wheel rub")
    # The carrier lies below y=-10. Only the circular spacer and shaft approach the fixed guide.
    body = [i for i in ids if i not in (62, 64, 65)]
    require(min(mesh(i)[:, :, 1].min() for i in body) > -20, "Check bridge")
    fixed = [i for i in (41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 77, 78, 79)]
    require(max(mesh(i)[:, :, 1].max() for i in fixed) < -48, "Check bracket")


if __name__ == "__main__":
    count()
    clearance_test()
    connectors()
    flat_leads()
    moving()
