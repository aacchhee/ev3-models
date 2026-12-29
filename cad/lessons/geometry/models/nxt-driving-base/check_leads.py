"""Measure the NXT Driving Base cable and plug clearances in the assembled and service positions."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import leads
from leads import ROOT, ribbon
from flat_cable import surface

robot = leads.Robot("nxt-driving-base")
BOOK, PARTS = robot.book, robot.parts
LIBRARY = leads.Library(ROOT / "ldraw/used-parts.zip")
SHELL = LIBRARY.triangles(leads.PLUG + ".dat")
MAIN = robot.upto(36)
LEFT = set(range(28, 48)) | {57, 58, 59, *range(64, 69)}
REAR = {48, 49, 50, 53, 54}
BRICK = {51, 52, 55, 56, 63}


def swept(name):
    """Include the rotating levers, tyres and rims around the common drive axis."""
    start = 57 if name == "B" else 60
    for angle in np.arange(0, 360, 10):
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        for mesh in solids(range(start, start+3)):
            yield mesh @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def require(condition, *message):
    if not condition:
        raise ValueError(*message)


def upto(step):
    return {ref for item in BOOK["steps"][:step] for ref in item["refs"]}


def solids(ids, moved=(), shift=(0, 0, 0)):
    return [leads.solid(LIBRARY, PARTS[i-1]) + (shift if i in moved else 0) for i in sorted(ids)]


def body(rings, plugs):
    return [surface(rings), *(SHELL @ plug[:3, :3].T + plug[:3, 3] for plug in plugs)]


def state(label, ids, names, moved=(), shift=(0, 0, 0), turning=()):
    """Length, bends and distances of cables that are in place together."""
    fixed = ribbon.scene(solids(ids, moved, shift) + [t for name in turning for t in swept(name)])
    fitted = {}
    for name in names:
        key = name[0]
        centres, rings, plugs = robot.lead(name)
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
    line = np.column_stack([np.zeros(76), np.full(76, -120), np.arange(-191, -267, -1)])
    gap = min(near(view, line) for view in [ribbon.scene(solids(ids-{63})), *(view for view, _ in fitted.values())]) - 4
    print(f"charging plug: {gap:.1f} mm free around it")
    require(gap > 0, "charging plug")


def plug(step, socket, ids, names):
    """Bring a plug in along its socket, from 14 mm in front of it, and look for a finger's way to its latch."""
    pose, owner = robot.pose(socket), int(socket.partition(":")[0])
    others = solids(ids - {owner})
    for name in names:
        _, rings, plugs = robot.lead(name)
        others += body(rings, plugs)
    view = ribbon.scene(others)
    points = np.unique((SHELL @ pose[:3, :3].T + pose[:3, 3]).reshape(-1, 3), axis=0)
    way = near(view, points[None] + np.arange(0, 37, 2)[:, None, None]*pose[:3, 2])
    clip = np.array([[x, y, z] for x in range(-7, 8, 2) for y in range(13, 23, 2) for z in range(11, 21, 2)])
    latch = near(view, clip @ pose[:3, :3].T + pose[:3, 3])
    print(f"step {step}: plug at {socket}, {way:.1f} mm free on its way, {latch:.1f} mm free at its latch")
    require(way > .3 and latch > .3, step, socket)



if __name__ == "__main__":
    fitted = state("complete", MAIN, ["B", "C"], turning="BC")
    charging(fitted, MAIN)
    loose = ["B-loose", "C-loose"]
    state("loose", MAIN, loose)
    for key in "BC":
        other = "C" if key == "B" else "B"
        plug(34, BOOK["leads"][key]["from"], MAIN, [other+"-loose"])
        plug(35, "63:"+key, MAIN, [other])
    for distance in range(0, 101, 20):
        state("rear beam", MAIN, loose, REAR, (0, 0, -distance))
    for distance in range(0, 261, 20):
        # The whole loose cable on the left travels with its motor.
        offset = np.array([-distance, 0, 0])
        _, rings, ends = robot.lead("B-loose")
        other = body(*robot.lead("C-loose")[1:])
        gap = ribbon.gap(ribbon.scene(solids(MAIN - REAR - LEFT) + other), rings + offset)
        require(gap > .5, "left cable", distance, gap)
        gap = ribbon.gap(ribbon.scene(solids(LEFT, LEFT, offset)), robot.lead("C-loose")[1])
        require(gap > .5, "right cable", distance, gap)
    for distance in range(0, 121, 10):
        state("remove EV3", MAIN - REAR - LEFT, ["C-loose"], BRICK, (-distance, 0, 0))
