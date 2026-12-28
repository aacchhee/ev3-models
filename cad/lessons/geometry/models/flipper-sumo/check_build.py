"""Check Flipper SumoBot against the LDraw parts, exported reader and optional author file."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(ROOT / "cad"), str(ROOT / "tools/routine-check")]
from buildsteps import piece, plug
from connections import Library
from count_guide import short, steps
from fork_views import lift
from lesson import cable_path, flat_lead
from sight import scene
from step_plan import load, part_rows


# Port, device, plug at device, plug at controller, supplied length in cm.
LEADS = [
    ("A", 66, 10, 9, 25), ("B", 26, 8, 7, 25), ("C", 19, 3, 2, 25),
    ("3", 106, 12, 11, 25), ("4", 95, 6, 5, 35),
]
MOTORS = {66: (67, "99535c01", "99543", "99455"),
          26: (27, "99550c01", "99617c01", "95658"),
          19: (20, "99550c01", "99617c01", "95658")}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source(path, plan, parts):
    require(sha256(path.read_bytes()).hexdigest() ==
            "07e25135cf7680b9e4682387d4bb4ef2c4cc36e7228e42222c728d03ff6e2009", "Unexpected LXF")
    with ZipFile(path) as archive:
        model = ElementTree.fromstring(archive.read("IMAGE100.LXFML"))
    names = {"60410": "933c01", "74042": "99550c01", "54725": "99617c01",
             "74043": "99535c01", "59158": "99543", "4185": "4185a",
             "32123": "32123a", "32198": "32198a"}
    items = {int(row.get("refID")) + 1: row.get("designID")
             for row in model.findall("./Bricks/Brick/Part")}
    require(items.pop(122) == "72156", "The remote is separate")
    # A removable brick mount uses two cross beams, with six 3L pins in
    # place of the original 2L pins. Keep their old IDs for source tracing.
    replacements = {int(k): v for k, v in plan["changedParts"].items()}
    require(replacements == dict(zip(range(125, 131), (103, 104, 120, 121, 13, 119))) and
            plan["retired"] == [88, 92], "Changed mounting references")
    for ref in [*replacements.values(), *plan["retired"]]:
        require(items.pop(ref) == "2780", f"Original pin {ref}")
    require(items[4] == "95646", "Original EV3")
    items.update({4: "95646c01", 123: "32524", 124: "32523", **{k: "6558" for k in replacements}})
    require({i: names.get(code, code) for i, code in items.items()} ==
            {i: part[0] for i, part in parts.items()}, "LXF to LDraw IDs")
    pairs = {(item.get("designID"), frozenset(int(p.get("refID")) + 1 for p in item.findall("Part")))
             for item in model.findall("./Bricks/Brick") if item.get("designID") in ("11145", "11146")}
    require(pairs == {("11145" if cm == 25 else "11146", frozenset((a, b)))
                      for _, _, a, b, cm in LEADS}, "Source cable pairs")
    stages = model.findall("./BuildingInstructions/BuildingInstruction/Step")[1].findall("Step")
    stage = {int(node.get("partRef")) + 1: str(n) if n != 7 else f"7.{k}"
             for n, group in enumerate(stages, 1)
             for k, bundle in enumerate(group.findall("Step") or [group], 1)
             for node in bundle.iter("PartRef")}
    stage.update({k: stage[v] for k, v in replacements.items()})
    stage.update({123: "mount", 124: "mount"})
    for action in plan["steps"]:
        refs = action["refs"] + action.get("join", [])
        labels = ", ".join(dict.fromkeys(stage[k] for k in refs))
        require(action["sourceStep"] == (labels or "check"), f"Source stage for {action['id']}")
    print(f"LXF plus documented changes account for {len(items)} placements and all five leads")


def inventory(export, plan, lines, parts):
    ordered = list(part_rows((export / "order.ldr").read_text().splitlines()))
    reader = json.loads((export / "reader.json").read_text())["steps"]
    require(ordered == [(k, lines[k]) for s in plan["steps"] for k in s["refs"]], "Rebuild order.ldr")
    require(Counter(k for k, _ in ordered) == Counter(parts.keys()), "Missing or repeated placement")
    for case, (hub, housing, rotor, _) in MOTORS.items():
        require(parts[case][0] == housing and parts[hub][0] == rotor and
                np.allclose(parts[case][2], parts[hub][2]), f"Motor {case}")
    hubs = {row[0] for row in MOTORS.values()}
    by_plug = {a: "11145-0" if cm == 25 else "11146-0" for _, _, a, _, cm in LEADS}
    total = Counter()
    for action, page in zip(plan["steps"], reader, strict=True):
        tray = Counter()
        for ref in action["refs"]:
            name, colour, _, _ = parts[ref]
            if name == "95646c01":
                name = "95646"  # One EV3 in either battery configuration
            if ref in MOTORS:
                hub, _, _, name = MOTORS[ref]
                require(hub in action["refs"], f"Motor {ref} comes with its hub")
            if name == "933c01":
                if ref in by_plug:
                    tray[by_plug[ref]] += 1
            elif ref not in hubs:
                tray[f"{name}-{colour}"] += 1
        require(page["id"] == action["id"] and page["text"] == action["text"] and
                page["parts"] == tray, f"Check reader at {action['id']}")
        total += tray
    require(sum(total.values()) == 113 and total["11145-0"] == 4 and total["11146-0"] == 1,
            "Expected 108 rigid pieces and five cables")
    physical = steps(str(export / "order.ldr"))
    trays = steps(str(export / "reader.json"))
    require(physical == [box for box in trays if box], "Different rigid parts in LDraw and reader")
    bill = sum(physical, Counter())
    require(not short(bill, [("31313", 1)]), "Check Home 31313 inventory")
    print(f"{len(reader)} steps, {len(parts)} placements, {sum(bill.values())} pieces + five cables")


def ev3_plug(brick, key):
    # 99141c01.dat places the 11035 motor bank on 28 LDU centres and inputs on 38.
    x = dict(zip("ABCD1234", (-57, -29, -1, 27, -57, -19, 19, 57)))[key]
    direction = 1 if key in "ABCD" else -1
    frame = np.reshape(brick[3], (3, 3))
    return ["933c01", 0, brick[2] + frame @ [x, 18, 130 * direction],
            (frame @ np.diag([-direction, -1, direction])).ravel()]


def clearance(body, points):
    return body.compute_distance(o3d.core.Tensor(points.astype(np.float32)), nthreads=1).numpy().min()


def samples(triangles):
    edges = (triangles + triangles[:, [1, 2, 0]]) / 2
    return np.unique(np.concatenate((triangles, edges, triangles.mean(1)[:, None, :]),
                                    axis=1).reshape(-1, 3).round(3), axis=0)


def cables(plan, parts, meshes):
    indexed = {i - 1: p for i, p in parts.items()}
    require(set(plan["routes"]) == set(plan["flat"]), "Every drawing needs a flat lead")
    require(plan["cover"]["routes"] == [k for k, *_ in LEADS], "Cover leads")
    surface = {k: flat_lead(points, plan["flat"][k], indexed) for k, points in plan["routes"].items()}
    rigid = scene(np.concatenate([mesh for ref, mesh in meshes.items() if parts[ref][0] != "933c01"]))
    # Include loose and partly inserted poses. Sample at most one LDU apart,
    # allowing for the full 16 LDU width even on a twisting section.
    routes = {}
    for key, faces in surface.items():
        line = cable_path(plan["routes"][key])
        spans = np.linalg.norm(np.diff(line, axis=0), axis=1)
        routes[key] = np.concatenate([np.linspace(a, b, 1 + int(np.ceil(d)))
                                      for a, b, d in zip(line[:-1], line[1:], spans, strict=True)])
        section = faces.reshape(-1, 18, 2, 3, 3)
        rings = np.concatenate([section[:, :, 0, 0], section[-1:, :, 0, 2]])
        width = rings[:, 4] - rings[:, 13]
        thickness = rings[:, 8] - rings[:, 0]
        require(np.allclose(np.linalg.norm(width, axis=1), 16) and
                np.allclose(np.linalg.norm(thickness, axis=1), 6), f"Ribbon section {key}")
        require((np.sum(width[1:] * width[:-1], axis=1) > 0).all(), f"Twist discontinuity {key}")
    pairs = {pair for step in plan["steps"] for pair in combinations(step.get("routes", []), 2)}
    for first, second in pairs:
        require(cKDTree(routes[first]).query(routes[second])[0].min() > 17,
                f"Separate {first} and {second}")
    for key, device, start, end, length in LEADS:
        for ref, expected in ((start, plug(indexed, device)), (end, ev3_plug(parts[4], key))):
            actual = parts[ref]
            require(actual[:2] == expected[:2] and all(np.allclose(actual[i], expected[i], atol=.001)
                    for i in (2, 3)), f"Plug {ref} seating or latch direction")
        require(plan["flat"][key]["plugs"] == [start, end], f"Lead to port {key}")
        line = cable_path(plan["routes"][key])
        spans = np.diff(line, axis=0)
        lengths = np.linalg.norm(spans, axis=1)
        cm = lengths.sum() * .04
        require(cm + 2 * 33 * .04 <= length, f"Insufficient length including plugs at {key}")
        bend = np.linalg.norm(np.diff(spans / lengths[:, None], axis=0), axis=1)
        radius = ((lengths[:-1] + lengths[1:]) / 2 / np.maximum(bend, 1e-6)).min()
        require(radius > 8, f"Bend tighter than half the width at {key}")
        gap = clearance(rigid, samples(surface[key]))
        require(gap > .5, f"Lead {key} touches the model")
        print(f"{key} drawn path {cm:.1f}/{length} cm, bend radius {radius*.4:.1f} mm, "
              f"sampled gap to rigid parts {gap*.4:.1f} mm")
    return surface


def fit_plugs(plan, parts, meshes, surface):
    """Sweep against earlier pieces, then sample a latch release above the exposed tab."""
    host = {ref: receiver for _, device, start, end, _ in LEADS
            for ref, receiver in ((start, device), (end, 4))}
    placed = set()
    for step in plan["steps"]:
        for ref in step["refs"]:
            if ref in host:
                ids, delta, targets = step["slide"][0]
                require(len(targets) == 1 and np.allclose(targets[0], parts[ref][2]),
                        f"Point the arrow for plug {ref} at its seated position")
                turn = np.reshape(parts[ref][3], (3, 3))
                require(ids == [ref] and np.allclose(delta, turn[:, 2] * np.linalg.norm(delta)),
                        f"Slide plug {ref} straight into its socket")
                fresh = samples(meshes[ref])
                motion = fresh[None, :, :] + np.linspace([0, 0, 0], delta, 25)[:, None, :]
                # Exclude only the receiving socket, whose internal contacts are schematic.
                near = []
                lo, hi = motion.min((0, 1)), motion.max((0, 1))
                for k in placed - {host[ref]}:
                    mesh = meshes[k]
                    if (mesh.min((0, 1)) <= hi + 1).all() and (mesh.max((0, 1)) >= lo - 1).all():
                        near.append(mesh)
                if near:
                    require(clearance(scene(np.concatenate(near)), motion.reshape(-1, 3)) > .2,
                            f"Check approach to plug {ref}")
            placed.add(ref)
    for ref in host:
        # The top edge of the 933c01 latch runs from (1.5,19.5,17) to (9.5,19.5,17).
        turn = np.reshape(parts[ref][3], (3, 3))
        probe = np.linspace([5.5, 21, 17], [5.5, 36, 22], 16) @ turn.T + parts[ref][2]
        near = [mesh for k, mesh in meshes.items() if k != ref and
                (mesh.min((0, 1)) < probe.max(0) + 4).all() and
                (mesh.max((0, 1)) > probe.min(0) - 4).all()]
        obstacles = scene(np.concatenate([*near, *[surface[key] for key, *_ in LEADS]]))
        require(clearance(obstacles, probe) > 3, f"Check access to latch {ref}")
    print("Checked the ten plug approaches and release paths")


def transmission(parts, meshes):
    def axis(k, i):
        return np.reshape(parts[k][3], (3, 3))[:, i]

    for case, rotor, first, sign in [(26, 27, 41, 1), (19, 20, 34, -1)]:
        axle, spacer, inner, tyre, outer, tread, stop = range(first, first + 7)
        require(np.allclose(-axis(case, 0), [0, 0, 1]), "Large motor forward direction")
        require(np.allclose(parts[rotor][2], [30, -54, sign * 80]), f"Drive centre {case}")
        for k, z in zip(range(first, first + 7), [135, 115, 140, 140, 195, 195, 200], strict=True):
            require(np.allclose(parts[k][2], [30, -54, sign * z]), f"Wheel spacing at {k}")
        for k in (inner, tyre, outer, tread):
            require(np.isclose(axis(k, 2)[2], sign), f"Wheel face at {k}")
        gap = (meshes[tread][:, :, 2] * sign).min() - (meshes[tyre][:, :, 2] * sign).max()
        require(gap >= .99, f"Tyres touch at wheel {first}")
        depth = np.abs(meshes[axle][:, :, 2])
        require(44 < 110 - depth.min() < 46 and abs(depth.max() - 205) < 1,
                f"Axle depth at wheel {first}")
    require(np.allclose(-axis(66, 2), [1, 0, 0]), "Medium motor faces forward")
    require(parts[72][0] == "6589" and parts[80][0] == "32198a", "12T and 20T bevel gears")
    pivot = np.array(parts[81][2])
    require(np.allclose(pivot, [110, -74, 0]), "Transverse shaft centre")
    for gear, direction, offset in [(72, [1, 0, 0], [-27, 0, 0]), (80, [0, 0, -1], [0, 0, -17])]:
        require(np.allclose(axis(gear, 2), direction) and np.allclose(parts[gear][2], pivot + offset),
                f"Bevel gear direction and spacing {gear}")
    # Both gears have a tooth on local +X. Count tooth pitches from the
    # two contact radii (-Z on the pinion, -X on the wheel).
    small, large = axis(72, 0), axis(80, 0)
    phase = ((np.degrees(np.arctan2(small[2], small[1])) + 90) / 30 +
             (np.degrees(np.arctan2(large[1], large[0])) - 180) / 18) % 1
    require(abs(phase - .5) < .1, "A tooth should face a gap")
    for a, b in [(67, 70), (70, 72), (72, 71), (80, 81)]:
        aligned = np.abs(np.reshape(parts[a][3], (3, 3)).T @ np.reshape(parts[b][3], (3, 3)))
        require(np.allclose(aligned.max(0), 1), f"Align the cross profiles of {a} and {b}")
    # The front edge of the case is lower than the display surround at the back.
    brick = meshes[4].reshape(-1, 3)
    nose = brick[brick[:, 0] >= meshes[95][:, :, 0].min() - 1]
    require(parts[4][0] == "95646c01" and nose[:, 1].min() - meshes[95][:, :, 1].max() >= 1.9,
            "The IR sensor slides across the front of the EV3")
    require(np.allclose(parts[95][2][:2], parts[94][2][:2]), "IR centre cross socket")
    print(f"Both wheel pairs fit, 12T/20T phase {phase:.3f} pitches, IR mount clears the brick")


def sweep(parts, meshes, surface, spec):
    """The 25-degree reverse input gives 15 degrees of unloaded fork travel."""
    centre = np.array(parts[81][2])
    raised, travel = lift(parts, spec)
    require(spec["step"] == "ready" and spec["eye"] == [0, 0, -1] and
            spec["motorDegrees"] == -25 and travel == 15, "Check fork detail and motor travel")
    # Compare the actual drawing transforms with an independent 25° rotation
    # of the pinion and 15° reverse rotation of the full fork assembly.
    for ref, (_, _, origin, axes) in parts.items():
        rotation = np.eye(3)
        if ref in (67, 70, 71, 72):
            c, s = np.cos(np.radians(25)), np.sin(np.radians(25))
            rotation = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        if 80 <= ref <= 84:
            c, s = np.cos(np.radians(15)), np.sin(np.radians(15))
            rotation = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        require(np.allclose(raised[ref][2], centre + rotation @ (origin - centre)) and
                np.allclose(raised[ref][3], (rotation @ np.reshape(axes, (3, 3))).ravel()),
                f"Raised fork detail at part {ref}")
    fork = samples(np.concatenate([meshes[k] for k in (82, 83, 84)])) - centre
    # The arms bear on the U-shaped bracket. These neighbours must stay clear.
    rigid = scene(np.concatenate([meshes[k] for k in (105, 106, 107, 109, 12, 26, 19)]))
    wires = scene(np.concatenate([surface[key] for key, *_ in LEADS]))
    floor = meshes[44][:, :, 1].max()
    require(0 < floor - meshes[75][:, :, 1].max() < 5, "Rear roller height")
    require(9 < (floor - meshes[106][:, :, 1].max()) * .4 < 10, "Colour sensor height")
    gaps, heights, tips = [], [], []
    for angle in np.radians(np.arange(16)):
        c, s = np.cos(angle), np.sin(angle)
        points = fork @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) + centre
        heights.append((floor - points[:, 1].max()) * .4)
        tips.append((floor - points[points[:, 0] > 220, 1].max()) * .4)
        gaps.append(clearance(rigid, points) * .4)
        require(clearance(wires, points) > 5, "Keep leads clear of lifting arms")
    require(min(gaps) > .4, "Check fork clearance beside the colour sensor")
    require(1 < heights[0] < 2 and heights[-1] > 13 and tips[-1] > 15 and min(np.diff(heights)) > 0,
            "Fork lift above the wheel tangent")
    print(f"Lowest point of fork {heights[0]:.1f} to {heights[-1]:.1f} mm, "
          f"tip {tips[-1]:.1f} mm high at full lift, minimum sampled clearance to sensor and drive {min(gaps):.2f} mm")


def battery(plan, parts, meshes, surface, library):
    """Check both configurations, vertical removal and the optional service poses."""
    from lib import g
    from service_views import lead_ends
    import vox

    g.setup(str(ROOT / "ldraw/used-parts.zip"))
    service = plan["service"]
    unit, pins = set(service["module"]), service["pins"]
    unplugged = set(service["power"].values()) | {service["colour"]}
    fixed = set(parts) - unit - unplugged
    lift = np.array(service["lift"])
    require(np.array_equal(lift, [0, -180, 0]), "Brick lifts straight up")
    require(unplugged == {2, 7, 9, 11} and {4, 5, 6, 95} <= unit, "Keep 4 connected")
    require(all(parts[k][0] == "6558" and parts[k][2][1] == -174 and
                parts[k][3][1::3] == [1, 0, 0] for k in pins), "Six vertical mounting pins")
    # The long pin local X axis points up on the chassis.
    require(len(pins) == 6 and all(parts[k][3][::3] == [0, -1, 0] for k in pins), "Long ends up")
    ready = next(i for i, step in enumerate(plan["steps"]) if step["id"] == "ready")
    extras = plan["steps"][ready+1:]
    require(plan["reader"]["extra"] == [extras[0]["chapter"]] and all(
            step.get("optional") == 1 and not step["refs"] for step in extras), "Optional service chapter")
    require(list(service["poses"]) == [step["id"] for step in extras], "Service views")

    def transform(row):
        pose = np.eye(4)
        pose[:3, :3] = np.reshape(row[3], (3, 3))
        pose[:3, 3] = row[2]
        return pose

    models = {i: (p[0], transform(p)) for i, p in parts.items()}
    boxes = {i: vox.aabb(*shape) for i, shape in models.items()}

    def travel(shape, neighbours, motion, description):
        # Compare with seated interference in a friction joint. Each voxel
        # is 2 LDU wide. Use a displacement no larger than two voxels.
        name, pose = shape
        box = vox.aabb(*shape)
        for k in neighbours:
            end = np.array(box) + motion
            if not vox.near((np.minimum(box[0], end[0]), np.maximum(box[1], end[1])), boxes[k]):
                continue
            base = vox.count(name, pose, *models[k])[0]
            if name in ("99143", "95656"):
                require(base < 150, f"{description} fit at {k}")
            for shift in np.linspace(np.zeros(3), motion, 1 + int(np.ceil(np.linalg.norm(motion)/4)))[1:]:
                if vox.near(np.array(box) + shift, boxes[k]):
                    overlap = vox.count(name, vox.shiftm(pose, shift), *models[k])[0]
                    require(overlap <= base + 100, f"{description} at {k}, {shift} LDU")

    # Fallback only. Check the release pictures in sequence, and each
    # short plug independently with all the other leads still attached.
    seated = set(parts)
    connected = set("ABC34")
    for spec in service["poses"].values():
        if spec["action"] != "unplug":
            continue
        port = spec["port"]
        ref = plan["flat"][port]["plugs"][1]
        seated.remove(ref)
        connected.remove(port)
        require(connected == set(spec["connected"] + "4"), "Which leads stay connected")
        delta = 76 * models[ref][1][:3, 2]
        travel(models[ref], seated - {4}, delta, f"Unplug {port}")
        wires = scene(np.concatenate([surface[key] for key in sorted(connected)]))
        path = samples(meshes[ref])[None] + np.linspace([0, 0, 0], delta, 20)[:, None, :]
        require(clearance(wires, path.reshape(-1, 3)) > .5, f"Clear connected leads at {port}")
        others = scene(np.concatenate([surface[key] for key in "ABC34" if key != port]))
        require(clearance(others, path.reshape(-1, 3)) > .5, f"Single release at {port}")
    require(seated == unit | fixed, "Cable detachment order")
    for k in unit:
        # The pin/socket insertion is checked elsewhere. Here all six slide
        # axially out of their bores without moving the two spacer beams.
        travel(models[k], fixed - set(pins) if k == 4 else fixed, lift, f"Lift {k}")
    # Default service is a straight separation with all five leads attached.
    # Work in chassis coordinates even when the assembly is upside down.
    for k in unplugged:
        travel(models[k], fixed, lift, f"Connected plug {k}")
    dynamic = service["raised"]
    require(set(dynamic) == set("ABC3"), "Four flexible links across the gap")
    for f in np.linspace(0, 1, 21):
        wires = {}
        for port, target in dynamic.items():
            rest = np.array(plan["routes"][port])
            ctrl = rest + f * (np.array(target) - rest)
            length = np.linalg.norm(np.diff(cable_path(ctrl), axis=0), axis=1).sum() + 66
            require(length <= 625, f"{port} exceeds 25 cm")
            spec = dict(plan["flat"][port], offsets=[[0, 0, 0], f*lift])
            wires[port] = flat_lead(ctrl, spec, {i-1: p for i, p in parts.items()})
        wires["4"] = surface["4"] + f*lift
        for a, b in combinations(wires, 2):
            require(cKDTree(wires[a].reshape(-1, 3)).query(wires[b].reshape(-1, 3))[0].min() > 1,
                    f"Wire contact {a}/{b} at lift {f}")
    lower = scene(np.concatenate([meshes[k] for k in fixed] + list(wires.values())))
    upper = scene(np.concatenate([meshes[k] for k in (unit | unplugged) - {4}]))
    straight = np.asarray(service["slide"])*[1, 1, 0]
    lateral = np.asarray(service["slide"])-straight
    brick = models[4][1]
    t = vox.shiftm(brick, [0, 90, 0])
    for name in ("99143", "95656"):
        travel((name, t), fixed, lift, f"Lift with {name}")
        travel((name, t), unit - {4}, straight, f"Extract {name}")
        lid = library.triangles(name + ".dat") @ t[:3, :3].T + t[:3, 3]
        gaps = [meshes[k][:, :, 1].min() - lid[:, :, 1].max() for k in (19, 26)]
        cap = scene(lid)
        wire = samples(surface["4"])
        for move in np.linspace([0, 0, 0], straight, 40):
            require(clearance(cap, wire - move) > 1, f"IR lead clears {name}")
        vertices = np.unique(lid.reshape(-1, 3), axis=0)
        for shift in np.linspace(np.zeros(3), lateral, 81):
            placed = vertices + straight + shift
            require(clearance(lower, placed + lift) > 10 and clearance(upper, placed) > 10,
                    f"Sideways access for {name}")
        require(min(gaps) >= 2.9, f"Battery to motor clearance {name}")
        print(f"{name} both motor gaps at least {min(gaps)*.4:.1f} mm, lift and extraction checked")
    # The charging socket faces +X. Preserve a 30 mm straight approach,
    # 8 mm across, also between the wires. The lower edge is tangent to
    # the top surface of the short spacer.
    # Test both the standard 80 LDU corridor and the modelled barrel centre (77 LDU).
    axis = np.concatenate([np.linspace([41, y, 0], [116, y, 0], 151) for y in (-194, -197)])
    approach = scene(np.concatenate([m for k, m in meshes.items() if k != 4] +
                                    [surface[k] for k, *_ in LEADS]))
    require(clearance(approach, axis) > 9.95, "Keep the charging socket free")
    # Keep the four loose chassis ends outside the volume swept by the
    # removable module and its cable.
    sections, flat = lead_ends(plan, parts)
    partial = {k: flat_lead(points, flat[k], {i-1: p for i, p in parts.items()}) for k, points in sections.items()}
    routes = surface | partial
    loose = np.concatenate([routes[k + "-loose"] for k in "ABC3"])
    require(surface["4"][:, :, 1].max() < min(meshes[k][:, :, 1].min() for k in fixed),
            "IR cable clears chassis during lift")
    top = scene(np.concatenate([meshes[k] for k in unit] + [surface["4"]]))
    points = samples(loose)
    for move in np.linspace(np.zeros(3), lift, 46):
        require(clearance(top, points - move) > 1, "Loose ends clear lifted unit")
    print("Charging and connected service checked, including four optional plug releases")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="Directory containing order.ldr and reader.json")
    parser.add_argument("--source", type=Path, help="Original Flipper.lxf")
    args = parser.parse_args()
    plan, lines, _ = load(HERE)
    parts = {i: piece(row) for i, row in lines.items()}
    if args.source:
        source(args.source, plan, parts)
    inventory(args.export, plan, lines, parts)
    library = Library(ROOT / "ldraw/used-parts.zip")
    meshes = {i: library.triangles(name + ".dat") @ np.reshape(m, (3, 3)).T + origin
              for i, (name, _, origin, m) in parts.items()}
    transmission(parts, meshes)
    surface = cables(plan, parts, meshes)
    battery(plan, parts, meshes, surface, library)
    fit_plugs(plan, parts, meshes, surface)
    sweep(parts, meshes, surface, plan["fork"])


if __name__ == "__main__":
    main()
