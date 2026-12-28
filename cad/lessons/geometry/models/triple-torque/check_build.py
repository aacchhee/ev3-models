"""Check the physical build against the exported Triple Torque steps and trays."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
EXPORT = ROOT / "build/triple-check/review/triple-torque"
sys.path[:0] = [str(HERE.parent), str(ROOT / "cad"), str(ROOT / "tools/routine-check")]
from buildsteps import piece, plug
from connections import Library, placed
from count_guide import short, steps
from lesson import check_leads, lead, loose
from sight import scene
from step_plan import load, part_rows


def require(ok, message):
    if not ok:
        raise ValueError(message)


# Port, device, plug on device, plug on EV3, cable length in cm.
LEADS = [
    ("A", 65, 9, 3, 25), ("B", 47, 7, 8, 35), ("C", 53, 4, 6, 35),
    ("1", 106, 11, 10, 25), ("3", 89, 15, 12, 25), ("4", 40, 13, 14, 25),
]


def inventory(plan, lines, parts):
    ordered = list(part_rows((EXPORT / "order.ldr").read_text().splitlines()))
    reader = json.loads((EXPORT / "reader.json").read_text())["steps"]
    require(ordered == [(k, lines[k]) for s in plan["steps"] for k in s["refs"]], "Rebuild order.ldr")
    require(Counter(k for k, _ in ordered) == Counter(parts.keys()), "Missing or repeated placement")
    for case, hub in ((65, 64), (47, 46), (53, 52)):
        motor = next(s for s in plan["steps"] if case in s["refs"])
        require(parts[case][0] == "99550c01" and parts[hub][0] == "99617c01"
                and np.allclose(parts[case][2], parts[hub][2], atol=.05)
                and hub in motor["refs"], f"Check assembled motor {case}")
    total = Counter()
    by_plug = {a: "11145-0" if cm == 25 else "11146-0" for _, _, a, _, cm in LEADS}
    for s, published in zip(plan["steps"], reader, strict=True):
        tray = Counter()
        for ref in s["refs"]:
            name, colour, _, _ = parts[ref]
            if name == "933c01":
                if ref in by_plug:
                    tray[by_plug[ref]] += 1
            elif name != "99617c01":
                code = "95658" if name == "99550c01" else name
                tray[f"{code}-{colour}"] += 1
        require(published["id"] == s["id"] and tray == published["parts"], f"Tray for {s['id']}")
        total += tray
    require(sum(total.values()) == 123 and total["11145-0"] == 4 and total["11146-0"] == 2,
            "Expected 117 pieces and six cables")
    physical = steps(str(EXPORT / "order.ldr"))
    trays = steps(str(EXPORT / "reader.json"))
    require(physical == [box for box in trays if box], "Different parts in LDraw and reader")
    bill = sum(physical, Counter())
    require(short(bill, [("45544", 1)]) == {"95650": 1, "95658": 1}, "Check single-set shortage")
    for other in ("45544", "31313"):
        require(not short(bill, [("45544", 1), (other, 1)]), f"Check 45544 + {other}")
    print(f"{len(reader)} steps, {len(parts)} placements, {sum(bill.values())} pieces + 6 cables")
    print(" ".join(f"{part}×{count}" for part, count in sorted(total.items())))
    # The routine checker uses row numbers rather than stable IDs in the projected order.
    mapping = {ref: n for n, (ref, _) in enumerate(ordered, 1)}
    exceptions = json.loads((HERE / "joint-exceptions.json").read_text())
    for item in exceptions:
        item["model"] = "triple-torque/order.ldr"
        item["placements"] = [mapping[list(lines)[n-1]] for n in item["placements"]]
    (EXPORT.parents[1] / "joint-exceptions.json").write_text(json.dumps(exceptions, indent=2) + "\n")


def ev3_plug(brick, key):
    # 99141c01.dat places the motor bank (11035.dat) at -15 with 28 LDU pitch.
    # The opposite bank has four sockets on 38 LDU centres.
    motor = key in "ABCD"
    x = dict(zip("ABCD1234", (-57, -29, -1, 27, -57, -19, 19, 57)))[key]
    direction = 1 if motor else -1
    frame = np.reshape(brick[3], (3, 3))
    position = brick[2] + frame @ [x, 18, 130 * direction]
    rotation = frame @ np.diag([-direction, -1, direction])
    return ["933c01", 0, position, rotation.ravel()]


def cables(plan, parts, meshes, lib):
    """Both plugs of each lead sit in their sockets and the drawn cable fits."""
    indexed = {i-1: row for i, row in parts.items()}
    for key, device, start, end, length in LEADS:
        for ref, socket in [(start, str(device)), (end, f"5:{key}")]:
            expected = ev3_plug(parts[5], key) if ref == end else plug(indexed, socket)
            actual = parts[ref]
            require(list(actual[:2]) == expected[:2] and all(
                np.allclose(actual[i], expected[i], atol=.001) for i in (2, 3)), f"Seat plug {ref} at {socket}")
        require(plan["routes"][key]["plugs"] == [start, end] and plan["routes"][key]["cm"] == length, f"Lead {key}")
    shell = lib.triangles("933c01.dat")
    chassis = [mesh for ref, mesh in meshes.items() if parts[ref][0] != "933c01" and ref != 5]
    # Both versions of the brick occupy the same mounting holes. Include the
    # union of their surfaces in each distance check, including during service.
    _, _, at, turn = parts[5]
    rechargeable = lib.triangles("95646c01.dat") @ np.reshape(turn, (3, 3)).T + at
    brick = np.concatenate([meshes[5], rechargeable])
    clearance = (meshes[99][:, :, 1].max() - rechargeable[:, :, 1].max()) * .4
    require(clearance > 0, "Rechargeable battery touches the floor")
    print(f"Rechargeable battery {clearance:.1f} mm above tyre contact plane")
    check_leads([key for key, *_ in LEADS], plan, parts, [*chassis, brick], shell)

    # At step 86 the loop and its loose plug must stay forward of the entire
    # brick as it comes down, not just clear of it in the exploded picture.
    route = plan["routes"]["loose-4"]
    require(route["plugs"] == [13], "Lead loose-4")
    _, rings, plugs = lead(route, parts, loose(plan["routeEnds"]["loose-4"]))
    gap = (min(rings[:, :, 0].min(), placed(shell, plugs[1])[:, :, 0].min()) - brick[:, :, 0].max()) * .4
    require(gap > .5, "Move the loose ultrasonic lead forward to clear the descending EV3")
    print(f"Loose lead {gap:.1f} mm ahead of the EV3 throughout insertion")
    check_leads(["loose-4"], plan, parts, [*chassis, brick], shell)

    service = plan["steps"][-1]
    (group, shift, *_), = service["off"]
    require(set(group) == {5, *(end for _, _, _, end, _ in LEADS)} and shift == [0, -160, 0],
            "Lift just the EV3 with the six plugs")
    for key, _, start, end, length in LEADS:
        route = plan["routes"]["lifted-" + key]
        require(route["plugs"] == [start, end] and route["cm"] == length
                and route["moves"] == [[0, 0, 0], shift], f"Check service cable {key}")
    require(set(service["routes"]) == {"lifted-" + key for key, *_ in LEADS}, "Show all six cables")
    check_leads(service["routes"], plan, parts, [*chassis, brick + shift], shell)


def gear_gap(pin, wheel):
    """Sample mating tooth flanks through one pitch at 60 LDU centre distance."""
    # Rays face the wheel from the pinion and vice versa. Express each tooth in
    # its own polar coordinates, then turn the pinion and wheel in opposite senses.
    angle = np.radians(np.arange(-46, 46, .05))
    rays = np.stack((-np.sin(angle), np.cos(angle), np.zeros_like(angle)), axis=1)
    small, large = scene(pin), scene(wheel)

    def radii(body, direction, depth):
        origins = direction * 55 + [0, 0, depth]
        samples = np.concatenate([origins, -direction], axis=1).astype(np.float32)
        return 55 - body.cast_rays(o3d.core.Tensor(samples), nthreads=1)["t_hit"].numpy()

    worst = np.inf
    for depth in np.arange(-6, 7, 2) + .1:
        a = radii(small, rays, depth)
        b = radii(large, -rays, depth)
        for turn in np.radians(np.arange(-15, 15.1, .5)):
            x = -np.sin(angle + turn) * a
            y = 60 - np.cos(angle + turn) * a
            on_wheel = np.arctan2(x, y) + turn / 3
            gap = np.hypot(x, y) - np.interp(on_wheel, angle, b)
            if abs(turn) < .0001:
                require(gap.min() > 0, "Wheel gear is out of phase at rest")
            worst = min(worst, gap.min())
    # The simplified LDraw tooth outlines meet within 0.1 mm at the flanks.
    require(worst > -.25, "Check wheel gear pitch and phase")
    print(f"Minimum sampled gap in the faceted gear profiles {worst * .4:.3f} mm")


def transmission(parts, meshes):
    for hub, axle, small, gear, driven, rim, tyre, stop in [
            (46, 45, 44, 94, 95, 98, 99, 100), (52, 51, 50, 112, 113, 116, 117, 118)]:
        require(parts[small][0] == "32270" and parts[gear][0] == "32498", "Expected 12T and 36T gears")
        centre = np.array(parts[gear][2])
        require(np.allclose(parts[small][2], centre + [0, -60, 0], atol=.05), "12T to 36T spacing")
        for ref in (axle, hub):
            require(np.allclose(parts[ref][2][:2], parts[small][2][:2], atol=.05), "Motor shaft")
        for ref in (driven, rim, tyre, stop):
            require(np.allclose(parts[ref][2][:2], centre[:2], atol=.05), "Wheel shaft")
        require(np.allclose(parts[rim][2], parts[tyre][2], atol=.05), "Centre the tyre beads")
        for ref in (rim, tyre):
            require(abs(parts[ref][3][-1]) > .999, "Tilted wheel")
        gear_gap(meshes[small] - parts[small][2], meshes[gear] - centre)

        def outer(ref):
            return np.abs(meshes[ref][:, :, 2] - 10).max()

        require(7 < outer(driven) - outer(stop) < 8, "Outer half bush depth")
    floor = max(meshes[i][:, :, 1].max() for i in (99, 117))
    for refs, expected in [((131, 132), .4), ((89, 106), 8), ((73, 74), 7)]:
        for ref in refs:
            gap = (floor - meshes[ref][:, :, 1].max()) * .4
            require(abs(gap-expected) < .5, f"Part {ref} floor gap {gap:.1f} mm")
    print("Drive centres 24 mm, rear skids within 0.5 mm of floor, lenses 8 mm up")


def sweep(parts, meshes):
    """Probe fork surface points at each degree over the commanded unloaded lift."""
    pivot = np.array(parts[64][2])
    moving = {62, 63, *range(66, 76), *range(80, 86)}
    triangles = np.concatenate([meshes[i] for i in sorted(moving)])
    samples = np.concatenate([triangles, (triangles+triangles[:, [1, 2, 0]])/2,
                              triangles.mean(1)[:, None, :]], axis=1).reshape(-1, 3)
    samples = np.unique(samples.round(3), axis=0) - pivot
    fixed = {}
    for angle in range(11):
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        points = samples @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) + pivot
        low, high = points.min(0), points.max(0)
        # Exclude the lift motor housing and rotor, whose seated pins turn with the arms.
        for ref in meshes.keys() - moving - {64, 65}:
            mesh = meshes[ref]
            lo, hi = mesh.min((0, 1))+.2, mesh.max((0, 1))-.2
            if (high < lo).any() or (low > hi).any():
                continue
            near = points[((points > lo) & (points < hi)).all(axis=1)]
            if not len(near):
                continue
            if ref not in fixed:
                fixed[ref] = scene(mesh)
            distance = fixed[ref].compute_signed_distance(o3d.core.Tensor(near.astype(np.float32)),
                                                          nsamples=3, nthreads=1)
            require(distance.numpy().min() >= -.25, f"Fork touches part {ref} at {angle} degrees")
    print("No sampled fork interference from 0 to 10 degrees")


def main():
    plan, lines, _ = load(HERE)
    parts = {i: piece(line) for i, line in lines.items()}
    inventory(plan, lines, parts)
    lib = Library(ROOT / "ldraw/used-parts.zip")
    meshes = {i: lib.triangles(p+".dat") @ np.reshape(m, (3, 3)).T + pos
              for i, (p, _, pos, m) in parts.items()}
    transmission(parts, meshes)
    cables(plan, parts, meshes, lib)
    sweep(parts, meshes)


if __name__ == "__main__":
    main()
