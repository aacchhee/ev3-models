"""Passive Scoop fit, insertion, swept wheel clearance and lead access in LDraw units."""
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
        total.update(PARTS[i][0] for i in ids)
    stock = json.loads((ROOT / "tools/routine-check/sets.json").read_text())["sets"]["45544"]
    missing = total - Counter(stock)
    require(sum(total.values()) == 82 and not missing, f"Check total and shortfalls {missing}")
    require(set(FRAMES[-1].assembled) == set(LINES) == set(PLAN["cover"]["refs"]), "Incomplete assembly")
    require(reader(PLAN, LINES)["ports"] == {"B": "large", "C": "large", "4": "ultrasonic"}, "Port roles")
    sections = PLAN["drawing"]
    for name, ids in (("scoop-forks", [18, 19, 20]), ("arch-pins", [1, 67, 69]),
                      ("drive-axles", [33, 74, 73])):
        section = sections[name]["section"]
        require([*section["parts"], section["axle"]] == ids, "Check section " + name)
    print(len(FRAMES), "steps,", sum(total.values()), "placements in one 45544")


def travel():
    """Check the joined units along the actual direction of the exploded view."""
    import audit_geometry
    from insert import World

    audit_geometry.setup(lib.zip.filename)
    # Each fork slides over the tip before an axle closes the joint.
    fork = STEPS["scoop-forks"]
    approach = PLAN["drawing"]["scoop-forks"]["approach"]
    offsets = {i: np.asarray(offset) for group, offset in approach["pull"] for i in group}
    stand = World([(i, 0, *PARTS[i]) for i in fork.step["refs"]])
    for beam, clip in ((18, 19), (21, 22)):
        direction = offsets[clip] / np.linalg.norm(offsets[clip])
        require(not offsets[beam].any() and np.allclose(direction, -PARTS[beam][2][:3, 2]),
                "Slide along the long leg of the beam")
        volume, _, _, _ = stand.path([clip], [beam], direction)
        require(volume <= 350, f"Fork {clip} blocked by beam {beam}")
        print(f"Fork {clip} over beam {beam}: peak extra overlap {volume:.0f} LDU³")
    (axles, offset), = fork.pull
    volume, _, _, _ = stand.path(axles, fork.before, np.array(offset) / np.linalg.norm(offset))
    require(volume <= 350, "Fork axle path obstructed")
    print(f"Fork axles: peak extra overlap {volume:.0f} LDU³")

    for brick in ("95646", "95646c01"):
        world = World([(i, 0, brick if i == 1 else name, c, pose)
                       for i, (name, c, pose) in PARTS.items()])
        for name in ("mount-scoop", "mount-arch"):
            frame = STEPS[name]
            (group, offset), = frame.pull
            require(group == frame.step["join"], "The module must be shown as one piece")
            direction = np.array(offset) / np.linalg.norm(offset)
            volume, a, b, offset = world.path(group, frame.before, direction)
            require(volume <= 350, f"{name} {brick} collision {a} vs {b} at {offset} LDU")
            print(f"{name} with {brick}: peak extra overlap {volume:.0f} LDU³")


def rolling():
    """Bound the complete rotating tyre cylinder against the other triangle boxes."""
    for side, tyre, motor, axle, bush, rim, end in [
            (-1, 78, 33, 73, 74, 77, 81), (1, 80, 34, 75, 76, 79, 82)]:
        centre = PARTS[tyre][2][:3, 3]
        require(np.allclose(centre, [side*210, 160, 100]), "Wheel position")
        for index in [motor, axle, bush, rim, end]:
            require(np.allclose(PARTS[index][2][1:3, 3], centre[1:]), f"Wheel axis at {index}")
        require(PARTS[rim][2][0, 2] == side, "The open side of the rim goes outside")
        for i, extent in ((axle, (110.5, 249.5)), (bush, (170, 190)), (end, (230, 250))):
            x = mesh(i)[..., 0] * side
            require(np.allclose([x.min(), x.max()], extent), f"Unexpected extent on {i}")
        gaps = {}
        for i in PARTS.keys() - {axle, bush, rim, tyre, end}:
            t = mesh(i) - centre
            near = np.maximum(np.maximum(t.min(axis=1), -t.max(axis=1)), 0)
            axial = np.maximum(near[:, 0] - 35, 0)
            radial = np.maximum(np.linalg.norm(near[:, 1:], axis=1) - 70.01, 0)
            gaps[i] = np.hypot(axial, radial).min()
        require(min(gaps.values()) > 1, f"Wheel {tyre} obstruction {min(gaps, key=gaps.get)}")
        print(f"Wheel {tyre} swept clearance ≥ {min(gaps.values()) * .4:.2f} mm")

    # The rear ball sits 40 LDU lower and 280 LDU behind the drive axle.
    tilt = math.asin((70 - 22.5) / math.hypot(40, 280)) - math.atan2(40, 280)
    c, s = math.cos(tilt), math.sin(tilt)

    def height(i):
        _, y, z = mesh(i).reshape(-1, 3).T
        return .4 * (70 - (y - 160)*c + (z - 100)*s).min()

    for i in PARTS:
        require(height(i) >= -.1, f"Below floor on {i}")
    for i in (55, 78, 80):
        require(abs(height(i)) < .1, f"No floor contact on {i}")
    arms = STEPS["mount-scoop"].step["join"]
    tip = min(height(i) for i in range(18, 28))
    print(f"Pitch {math.degrees(tilt):.2f}°, fork clearance {tip:.1f} mm, "
          f"lowest scoop beam {min(height(i) for i in arms):.1f} mm")
    require(36 < tip < 38, "Recheck load height")
    eyes = [PARTS[59][2] @ matrix for name, matrix in lib.refs("95652.dat") if name == "99957.dat"]
    require(len(eyes) == 2, "Ultrasonic transducers")
    y, z = np.mean([eye[1:3, 3] for eye in eyes], axis=0)
    lens = .4 * (70 - (y - 160)*c + (z - 100)*s)
    require(180 < lens < 182, "Recheck sensor height")
    # Rays leave the front of the two eyes. Compare the furthest part of
    # the scoop along that direction, allowing for the three-point stance.
    face = mesh(59)[..., 2].max()
    reach = max(((mesh(i)[..., 2] - face)*c + (mesh(i)[..., 1] - y)*s).max() for i in arms)
    print(f"Ultrasonic centre height about {lens:.0f} mm, "
          f"empty scoop projects about {reach * .4:.0f} mm beyond sensor")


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
                {"B": (33, 25), "C": (34, 25), "4": (59, 35)}[port], "Check lead " + name)
        _, ends = lead(route, PARTS, PLAN["brick"])
        for i, pose in zip([route["device"], PLAN["brick"]], ends):
            require(np.allclose(pose[:3, 1], [0, -1, 0]), "Latch must face up")
            shell = placed(lib.triangles("933c01.dat"), pose)
            terminals.append((port, i, pose, shell))
    body = scene(mesh(i) for i in PARTS)
    for port, i, pose, shell in terminals:
        label = f"{port}, part {i}"
        others = [m for _, _, p, m in terminals if p is not pose]
        chassis = scene(mesh(j) for j in PARTS if j != i)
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


if __name__ == "__main__":
    count()
    rolling()
    travel()
    connectors()
