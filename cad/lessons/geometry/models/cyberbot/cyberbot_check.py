"""Check CyberBot's cables, plugs, turning parts and battery change on the placements of plan.json. See README.md.

All distances are sampled on the digital model in mm. They do not replace a build.
"""
import sys

import numpy as np

import cyberbot_leads as leads
from cyberbot_leads import ROOT, ribbon
from flat_cable import surface

sys.path.insert(0, str(ROOT / "tools/routine-check"))
from insert import TOL, World  # noqa: E402
from lib import g as geometry  # noqa: E402

BOOK, PARTS = leads.load()
LIBRARY = leads.Library(ROOT / "ldraw/used-parts.zip")
SHELL = LIBRARY.triangles(leads.PLUG + ".dat")
BRICK, BEAMS, WHEEL = {26, 29, 38, 25, 41}, {24, 93, 94, 99, 40}, {30, 31, 32, 33, 34}
FRONT = {73, 74, 75, *range(82, 93)}
COLOUR = {73, 74, 75, 82, 83, 84, 85, 86, *range(109, 118)}
MAIN = {ref for step in BOOK["steps"][:BOOK["finished"]] for ref in step["refs"]}
OPTION = MAIN - set(range(87, 93)) | COLOUR
OUT, RESTS = np.array(BOOK["out"], float), [f"{key}-loose" for key in "14"]
TURNING = {"left wheel": (30, {22, *WHEEL}), "right wheel": (14, {12, 14, 15, 16, 17, 18}),
           "rear wheel": (46, {46, 47, 48}), "front hub": (92, {92})}


def require(condition, *message):
    if not condition:
        raise ValueError(*message)


def upto(step):
    return {ref for item in BOOK["steps"][:step] for ref in item["refs"]}


def solids(ids, moved=(), shift=(0, 0, 0)):
    return [leads.solid(LIBRARY, PARTS[i-1]) + (shift if i in moved else 0) for i in sorted(ids)]


def body(rings, plugs):
    return [surface(rings), *(SHELL @ plug[:3, :3].T + plug[:3, 3] for plug in plugs)]


def swept(name):
    """The space that a turning part takes, as copies turned about its own axle."""
    centre, ids = TURNING[name]
    _, _, at, turn = PARTS[centre-1]
    axis = np.reshape(turn, (3, 3)) @ [1, 0, 0]
    require(abs(axis[2]) > .999, "turning axis", name)
    for degrees in range(0, 180, 9):
        c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
        for mesh in solids(ids & MAIN):
            yield (mesh - at) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T + at


def state(label, ids, names, moved=(), shift=(0, 0, 0), turning=()):
    """Length, bends and distances of cables that are in place together."""
    fixed = ribbon.scene(solids(ids, moved, shift) + [t for name in turning for t in swept(name)])
    fitted = {}
    for name in names:
        key = name[0]
        centres, rings, plugs = leads.lead(BOOK, PARTS, name)
        length, flat, edge = ribbon.bends(centres, rings)
        gap, twist, cm = ribbon.gap(fixed, rings), ribbon.twist(centres, rings), BOOK["leads"][key]["cm"]
        pair = min((min(ribbon.gap(view, rings), ribbon.gap(ribbon.scene(body(rings, plugs)), line)) for view, line in fitted.values()), default=np.inf)
        print(f"{label}: {name} {length:.1f} of {cm} cm, bends {flat:.1f} mm over the flat and {edge:.1f} mm on edge, "
              f"turns {twist:.1f} degrees a mm, parts {gap:.2f} mm, cables {pair:.2f} mm")
        require(length < cm and flat >= 3.5 and edge >= 8 and gap > .5 and pair > .5, label, name)
        fitted[name] = ribbon.scene(body(rings, plugs)), rings
    return fitted


def near(view, points):
    import open3d as o3d
    return .4 * float(view.compute_distance(o3d.core.Tensor(np.reshape(points, (-1, 3)).astype(np.float32))).numpy().min())


def charging(fitted, ids):
    """The plug of the charger, 10 mm wide, comes to the socket below the ports 1 to 4 from behind."""
    line = np.column_stack([np.arange(-211, -287, -2), np.full(38, -90), np.full(38, 10)])
    gap = min(near(view, line) for view in [ribbon.scene(solids(ids-{26})), *(view for view, _ in fitted.values())]) - 5
    print(f"charging plug: {gap:.1f} mm free around it")
    require(gap > 0, "charging plug")


def plug(step, socket, ids, names):
    """Bring a plug in along its socket, from 14 mm in front of it, and look for a finger's way to its latch."""
    pose, owner = leads.pose(PARTS, socket), int(socket.partition(":")[0])
    others = solids(ids - {owner})
    for name in names:
        _, rings, plugs = leads.lead(BOOK, PARTS, name)
        others += body(rings, plugs)
    view = ribbon.scene(others)
    points = np.unique((SHELL @ pose[:3, :3].T + pose[:3, 3]).reshape(-1, 3), axis=0)
    way = near(view, points[None] + np.arange(0, 37, 2)[:, None, None]*pose[:3, 2])
    clip = np.array([[x, y, z] for x in range(-7, 8, 2) for y in range(13, 23, 2) for z in range(11, 21, 2)])
    latch = near(view, clip @ pose[:3, :3].T + pose[:3, 3])
    print(f"step {step}: plug at {socket}, {way:.1f} mm free on its way, {latch:.1f} mm free at its latch")
    require(way > .3 and latch > .3, step, socket)


def moves():
    """Push units of the finished model in and out in a straight line."""
    geometry.setup(ROOT / "ldraw/used-parts.zip")
    def world(ids, moved=(), shift=(0, 0, 0)):
        rows = []
        for i in sorted(ids):
            name, colour, at, turn = PARTS[i-1]
            matrix = np.eye(4)
            matrix[:3] = np.column_stack([np.reshape(turn, (3, 3)), np.add(at, shift if i in moved else 0)])
            rows.append((i, 1, name, colour, matrix))
        return World(rows)
    raised = np.array([0, -24, 0])  # Its pegs are free one hole up.
    sensors, motor = {76, 77, 78, 79, 81}, FRONT
    for label, ids, group, way in (
            ("29 sensors", upto(30), sensors, (80, 0, 0)), ("36 EV3 brick", upto(36), BRICK, (0, 0, 110)),
            ("37 left bent beam", upto(37), {24}, (0, 0, 60)), ("46 front motor", upto(46), motor, raised), ("67 colour sensor", (upto(46) - motor) | COLOUR, COLOUR, raised),
            ("70 wheel, front motor", MAIN, WHEEL, (0, 0, 164)), ("70 wheel, colour sensor", OPTION, WHEEL, (0, 0, 164)),
            ("71 left side", MAIN - WHEEL, BEAMS, (0, 0, 138)),
            ("72 EV3 brick, front motor", MAIN - WHEEL - BEAMS, BRICK, OUT), ("72 EV3 brick, colour sensor", OPTION - WHEEL - BEAMS, BRICK, OUT)):
        way = np.array(way, float)
        overlap, part, other, at = world(ids).path(group, ids - group, way/np.linalg.norm(way), reach=np.linalg.norm(way))
        print(f"{label}: extra overlap {overlap:.0f} LDU³" + (f" of {part} and {other} at {at} LDU" if overlap else ""), flush=True)
        require(overlap <= TOL, label)
    for label, group in (("46 front motor", motor), ("67 colour sensor", COLOUR)):
        ids = (upto(46) - motor) | group
        overlap, part, other, at = world(ids, group, raised).path(group, ids - group, (1, 0, 0), reach=150)
        print(f"{label}, one hole up and to the front: extra overlap {overlap:.0f} LDU³" + (f" of {part} and {other} at {at} LDU" if overlap else ""), flush=True)
        require(overlap <= TOL, label)


def main():
    used = {key: route["cm"] for key, route in BOOK["leads"].items()}
    require(sorted(used.values()) == [25, 25, 25, 35, 35, 50], "set 45544 has four 25, two 35 and one 50 cm cable")
    early = upto(35) - BRICK
    state("28 sensors", {76, 77, 78, 79, 81}, RESTS)
    state("35 drive motors", early, [*RESTS, "B-loose", "C-loose"], turning=("rear wheel",))
    state("39 EV3 brick", upto(39), [*RESTS, "B-loose", "C-loose"])
    state("45 ports B and C", upto(39), [*RESTS, "B", "C"])
    state("44 front motor", FRONT, ["A-loose"])
    for name in ("A-loose", "A"):  # Between the inner faces of the bent beams, as far up as the beams reach.
        rings = leads.lead(BOOK, PARTS, name)[1]
        side = rings[..., 2][rings[..., 1] > -41]
        print(f"44 front motor: {name} goes up {.4*(side.min()+20):.1f} mm from the right and {.4*(40-side.max()):.1f} mm from the left bent beam")
        require(side.min() > -20 and side.max() < 40, "44 front motor", name)
    full = tuple(TURNING)
    ready = state("59 finished", MAIN, ["1", "4", "B", "C", "A"], turning=full)
    charging(ready, MAIN)
    ready = state("69 colour sensor", OPTION, ["1", "4", "B", "C", "3"], turning=full[:3])
    charging(ready, OPTION)
    state("70 unplugged", OPTION - WHEEL, [*RESTS, "B", "C", "3"])
    left = WHEEL | BEAMS
    state("72 out, colour sensor", OPTION - left, [*RESTS, "B-out", "C-out", "3-out"], BRICK, OUT)
    state("72 out, front motor", MAIN - left, [*RESTS, "B-out", "C-out", "A-out"], BRICK, OUT)
    # The front motor comes down with its cable.
    waiting = {name: leads.lead(BOOK, PARTS, name)[1:] for name in [*RESTS, "B", "C"]}
    robot = ribbon.scene(solids(upto(45) - FRONT) + [t for rings, plugs in waiting.values() for t in body(rings, plugs)])
    unit, (_, rings, _) = ribbon.scene(solids(FRONT)), leads.lead(BOOK, PARTS, "A-loose")
    ways = [(0, -lift, 0) for lift in range(0, 71, 5)] + [(ahead, -24, 0) for ahead in range(10, 151, 10)]
    gap = min(min(ribbon.gap(robot, rings + way), *(ribbon.gap(unit, other - way) for other, _ in waiting.values())) for way in np.array(ways))
    print(f"46 front motor: {gap:.2f} mm between the cables, the motor and the robot on the way back and down")
    require(gap > .5, "46 front motor")
    seats = ((28, "79", {76, 77, 78, 79, 81}, ()), (28, "81", {76, 77, 78, 79, 81}, ()), (35, "13", early, RESTS), (35, "21", early, RESTS),
             (44, "91", FRONT, ()), (45, "26:B", upto(39), RESTS), (45, "26:C", upto(39), RESTS), (47, "26:A", upto(47), [*RESTS, "B", "C"]),
             (57, "26:1", upto(57), "ABC"), (57, "26:4", upto(57), "ABC"),
             (68, "109", OPTION, "14BC"), (68, "26:3", OPTION, "14BC"))
    for seat in seats:
        plug(*seat)
    moves()


if __name__ == "__main__":
    main()
