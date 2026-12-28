"""Check both battery options and the cart service sequence, in LDraw units.

Tests the surroundings of the EV3. Latch flex and the fit of the EV3's own
mouldings to one another are outside this sampled model.
"""
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from check_fit import HERE, World, gap, init, lib, load, placed, reference, scene
import vehicle_leads as wires
from assembly import rotation, shift
import vox

from service import STEPS, UPPER, parked_lead, workplane


def releases(plan):
    build = {s["id"]: s for s in plan["steps"]}
    for key in ("remove-braces", "remove-tees", "lift-ev3"):
        step = STEPS[key]
        if "source" in step:
            step = build[step["source"]]
        for ids, offset in step["pull"]:
            yield set(ids), offset / np.linalg.norm(offset)


def require_clear(label, value):
    if value <= .5:
        raise ValueError(label, value)
    print(label, "gap", round(value, 2), "LDU", flush=True)


def service_space(plan, items, meshes, plane, world, parked):
    """Keep the complete wheelbase and the EV3/roller assembly intact."""
    upper = set(UPPER)
    supports = [group for group, _ in releases(plan) if group != upper]
    base = set(items) - upper - set.union(*supports)
    # A support can stay on the wheelbase, ride up with the brick, or
    # come off. Test both shortcuts for each support, with the others off.
    for group in supports:
        for moving, fixed in [(upper, group), (group, base)]:
            volume, a, b, distance = world.path(moving, fixed, [0, -1, 0])
            if volume <= 100:
                raise ValueError("Recheck whether this support must come off", group, moving)
            print("Lift obstruction", a, "against", b, "after", distance, "LDU")

    down, floor = plane
    front = np.array([0, -down[2], down[1]])
    # Lift until the entire upper unit clears the highest remaining part,
    # slide ahead of the base and roll over about the front/back axis.
    # The roll preserves the gap along the table. Allow 40 mm hand space.
    raise_by = 600
    base_points = np.concatenate([meshes[i] for i in base]).reshape(-1, 3)
    # Include all eight corners of the parked leads' bounding boxes.
    boxes = [np.array(np.meshgrid(*zip(lo.min(axis=0), hi.max(axis=0)))).reshape(3, -1).T
             for lo, hi in parked.values()]
    fixed = np.concatenate([base_points, *boxes])
    moving = np.concatenate([meshes[i] for i in upper]).reshape(-1, 3)
    depths = moving @ down
    raised = raise_by * down[1]
    require_clear("Forward slide over base and leads", (fixed @ down).min() - depths.max() + raised)
    pivot = (depths.max() + depths.min()) / 2
    radius = np.hypot(moving[:, 0], depths - pivot).max()
    require_clear("Turnover to work surface", floor - (pivot - raised + radius))
    # Net displacement from the mounted position after the lift and slide.
    advance = (fixed @ front).max() + 100 - (moving @ front).min()
    print("Front workspace, net advance", round(advance * .4, 2), "mm")
    # Both exit points would have to span this distance even with an
    # infinitely flexible cable. Each 933c01 uses 33 LDU from nose to exit.
    for route in plan["routes"].values():
        start, end = wires.lead(route, items, 1)[0][[0, -1]]
        span = ((end - start) @ front + advance + 66) * .4
        print(route["port"], "minimum front span including plugs", round(span, 2), "mm")
        if span <= 10 * route["cm"]:
            raise ValueError("Recheck whether the lead can stay connected", route["port"])


def sweep(plan, items, meshes, parked, plane):
    fixed = set(items)
    world = World([(key, 0, *part) for key, part in items.items()])
    service_space(plan, items, meshes, plane, world, parked)
    # Insertion follows the same straight segments backwards. Test both
    # directions against all parts in the actual intermediate assemblies.
    for group, direction in releases(plan):
        fixed -= group
        obstruction = world.path(group, fixed, direction)
        if obstruction[0] > 100:
            raise ValueError("Blocked", obstruction)
        print("Remove/refit", sorted(group), direction, "extra overlap", obstruction[0], "LDU³")
        # Bound the entire swept volume for both directions by extending
        # each box to infinity along the withdrawal axis. Test all triangles
        # of both parked leads (incl. both shells), not just sampled points.
        for port, (bottom, top) in parked.items():
            minimum = np.inf
            for i in group:
                a, b = world.B[i]
                lo = np.where(direction < 0, -np.inf, a)
                hi = np.where(direction > 0, np.inf, b)
                delta = np.maximum(lo - top, bottom - hi).clip(0)
                minimum = min(minimum, np.linalg.norm(delta, axis=1).min())
            require_clear(f"Moving parts to parked {port}", minimum)
    other = scene(meshes[i] for i in set(UPPER) - {1})
    for z in [-50, 50]:
        # Side access to each tab on s/11142s01, with a 10 by 20 LDU pad.
        points = np.mgrid[-136:-85, 79:90, z-10:z+11].reshape(3, -1).T
        require_clear(f"Tab {z}", gap(other, points))


def open_cover(name, items):
    # Test 48 mm straight clearance and a lift from the tab edge, unhooking
    # the two tongues opposite the tabs before lifting clear of the upper unit.
    poses = [(0, 0, d) for d in range(0, 121, 2)]
    poses += [(a, 0, 0) for a in range(1, 16)]
    poses += [(15, -d, d * 2) for d in range(1, 8)]
    poses += [(15, -7, d) for d in range(16, 121, 2)]
    origin = items[1][2] @ shift(0, 90, 0)
    for i in set(items) - {1}:
        part, _, other = items[i]
        if vox.count(name, origin, part, other)[0] >= 150:
            raise ValueError(name, "does not fit next to", i)
    # A direct lift of the installed cover runs into the front blocks.
    for stop in (21, 22):
        part, _, matrix = items[stop]
        for d in range(4, 61, 4):
            if vox.count(name, shift(0, d, 0) @ origin, part, matrix)[0] > 100:
                print(name, "blocked by", stop, "after", d, "LDU on the intact cart")
                break
        else:
            raise ValueError("Check for a shorter release", name, stop)
    peak = 0
    for angle, dx, dy in poses:
        pose = shift(dx, dy, 0) @ rotation(-angle, "z", [82.5, 74.5, 0]) @ origin
        for i in set(UPPER) - {1}:
            part, _, other = items[i]
            if vox.near(vox.aabb(name, pose), vox.aabb(part, other)):
                volume, at = vox.count(name, pose, part, other)
                peak = max(peak, volume)
                if volume > 100:
                    raise ValueError(name, i, angle, dx, dy, volume, at)
    print(name, len(poses), "poses, max external overlap", peak, "LDU³", flush=True)


def ribbon_check(route, cable):
    line, rings = wires.profile(cable)
    delta = np.diff(line, axis=0)
    ds = np.linalg.norm(delta, axis=1)
    tangent = delta / ds[:, None]
    turn = np.linalg.norm(np.diff(tangent, axis=0), axis=1)
    radius = ((ds[1:] + ds[:-1]) / (2 * turn.clip(1e-9))).min()
    spare = 25 * route["cm"] - (ds.sum() + 66)
    width = (rings[:, 4] - rings[:, 13]) / 16
    thick = (rings[:, 8] - rings[:, 0]) / 6
    for j, plug in zip((0, -1), cable[1]):
        if not (np.allclose(wires.wire_end(plug), line[j]) and
                np.allclose(width[j], plug[:3, 0]) and
                np.allclose(thick[j], (1 if j == 0 else -1) * plug[:3, 1])):
            raise ValueError("Cable does not meet the plug correctly")
    # Sum signed changes of the wide axis about the local tangent.
    twist = np.degrees(np.arcsin((np.cross(width[:-1], width[1:]) * tangent).sum(axis=1)))
    if (not 0 < spare < 2.5 or radius < 8 or np.abs(twist).sum() > 180
            or not np.allclose(np.linalg.norm(width, axis=1), 1)
            or not np.allclose(np.linalg.norm(thick, axis=1), 1)):
        raise ValueError("Check the parked lead", spare, radius, twist.sum())
    print(route["port"], "parked length including plugs", round((ds.sum()+66)*.4, 2),
          "mm, spare", round(spare*.4, 2), "mm, min radius", round(radius*.4, 2),
          "mm, twist", round(twist.sum(), 2), "deg")


def hand_path(fitted, parked, down):
    """One sampled hand motion, with the motor end always seated."""
    points, (motor, brick) = fitted
    # Draw the plug straight back along the socket while the loop bows out.
    for d in range(0, 37, 2):
        pts = points.copy()
        pts[:-2, 2] -= .45 * d * np.clip((-points[:-2, 2]-330)/65, 0, 1)
        pts[-2:] += d * brick[:3, 2]
        plug = shift(*(d * brick[:3, 2])) @ brick
        line, rings = wires.profile((pts, (motor, plug)))
        yield line, rings, plug, True

    def angles(line):
        # Parametrise direction by distance along each run. Blending angles
        # lets the loop open above the cart without shortening it to a chord.
        tangent = np.diff(line, axis=0)
        lengths = np.linalg.norm(tangent, axis=1)
        knots = lengths.cumsum() - lengths / 2
        at = (np.arange(560) + .5) * lengths.sum() / 560
        pitch = np.unwrap(np.arctan2(tangent[:, 1], -tangent[:, 2]))
        yaw = np.arcsin(tangent[:, 0] / lengths)
        return np.interp(at, knots, pitch), np.interp(at, knots, yaw), lengths.sum()

    start = angles(line)
    finish, flat = wires.profile(parked)
    stop = angles(finish)
    for t in np.arange(1, 100) / 100:
        a, b, length = [(1-t)*x + t*y for x, y in zip(start, stop)]
        delta = np.column_stack([np.sin(b), np.sin(a)*np.cos(b), -np.cos(a)*np.cos(b)])
        line = points[0] + np.vstack([np.zeros(3), delta.cumsum(axis=0)]) * length / len(delta)
        # Roll outwards during the turn, bringing the latch back on top.
        turn = rotation(t*(180+np.degrees(np.arcsin(down[2]))), "x", [0, 0, 0])
        roll = rotation(t*180*np.sign(points[0, 0]), "z", [0, 0, 0])
        plug = turn @ roll @ brick
        plug[:3, 3] = line[-1] - 14 * plug[:3, 2]
        yield line, wires.sweep(line, motor, plug), plug, False
    yield finish, flat, parked[1][1], False


def unplug(plan, items, meshes, plane):
    """Remove B above C, then C. Insert C first on the return path."""
    down, floor = plane
    routes = [plan["routes"][key] for key in STEPS["unplug-ev3"]["routes"]]
    cables = [wires.lead(r, items, 1) for r in routes]
    corners = np.unique(lib.triangles("933c01.dat").reshape(-1, 3), axis=0)

    def box(points):
        return points.min(axis=0), points.max(axis=0)

    def distance(a, b):
        return np.linalg.norm(np.maximum(a[0]-b[1], b[0]-a[1]).clip(0), axis=-1)

    fixed = {i: box(m.reshape(-1, 3)) for i, m in meshes.items()}
    for j, route in enumerate(routes):
        parked = parked_lead(route, items, plane)
        other, ends = cables[1-j]
        obstacle = wires.profile((other, ends))[0]
        tree = cKDTree(obstacle)
        boxes = [box(placed(corners, pose)) for pose in ends]
        gap_cart = gap_lead = bend = np.inf
        count = 0
        for line, rings, pose, in_socket in hand_path(cables[j], parked, down):
            count += 1
            shell = placed(corners, pose)
            if max((shell @ down).max(), (rings @ down).max()) > floor + 1e-6:
                raise ValueError("Lead below work surface", route["port"], count)
            ds = np.linalg.norm(np.diff(line, axis=0), axis=1)
            if ds.sum() + 66 >= 25 * route["cm"]:
                raise ValueError("Lead pulled taut", route["port"], count)
            change = np.diff(np.diff(line, axis=0) / ds[:, None], axis=0)
            bend = min(bend, ((ds[:-1]+ds[1:]) / (2*np.linalg.norm(change, axis=1).clip(1e-9))).min())
            # Bound each strip between two successive cable rings.
            low, high = rings.min(axis=1), rings.max(axis=1)
            strips = np.minimum(low[:-1], low[1:]), np.maximum(high[:-1], high[1:])
            ribbon = low.min(axis=0), high.max(axis=0)
            plug = box(shell)
            for i, body in fixed.items():
                if i != 1 or not in_socket:
                    gap_cart = min(gap_cart, distance(plug, body))
                if distance(ribbon, body) < gap_cart:
                    gap_cart = min(gap_cart, distance(strips, body).min())
            # Both sections fit within 8 LDU of their centrelines. Include
            # a half-sample allowance on each run for the distance estimate.
            gap_lead = min(gap_lead, tree.query(line)[0].min() - 16 - 1.2,
                           distance(plug, (obstacle, obstacle)).min() - 8 - .6)
            for body in boxes:
                gap_lead = min(gap_lead, distance(plug, body), distance(strips, body).min())
        if bend <= 8:
            raise ValueError("Tight bend", route["port"], bend)
        print(route["port"], count, "release/return poses, minimum radius", round(.4*bend, 2), "mm")
        require_clear("Lead to cart during release", gap_cart)
        require_clear("Lead to neighbour during release", gap_lead)
        cables[j] = parked


def leads(plan, items, meshes, plane):
    fitted, parked = [], {}
    down, floor = plane
    print("Work surface", down, "at", round(floor, 5), "LDU")
    cart = scene(meshes.values())
    for route in plan["routes"].values():
        port = route["port"]
        cable = wires.lead(route, items, 1)
        ribbon, plugs = wires.cable_mesh(cable)
        fitted.extend([ribbon, *plugs])
        loose = parked_lead(route, items, plane)
        ribbon_check(route, loose)
        if (not np.allclose(loose[1][0], cable[1][0])
                or not np.allclose(loose[1][1][:3, 1], -down)):
            raise ValueError("Motor plug moved or parked latch is down", port)
        ribbon, plugs = wires.cable_mesh(loose)
        for label, mesh in zip(("ribbon", "motor plug", "free plug"), [ribbon, *plugs]):
            height = floor - (mesh @ down).max()
            # A planar half-space is convex. Testing all vertices covers
            # every face. Only the underside of the free shell may touch.
            if (abs(height) > 1e-6 if label == "free plug" else height <= .5):
                raise ValueError(port, label, "floor", height)
            print(port, label, "floor gap", round(abs(height)*.4, 3), "mm")
        require_clear(f"{port} loose ribbon and free plug to cart", gap(cart, np.concatenate([ribbon, plugs[1]])))
        lead = np.concatenate([ribbon, *plugs])
        parked[port] = lead.min(axis=1), lead.max(axis=1)

    # Separation of their X intervals is a lower bound on all distances.
    require_clear("Between parked leads", parked["C"][0][:, 0].min() - parked["B"][1][:, 0].max())
    # Socket under ports 1–4. Test a 20 LDU diameter by 75 LDU barrel.
    x, y, z = np.mgrid[-10:11, -10:11, 112:187].reshape(3, -1)
    barrel = np.column_stack([x, y + 80, z])[x*x + y*y <= 100]
    surroundings = [m for i, m in meshes.items() if i != 1]
    if items[1][0] == "95646c01":
        require_clear("Charging barrel", gap(scene(surroundings + fitted), barrel))
    return parked


def main():
    init(lib.zip.filename)
    plan, rows, _ = load(HERE)
    items = {}
    for i, row in rows.items():
        fields = row.split()
        name, matrix = reference(fields)
        items[i] = Path(name).stem, int(fields[1]), matrix
    for brick, cover in [("95646c01", "95656"), ("95646", "99143")]:
        items[1] = brick, 15, items[1][2]
        meshes = {i: placed(lib.triangles(p + ".dat"), pose) for i, (p, _, pose) in items.items()}
        open_cover(cover, items)
        plane = workplane(items)
        parked = leads(plan, items, meshes, plane)
        sweep(plan, items, meshes, parked, plane)
        unplug(plan, items, meshes, plane)


if __name__ == "__main__":
    main()
