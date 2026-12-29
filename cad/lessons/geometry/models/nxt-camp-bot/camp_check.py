"""Check NXT Camp Bot’s cables, plugs, turning parts and battery change on the placements of plan.json. See README.md.

All distances are sampled on the digital model in mm. They do not replace a build.
"""
import sys

import numpy as np

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import leads
from leads import ROOT, ribbon
from flat_cable import surface

sys.path.insert(0, str(ROOT / "tools/routine-check"))
from insert import TOL, World  # noqa: E402
from lib import g as geometry  # noqa: E402

ROBOT = leads.Robot("nxt-camp-bot")
BOOK, PARTS = ROBOT.book, ROBOT.parts
LIBRARY = leads.Library(ROOT / "ldraw/used-parts.zip")
SHELL = LIBRARY.triangles(leads.PLUG + ".dat")
MAIN = ROBOT.upto(30)
BRICK, ARMS, WHEELS = {20, 25, 50}, {19, 49}, {5, 6, 14, 15}
TURNING = {"left": (2, {2, 3, 4, 5, 6}), "right": (11, {11, 12, 13, 14, 15})}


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
    require(abs(axis[0]) > .999, "turning axis", name)
    for degrees in range(0, 360, 9):
        c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
        for mesh in solids(ids & MAIN):
            yield (mesh - at) @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T + at


def state(label, ids, names, moved=(), shift=(0, 0, 0), turning=()):
    """Length, bends and distances of cables that are in place together."""
    fixed = ribbon.scene(solids(ids, moved, shift) + [t for name in turning for t in swept(name)])
    fitted = {}
    for name in names:
        key = name[0]
        centres, rings, plugs = ROBOT.lead(name)
        length, flat, edge = ribbon.bends(centres, rings)
        gap, twist, cm = ribbon.gap(fixed, rings), ribbon.twist(centres, rings), BOOK["leads"][key]["cm"]
        pair = min((min(ribbon.gap(view, rings), ribbon.gap(ribbon.scene(body(rings, plugs)), line)) for view, line in fitted.values()), default=np.inf)
        print(f"{label}: {name} {length:.1f} of {cm} cm, bends {flat:.1f} mm over the flat and {edge:.1f} mm on edge, "
              f"turns {twist:.1f} degrees a mm, parts {gap:.2f} mm, cables {pair:.2f} mm")
        require(length < cm and twist < 1 and flat >= 3.5 and edge >= 8 and gap > .5 and pair > .5, label, name)
        fitted[name] = ribbon.scene(body(rings, plugs)), rings
    return fitted


def near(view, points):
    import open3d as o3d
    return .4 * float(view.compute_distance(o3d.core.Tensor(np.reshape(points, (-1, 3)).astype(np.float32))).numpy().min())


def charging(fitted, ids):
    """A cylinder 8 mm wide and 30 mm long in front of the pack."""
    line = np.column_stack([np.full(751, -40), np.full(751, -150), np.linspace(-101, -176, 751)])
    room = near(ribbon.scene(solids(ids-{25})), line) - 4
    cable = min(near(view, line) for view, _ in fitted.values()) - 4
    print(f"charging plug: {room:.2f} mm to tower and {cable:.2f} mm to leads")
    require(room >= -1e-5 and cable > .5, "charging plug")


def plug(step, socket, ids, names):
    """Bring a plug in along its socket, from 14 mm in front of it, and look for a finger's way to its latch."""
    pose, owner = ROBOT.pose(socket), int(socket.partition(":")[0])
    others = solids(ids - {owner})
    for name in names:
        _, rings, plugs = ROBOT.lead(name)
        others += body(rings, plugs)
    view = ribbon.scene(others)
    points = np.unique((SHELL @ pose[:3, :3].T + pose[:3, 3]).reshape(-1, 3), axis=0)
    way = near(view, points[None] + np.arange(0, 37, 2)[:, None, None]*pose[:3, 2])
    clip = np.array([[x, y, z] for x in range(-7, 8, 2) for y in range(13, 23, 2) for z in range(11, 21, 2)])
    latch = near(view, clip @ pose[:3, :3].T + pose[:3, 3])
    print(f"step {step}: plug at {socket}, {way:.1f} mm free on its way, {latch:.1f} mm free at its latch")
    require(way > .3 and latch > .3, step, socket)


def moves(parked):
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
    bare = MAIN - WHEELS
    tower = set(BOOK["steps"][18]["join"])
    ids = upto(19)
    overlap = world(ids, tower, (0, 0, 23)).path(tower, ids - tower, np.array([0, -1, 0]), reach=150)
    print("19 lower tower:", overlap)
    require(overlap[0] <= TOL, "19 lower tower")
    for label, ids, group, way in (
            ("19 seat tower", upto(19), tower, (0, 0, 23)),
            ("21 EV3", upto(21), BRICK, (0, -190, 0)),
            ("33 left wheel", MAIN, {5, 6}, (-110, 0, 0)),
            ("33 right wheel", MAIN, {14, 15}, (110, 0, 0)),
            ("34 left arm", bare, {49}, (-110, 0, 0)),
            ("34 right arm", bare, {19}, (110, 0, 0)),
            ("35 EV3", bare - ARMS, BRICK, (0, -150, 0))):
        way = np.array(way, float)
        overlap, part, other, at = world(ids).path(group, ids - group, way/np.linalg.norm(way), reach=np.linalg.norm(way))
        print(f"{label}: extra overlap {overlap:.0f} LDU³" + (f" of {part} and {other} at {at} LDU" if overlap else ""))
        require(overlap <= TOL, label)
        if label.startswith(("19", "21")):
            continue
        points = np.concatenate(solids(group)).reshape(-1, 3)
        gap = min(near(view, points+way*s) for view, _ in parked.values() for s in np.linspace(0, 1, 31))
        print(f"parked cables {gap:.1f} mm away")
        require(gap > 1, "parked cables")


def main():
    require({key: route["cm"] for key, route in BOOK["leads"].items()} == {"B": 35, "C": 35}, "set 45544")
    for i, key in enumerate("BC"):
        require(BOOK["leads"][key]["from"] == ("1", "10")[i] and BOOK["leads"][key]["to"] == "25:" + key, key)
    fitted = state("driving", MAIN, ["B", "C"], turning=TURNING)
    charging(fitted, MAIN)
    state("28 and 31", MAIN, ["B-loose", "C-loose"])
    parked = state("27 and 32–35", MAIN, ["B-loose-park", "C-loose-park"])
    plug(27, "1", MAIN, ["C-loose-park"])
    plug(27, "10", MAIN, ["B-loose-park"])
    plug(29, "25:B", MAIN, ["C"])
    plug(29, "25:C", MAIN, ["B"])
    moves(parked)


if __name__ == "__main__":
    main()
