"""Check NXTBot's cables, plugs, turning parts and battery change on the placements of plan.json. See README.md.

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

ROBOT = leads.Robot("nxtbot")
BOOK, PARTS = ROBOT.book, ROBOT.parts
LIBRARY = leads.Library(ROOT / "ldraw/used-parts.zip")
SHELL = LIBRARY.triangles(leads.PLUG + ".dat")
MAIN = ROBOT.upto(65)
WHEELS = set(range(30,38))
BEAMS = set(range(104,110))
ARMS = set(BOOK["steps"][44]["join"])
FRONT = set(BOOK["steps"][41]["join"])
TURNING = {"left wheel": (34, {13,34,35,36,37}), "right wheel": (30, {6,30,31,32,33}), "rear wheel": (124, {127})}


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
    for degrees in range(0, 360, 9):
        c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
        for mesh in solids(ids & MAIN):
            yield (mesh - at) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T + at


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
        require(length < cm and flat >= 3.5 and edge >= 8 and gap > .5 and pair > .5, label, name)
        fitted[name] = ribbon.scene(body(rings, plugs)), rings
    return fitted


def near(view, points):
    import open3d as o3d
    return .4 * float(view.compute_distance(o3d.core.Tensor(np.reshape(points, (-1, 3)).astype(np.float32))).numpy().min())


def charging(fitted, ids):
    """The plug of the charger, 8 mm wide, comes to the socket below the ports 1 to 4 from behind."""
    line = np.column_stack([np.arange(-121, -197, -2), np.full(38, -10), np.full(38, 30)])
    gap = min(near(view, line) for view in [ribbon.scene(solids(ids-{41})), *(view for view, _ in fitted.values())]) - 4
    print(f"charging plug: {gap:.1f} mm free around it")
    require(gap > 0, "charging plug")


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
    for label, ids, group, way in (
            ("20 rear", upto(20), set(BOOK["steps"][19]["join"]), (-130,0,0)),
            ("35 colour", set(BOOK["steps"][34]["only"]) | {41}, {41}, (0,-110,0)),
            ("36 touch", FRONT, set(BOOK["steps"][35]["join"]), (0,112,0)),
            ("42 front", upto(42) - ARMS, FRONT, (0,-170,0)),
            ("66 left axle", MAIN, {34}, (0,0,120)), ("66 right axle", MAIN, {30}, (0,0,-120)),
            ("67 wheels", MAIN - {30,34}, WHEELS - {30,34}, (0,-150,0)),
            ("68 left beam", MAIN - WHEELS, {104,105,106}, (0,0,80)),
            ("68 right beam", MAIN - WHEELS, {107,108,109}, (0,0,-80)),
            ("72 brick", MAIN - WHEELS - ARMS - BEAMS, {41}, (0,-130,0))):
        way = np.array(way, float)
        overlap, part, other, at = world(ids).path(group, ids - group, way/np.linalg.norm(way), reach=np.linalg.norm(way))
        print(f"{label}: extra overlap {overlap:.0f} LDU³" + (f" of {part} and {other} at {at} LDU" if overlap else ""), flush=True)
        require(overlap <= TOL, label)

    ids = MAIN - WHEELS - BEAMS
    for side, sign in zip(("left", "right"), (1,-1)):
        arm = set(BOOK["steps"][68]["off"][0 if sign == 1 else 1][0])
        # Step 69 clears the pins, then step 70 clears the end of the motor.
        for step, offset, move in ((69, [0,0,0], [0,0,20*sign]),
                                   (70, [0,0,20*sign], [40,0,0]),
                                   (70, [40,0,20*sign], [0,-170,0])):
            model = world(ids, arm, offset)
            worst = (0,None,None,None)
            for length in range(2, int(np.linalg.norm(move))+1, 2):
                shift = np.array(move)*length/np.linalg.norm(move)
                for ref in arm:
                    for part in ids-arm:
                        hit = model.ov(ref,part,shift)
                        if hit and hit-model.rest(ref,part) > worst[0]:
                            worst = (hit-model.rest(ref,part),ref,part,length)
            print(f"{step} {side} arm {move}: extra overlap {worst[0]:.0f} LDU³, {worst[1:]}")
            require(worst[0] <= TOL, step, side)


def main():
    require(sorted(v["cm"] for v in ROBOT.leads.values()) == [25,25,25,35,35], "cables")
    ready = state("65 complete", MAIN, "BC123", turning=tuple(TURNING))
    charging(ready, MAIN)
    for key in "BC123":
        _, rings, _ = ROBOT.lead(key)
        require(rings[:,:,0].min() > -202 and rings[:,:,0].max() < 222, "touch buttons", key)
    # The colour sensor goes first. Cable 2 then passes behind the plug in port 3.
    for i, key in enumerate("BC321"):
        plug(46 if i < 2 else 47, ROBOT.leads[key]["to"], upto(45), "BC321"[:i])
    plug(19, "133", set(BOOK["steps"][18]["only"]), [])
    plug(34, "88", set(BOOK["steps"][33]["only"]), [])
    plug(27, "114", set(BOOK["steps"][26]["only"]), [])
    for socket in ("5","12"):
        plug(37, socket, upto(37)-FRONT, ["2-loose"])
    moves()
    loose = [k+"-loose" for k in "BC123"]
    state("42 lower", upto(42)-ARMS, loose)
    state("45 arms", upto(45), loose)
    state("46 motors", upto(46), ["B","C",*loose[2:]])
    state("71 unplug", MAIN-WHEELS-ARMS-BEAMS, loose)


if __name__ == "__main__":
    main()
