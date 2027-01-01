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
    require(sum(total.values()) == 168 and not missing, f"Check total and shortfalls {missing}")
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
                {'A': (121, 25), 'B': (1, 35)}[port], "Check lead " + name)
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
    items[176] = ("95646c01", *PARTS[176][1:])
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
        parts[176] = (pack, *parts[176][1:])
        world = World([(i, 0, *parts[i]) for i in parts])
        module = [176]
        volume, a, b, offset = world.path(module, set(parts) - set(module), -parts[176][2][:3, 1])
        print("Brick out", pack, volume)
        require(volume <= 350, f"Battery access {a} vs {b} at {offset}")

    # PC mini USB centre from 11033, 16 x 12 mm grip, 40 mm out.
    opening = PARTS[176][2] @ next(m for k, m in lib.refs("99141c01.dat") if k == "11033.dat")
    mouth = opening @ [0, -5, 0, 1]
    print("USB centre", mouth)
    leads = {}
    for key, route in PLAN["routes"].items():
        _, rings = profile(lead(route, PARTS, 176))
        leads[key] = rings.reshape(-1, 3)

    for key, points in [(i, mesh(i).reshape(-1, 3)) for i in PARTS if i != 176] + list(leads.items()):
        x, y, z = points.T
        dx, dy, dz = ((points - mouth[:3]) @ PARTS[176][2][:3, :3]).T
        overlap = (abs(dx) < 20) & (abs(dy) < 15) & (dz > 0) & (dz < 100)
        require(not overlap.any(), f"USB grip hits {key}")
    print("USB grip clears")


def moving():
    """Verify the two closed chains off the chassis. Check travel and steering in deck axes."""
    from insert import World
    from scipy.spatial.transform import Rotation

    world = World([(i, 0, *parts) for i, parts in PARTS.items()])
    deck = PARTS[1][2][:3, :3]
    local = {i: PARTS[i][2][:3, 3] @ deck for i in PARTS}
    for k, side in ((56, -1), (80, 1)):
        loop = list(range(k, k + 24))
        chain = np.array([local[i] for i in loop[2:]])
        require(np.allclose(np.linalg.norm(np.roll(chain, 1, axis=0) - chain, axis=1), 30),
                "Track pitch")
        require(abs(np.linalg.norm(local[k] - local[k+1]) - 180) < .01, "Track centres")
        require(np.allclose(PARTS[k][2][:3, :3], PARTS[k+1][2][:3, :3]), "Align crosses")
        # Slide the closed belt with both sprockets, not individual pieces through the axle.
        sweep = world.path(loop, set(i for i in PARTS if i < 56), [side, 0, 0])
        print("Closed loop", k, "insertion", sweep)
        require(sweep[0] <= 350, "Track hits body")
    top = 15 / math.sin(math.pi / 10) + 14
    # The full belt spans x=52..148 and the wrap envelope is below 65 LDU radius.
    centres = np.array([local[i] for i in (56, 57)])
    inner = min(abs(mesh(i)[:, :, 0]).min() for i in range(58, 80))
    require(inner >= 51.99, "Track offset")
    for i in (1, 6, 7):
        require(abs(mesh(i)[:, :, 0]).max() <= 50.01, "Motor to belt")
    for i in (28, 29):
        require((mesh(i).reshape(-1, 3) @ deck)[:, 1].max() <= -90, "Rail over track")
    # The roller contact and the rear tread define the true floor, independent of camera tilt.
    wheel = local[170]
    pitch = math.atan2(wheel[1] + 38 - top, wheel[2] - centres[1, 2])
    print("Roller pitch", round(math.degrees(pitch), 2), "degrees")
    require(.02 < pitch < .04, "Skis too high or too low")
    # Free tan pivots let the skis sit level. Locate the lower edge when parallel to the floor.
    floor_gap = (wheel[1] + 38 - local[160][1] - 9) * .4
    print("Level runner clearance", round(floor_gap, 2), "mm")
    require(floor_gap > 3.5, "Roller lost contact")
    require(abs(mesh(170)[:, :, 0]).min() > abs(mesh(161)[:, :, 0]).max(), "Tyre rub")
    # Test all steering angles with the pivot as origin. Exclude intended shaft bearing faces.
    centre = local[130]
    turning = np.vstack([mesh(i).reshape(-1, 3)[::3] for i in range(126, 176)
                          if i in PARTS and i != 130]) @ deck - centre
    fixed = scene(mesh(i) for i in PARTS if i < 126 and i != 114)
    for angle in range(-20, 21, 1):
        points = Rotation.from_euler("y", angle, degrees=True).apply(turning) + centre
        clearance = gap(fixed, points[::4] @ deck.T)
        print(angle, round(clearance, 2))
        require(clearance > (2 if abs(angle) <= 11 else .35), f"Steering room at {angle}")
    print("Two belts, two rollers, steering sweep and service paths clear")


if __name__ == "__main__":
    count()
    clearance_test()
    connectors()
    flat_leads()
    moving()
