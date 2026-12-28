"""Check the Core Set Rover's assemblies, rolling clearances and connector approaches."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[2] / "tools")]
from assembly import lib, placed
from check_vehicle_leads import add, clearance
import open3d as o3d
from pull import joints
from steps import FRAMES, GUIDE, PARTS, PLAN, ROWS
import vehicle_leads as leads


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def geometry(item):
    name, _, matrix = item
    return placed(lib.triangles(name + ".dat"), matrix)


def brackets():
    # Core Set 45544 has only two grey 32526 L beams, plus four white ones.
    pairs = {frame.step["id"]: sorted(
        (k, PARTS[k][1]) for k in frame.step["refs"] if PARTS[k][0] == "32526")
        for frame in FRAMES}
    require({step: refs for step, refs in pairs.items() if refs} == {
        "motor-brackets": [(40, 71), (41, 71)],
        "nose-brackets": [(90, 15), (91, 15)],
    }, "Use two grey motor brackets and two white nose brackets")

    # Each arrow is parallel to X. Project its pin onto the perpendicular
    # in the picture plane to check that the three arrows stay distinct.
    step = next(frame.step for frame in FRAMES if frame.step["id"] == "nose-brackets")
    spec = PLAN["drawing"][step["id"]]
    for eye, side in zip([step["eye"], spec["second"]], spec["split"], strict=True):
        across = np.cross([1, 0, 0], eye)
        across /= np.linalg.norm(across)
        pins = (84, 85, 86) if side < 0 else (87, 88, 89)
        offsets = sorted(PARTS[k][2][:3, 3] @ across for k in pins)
        gap = min(np.diff(offsets))
        require(gap >= 16, "Separate the three nose bracket arrows by a pin diameter")
        print(f"Bracket on side {side:+d}, arrow spacing ≥ {gap:.2f} LDU")


def assembly():
    brackets()
    groups = (HERE / PLAN["source"]).read_text().split("0 STEP")
    require(len(groups) == len(FRAMES), "Check the LDraw step breaks")
    for group, frame, row in zip(groups, FRAMES, GUIDE["steps"], strict=True):
        refs = [int(line.split()[-1]) for line in group.splitlines()
                if line.startswith("0 !BRICKSTUDIO ID ")]
        counts = Counter(f"{PARTS[k][0]}-{PARTS[k][1]}" for k in refs)
        tray = {key: int(count) for key, count in (s.split(":") for s in row["parts"].split())}
        require(refs == frame.step["refs"] and counts == tray, frame.step["id"])
    require(len(ROWS) == 100 and set(PLAN["cover"]["refs"]) == set(ROWS) ==
            set(FRAMES[-1].assembled), "Expected all 100 elements on the finished rover")
    keys = list(ROWS)
    rows = [[p, c, pose[:3, 3], pose[:3, :3]] for p, c, pose in PARTS.values()]
    connections = {}
    for a, b, _, _, _ in joints(lib, rows):
        connections.setdefault(keys[a], set()).add(keys[b])
    for key, receivers in {
        42: {20, 43, 44, 48, 52}, 45: {25, 46, 47, 50, 53},
        82: {77, 81, 79}, 83: {78, 81, 80},
        98: {96, 97, 99, 100},
    }.items():
        require(connections[key] == receivers, f"Check axle stack {key}")
    # Sprung caster cup and elastic tyres do not have pin sockets.
    require(np.allclose(PARTS[73][2][:3, 3], PARTS[74][2][:3, 3]), "Caster not seated")
    for a, b in [(48, 49), (50, 51)]:
        require(np.allclose(PARTS[a][2][:3, 3], PARTS[b][2][:3, 3]), "Tyre not seated")
    seen = {1}
    for _ in range(len(keys)):
        previous = seen.copy()
        for k, receivers in connections.items():
            if k in seen or seen & receivers:
                seen.update(receivers | {k})
        if seen == previous:
            break
    require(set(keys) - seen == {49, 51, 74}, "A connector is missing")
    print("All 100 placements, trays and joints agree")


def rolling(mesh):
    for key, lo, hi in [(42, -190, -50), (45, 50, 190), (82, -10, 50),
                        (83, -10, 50), (98, -120, 120)]:
        points = mesh[key][:, :, 0]
        require(np.allclose([points.min(), points.max()], [lo, hi], atol=1),
                f"Check flush ends on axle {key}")
    centres = [PARTS[k][2][:3, 3] for k in (49, 51, 74)]
    minus, plus, ball = centres
    require(np.allclose(plus-minus, [320, 0, 0]), "Expected 128 mm track")
    radii = [np.linalg.norm((mesh[k] - c)[:, :, 1:], axis=2).max()
             for k, c in zip((49, 51, 74), centres)]
    require(np.allclose(radii, [70, 70, 22.5], atol=.2), "Check the rolling radii")
    for key in range(48, 52):
        require(np.abs(mesh[key][:, :, 0]).min() >= 125 - .1, "Check wheel width")
    # Common support plane tangent to the tyres and the steel ball.
    dy, dz = (ball - minus)[1:]
    theta = np.arctan2(dy, -dz) - np.arcsin((radii[0] - radii[2]) / np.hypot(dy, dz))
    down = np.array([0, np.cos(theta), np.sin(theta)])
    floor = minus @ down + radii[0]
    height = {i: floor - (t @ down).max() for i, t in mesh.items()}
    lowest = min(v for i, v in height.items() if i not in (49, 51, 74))
    require(lowest > 3 and abs(ball @ down + radii[2] - floor) < .1, "Low ground clearance")
    print(f"Support plane {np.degrees(theta):.2f}°, rigid clearance {lowest*.4:.2f} mm")
    # The wheel pair stays inside two cylinders throughout rotation. A triangle
    # within radial range must be inboard of the tyre's innermost sidewall.
    gap = np.inf
    for i, triangles in mesh.items():
        if 42 <= i <= 53:
            continue
        low, high = (triangles - minus).min(1), (triangles - minus).max(1)
        near = np.maximum(0, np.maximum(low, -high))
        radial = np.linalg.norm(near[:, 1:], axis=1) - max(radii[:2])
        lateral = 125 - np.abs(triangles[:, :, 0]).max(1)
        gap = min(gap, np.maximum(radial, lateral).min())
    require(gap > 0, f"Check swept wheel clearance ({gap:.2f} LDU)")
    # EV3 rechargeable pack is the deeper of the two backs. The hub envelope
    # remains round as the drive turns about X.
    hub = lib.triangles("99617c01.dat")
    radius = np.linalg.norm(hub[:, :, 1:], axis=2).max()
    gap_pack = minus[2] - radius - mesh[1][:, :, 2].max()
    require(gap_pack > 0, "Hub rubs the battery")
    print(f"Swept tyre gap ≥ {gap*.4:.2f} mm, hub to pack ≥ {gap_pack*.4:.2f} mm")
    return down, floor


def distance(samples, obstacles, window=10.):
    # Discard triangles outside the test window before building each tree.
    points = samples.reshape(-1, 3)
    low, high = points.min(0)-window, points.max(0)+window
    scene = o3d.t.geometry.RaycastingScene(nthreads=1)
    labels = {}
    for key, triangles in obstacles.items():
        if np.any(triangles.min((0, 1)) > high) or np.any(triangles.max((0, 1)) < low):
            continue
        local = triangles[((triangles.min(1) <= high) & (triangles.max(1) >= low)).all(1)]
        if len(local):
            labels[add(scene, local)] = key
    return clearance(scene, labels, points)[0] if labels else window


def wiring(mesh, down, floor):
    require(PLAN["brick"] == 1, "Expected EV3 at 1")
    require(PLAN["routes"]["4a"]["firstPort"] == "4", "Plug 4 before installing the guide axle")
    plug = np.unique(lib.triangles("933c01.dat").reshape(-1, 3), axis=0)
    # Pressure pad on the offset latch. Check a narrow path to press it and
    # a straight pull along local Z. This is an access estimate, not a hand size.
    x, y, z = np.meshgrid([2, 5.5, 9], np.arange(20, 35, 2), [14, 16, 18])
    pad = np.stack([x, y, z], axis=-1).reshape(-1, 3)
    loose = leads.lead(PLAN["routes"]["4a"], PARTS, 1)
    points, rings = leads.profile(loose)
    require(distance(rings, mesh) > .5, "Free lead crosses the axle or frame")
    require(distance(placed(plug, loose[1][1]), mesh) > .5, "Loose plug touches the robot")
    require(np.linalg.norm(np.diff(points, axis=0), axis=1).sum() + 66 < 625,
            "The loose lead is too short")
    # Test a release with both neighbouring connectors in place.
    fitted = [("4b", 81, "4"), ("B", 25, "B"), ("C", 20, "C")]
    cables = {}
    for key, device, port in fitted:
        route = PLAN["routes"][key]
        require((route["device"], route["port"], route["cm"]) == (device, port, 25),
                f"Check the {port} lead")
        cable = leads.lead(route, PARTS, 1)
        wire, ends = leads.cable_mesh(cable)
        require(floor - (wire @ down).max() > 8, f"{port} lead may touch the floor")
        cables[key] = np.concatenate([wire, *ends])
    for key, device, port in fitted:
        cable = leads.lead(PLAN["routes"][key], PARTS, 1)
        obstacles = {**mesh, **{k: t for k, t in cables.items() if k != key}}
        for host, pose in zip([device, 1], cable[1]):
            approach = placed(plug, pose)[None] + np.arange(0, 53, 2)[:, None, None]*pose[:3, 2]
            gap = distance(approach, {i: t for i, t in obstacles.items() if i != host})
            free = distance(placed(pad, pose), obstacles)
            print(f"Port {port} host {host}, approach {min(10, gap):.2f}, latch {min(10, free):.2f} LDU (capped at 10)")
            require(min(gap, free) > .2, f"Check clearance at {port} on {host}")
    # The 11186 power input in battery 95656 is behind the numbered ports.
    battery = next(m for p, m in lib.refs("95646c01.dat") if p == "95656.dat")
    socket = next(m for p, m in lib.refs("95656.dat") if p == "11186.dat")
    centre = (PARTS[1][2] @ battery @ socket)[:3, 3]
    require(np.allclose(centre, [0, 109, 57]), "Check the battery orientation")
    # Check an estimated 10 mm wide access path out from the pack.
    axis = centre + np.arange(0, 100)[:, None] * [0, 1, 0]
    outside = {i: t for i, t in {**mesh, **cables}.items() if i != 1}
    require(distance(axis, outside, window=15) > 12.5, "Charging access obstructed")
    print("Charging socket clear on the underside")
    power(mesh, cables, down)


def clearance_test(obstacles):
    """Reuse one triangle tree in either the EV3 or the drive coordinate frame."""
    scene = o3d.t.geometry.RaycastingScene(nthreads=1)
    labels = {add(scene, triangles): k for k, triangles in obstacles.items()}
    low = min(t[:, :, 1].min() for t in obstacles.values())

    def test(points):
        # The arches are mostly above everything in the scene.
        near = points[points[:, 1] >= low - 15]
        return min(15, clearance(scene, labels, near)[0]) if len(near) else 15

    return test


def ribbon(key, cable):
    """Measure the actual swept frames, including which winding reaches the other plug."""
    centres, rings = leads.profile(cable)
    segments = np.diff(centres, axis=0)
    lengths = np.linalg.norm(segments, axis=1)
    change = np.linalg.norm(np.diff(segments / lengths[:, None], axis=0), axis=1)
    radius = np.min((lengths[:-1]+lengths[1:]) / (2*np.maximum(change, 1e-9)))
    available = PLAN["routes"][key]["cm"]*25 - 66
    slack = available - lengths.sum()
    width = (rings[:, 4] - rings[:, 13])/16
    normal = (rings[:, 8] - rings[:, 0])/6
    axes = np.stack([width, normal], axis=1)
    require(np.allclose(np.linalg.norm(axes, axis=2), 1), f"{key} section")
    for i, pose in zip([0, -1], cable[1]):
        require(np.allclose(centres[i], leads.wire_end(pose))
                and np.allclose(width[i], pose[:3, 0])
                and np.allclose(normal[i], pose[:3, 1] * (1 if i == 0 else -1)),
                f"{key} does not match the plug exit")
    # Twist is uniform per unit arc length. Recover it from the first
    # short segment, whose signed angle cannot wrap at a half turn.
    t = np.cross(width[1], normal[1])
    start = width[0] - t * (t @ width[0])
    turn = np.arctan2(np.cross(t, start) @ width[1], start @ width[1])
    twist = np.degrees(turn * lengths.sum()/lengths[0])
    # Sampling density changes with the spline length. Compare axes at
    # equal fractions of the arc, never by vertex index.
    fraction = np.r_[0., np.cumsum(lengths)] / lengths.sum()
    stations = np.linspace(0, 1, 601)
    frame = np.stack([np.interp(stations, fraction, row) for row in axes.reshape(len(axes), 6).T])
    # Check both outer conductor paths as well as the centreline. Their
    # length ratios flag sideways bending for follow-up on real cables.
    lanes = centres[:, None] + width[:, None] * np.array([-6.25, 6.25])[:, None]
    runs = np.linalg.norm(np.diff(lanes, axis=0), axis=2)
    lane_slack = available - runs.sum(0).max()
    ratio = runs / lengths[:, None]
    require(min(slack, lane_slack) > 0 and radius > 8, f"{key} length or bend")
    # A capsule of half-width 8 and radius 3 fits inside three balls
    # centred at offsets -5, 0, 5 with radius hypot(2.5, 3). Include
    # another half section interval for the span between consecutive rings.
    cloud = centres[:, None] + width[:, None] * np.array([-5, 0, 5])[:, None]
    reach = np.hypot(2.5, 3) + .5*np.linalg.norm(np.diff(cloud, axis=0), axis=2).max()
    return (cloud.reshape(-1, 3), reach, frame.reshape(2, 3, -1), twist,
            [slack, lane_slack, radius, ratio.min(), ratio.max()])


def service_routes(mesh, sensor, down):
    """Check the reversible sideways release and roll with both backs and all leads."""
    from battery import DRIVE, LEFT, REAR, routes

    # The model has the pack. Include the AA lid at the same time so a
    # single lower bound on the gap covers either configuration.
    stationary = {i: t for i, t in mesh.items() if i not in DRIVE}
    stationary["4"] = sensor
    stationary["AA"] = geometry(("95646", 15, PARTS[1][2]))
    drive = {i: mesh[i] for i in DRIVE}
    tests = {}
    for key, other in [("B", "C"), ("C", "B")]:
        plugs = leads.lead(PLAN["routes"][other], PARTS, 1)[1]
        motor, brick = [placed(lib.triangles("933c01.dat"), pose) for pose in plugs]
        tests[key] = (clearance_test({**stationary, other: brick}),
                      clearance_test({**drive, other: motor}))

    # Check both the illustrated body-axis roll and a level roll on the
    # support plane. Include samples straddling C's half-turn crossing.
    level = np.array([0, -down[2], down[1]]) * np.linalg.norm(REAR)
    rear_steps = sorted([i/120 for i in range(1, 121)] + [.017, .020])
    poses = [(i/30, 0) for i in range(31)] + [(1, f) for f in rear_steps]
    for axis in (level, REAR):
        results = {"B": [], "C": []}
        previous = {}
        for left, rear in poses:
            delta = left*LEFT + rear*axis
            lines, samples = {}, {}
            for key, route in routes(left, rear).items():
                correction = rear * (axis - REAR)
                route["shift"] = delta
                route["points"] += np.linspace(1, 0, len(route["points"]))[:, None] * correction
                lines[key] = leads.lead(route, PARTS, 1)
                cloud, reach, frame, twist, stats = ribbon(key, lines[key])
                samples[key] = cloud, reach
                fixed, moving = tests[key]
                gap = min(fixed(cloud), moving(cloud - delta)) - reach
                require(gap > 0, f"{key} frame gap {gap:.2f} at {delta}")
                if key not in previous:
                    previous[key] = frame, twist
                    fitted = leads.lead(PLAN["routes"][key], PARTS, 1)
                    require(np.array_equal(leads.profile(fitted)[1], leads.profile(lines[key])[1]),
                            f"{key} initial winding differs from the finished rover")
                prev_frame, prev_twist = previous[key]
                chord = np.linalg.norm(frame - prev_frame, axis=1).max()
                angle = np.degrees(2*np.arcsin(min(1, chord/2)))
                require(angle < 5 and abs(twist - prev_twist) < 5,
                        f"{key} discontinuity at {delta}, {prev_twist:.2f}° to {twist:.2f}°")
                previous[key] = frame, twist
                results[key].append([*stats, gap, twist, angle])
            b, rb = samples["B"]
            c, rc = samples["C"]
            apart = cKDTree(b).query(c)[0].min() - rb - rc
            require(apart > 0, f"Motor leads touch at {delta}")
            for values in results.values():
                values[-1].append(apart)
        print(f"{len(poses)} poses, rear {axis.round(2)} LDU, pack and AA lid, reverse retraces")
        for key, values in results.items():
            lo, hi = np.min(values, axis=0), np.max(values, axis=0)
            print(f"{key} twist {lo[6]:.2f}° to {hi[6]:.2f}°, adjacent frames ≤ {hi[7]:.2f}°, "
                  f"spare {lo[0]*.4:.2f} mm, outer lanes {lo[1]*.4:.2f} mm "
                  f"(local ratios {lo[3]:.2f}–{hi[4]:.2f}), bend radius {lo[2]*.4:.2f} mm, "
                  f"frame gap {lo[5]*.4:.2f} mm, B–C gap {lo[8]*.4:.2f} mm")
    runs = {}
    for key, cable in lines.items():
        wire, plugs = leads.cable_mesh(cable)
        runs[key] = np.concatenate([wire, *plugs])
    return runs


def power(mesh, cables, down):
    """Check both backs with cables fitted, then with the drive module off."""
    from battery import DRIVE, LEFT, REAR

    # Confirm which four pins have to disengage for a lateral release.
    keys = list(PARTS)
    rows = [[p, c, m[:3, 3], m[:3, :3]] for p, c, m in PARTS.values()]
    crossing = {(keys[a], keys[b]) for a, b, *_ in joints(lib, rows)
                if (keys[a] in DRIVE) != (keys[b] in DRIVE)}
    require(crossing == {(34, 41), (35, 41), (36, 40), (37, 40)}, "Drive joints changed")
    for a, b in crossing:
        pin, hole = (mesh[a], mesh[b]) if a in DRIVE else (mesh[b], mesh[a])
        require(pin[:, :, 0].min()+LEFT[0] > hole[:, :, 0].max(), "Pin still in bracket")
    fixed = {i: t for i, t in mesh.items() if i != 1 and i not in DRIVE}
    fixed["4"] = cables["4b"]
    fixed.update(service_routes(mesh, fixed["4"], down))
    fixed.update({i: mesh[i] + LEFT + REAR for i in DRIVE})
    lead_end = cables["4b"][:, :, 2].max()
    gap = min(mesh[k][:, :, 2].min() for k in DRIVE) - lead_end
    require(gap > 0, "Drive could catch lead 4")
    print(f"Drive releases four pins, gap to sensor lead ≥ {gap*.4:.2f} mm")

    # The pack and the AA lid share a pair of spring clips. Sample a 7.2 mm
    # square pressing area at each tab on the +X side, with lead 4 still in.
    for y in (-50, 50):
        region = np.meshgrid(np.arange(87, 134, 2), np.arange(y-9, y+10, 2), np.arange(54, 73, 2))
        gap = distance(np.column_stack([x.ravel() for x in region]), fixed)
        require(gap > 1, "Blocked battery latch")
        print(f"Tab at Y {y:+}, access gap ≥ {min(10, gap)*.4:.2f} mm (samples capped at 4 mm)")

    body = PARTS[1][2]
    for case, back in (("95646", "99143"), ("95646c01", "95656")):
        local = next(m for p, m in lib.refs(case + ".dat") if p == back + ".dat")
        cover = geometry((back, 71, body @ local)).reshape(-1, 3)
        obstacles = {i: t for i, t in {**mesh, **cables}.items() if i != 1}
        gap = distance(cover, obstacles)
        require(gap > .5, f"Back {back} contacts frame")
        print(f"{back}, fitted surface samples clear by {min(10, gap)*.4:.2f} mm (capped at 4 mm)")

        # Tilt the latch edge about the hooks, unhook and pull off the back.
        # The mating shell is excluded. This checks room around the EV3,
        # not spring deflection or the force needed to open it.
        pivot = np.array([-82.5, 0., 54.5])
        for angle in range(21):
            sine, cosine = np.sin(np.radians(angle)), np.cos(np.radians(angle))
            rotation = np.array([[cosine, 0, -sine], [0, 1, 0], [sine, 0, cosine]])
            tilted = (cover - pivot) @ rotation.T + pivot
            require(tilted[:, 2].min() > lead_end, "Back crosses lead 4")
            require(distance(tilted, fixed) > .5, f"Blocked tilt at {angle}°")
        for dx, dz in [(x, 0) for x in range(1, 9)] + [(8, z) for z in range(2, 121, 2)]:
            require(distance(tilted + [dx, 0, dz], fixed) > .5, f"Blocked back at {dx}, {dz}")
        print(f"{back}, tilt, release and lift clear of chassis and sensor lead")


if __name__ == "__main__":
    assembly()
    mesh = {k: geometry(p) for k, p in PARTS.items()}
    down, floor = rolling(mesh)
    wiring(mesh, down, floor)
