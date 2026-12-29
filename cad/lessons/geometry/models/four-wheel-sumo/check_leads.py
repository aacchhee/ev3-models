"""Measure the Four-wheel Sumo cable and plug clearances in the assembled and service positions."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import leads
from leads import ROOT, ribbon
from flat_cable import surface

robot = leads.Robot("four-wheel-sumo")
BOOK, PARTS = robot.book, robot.parts
LIBRARY = leads.Library(ROOT / "ldraw/used-parts.zip")
SHELL = LIBRARY.triangles(leads.PLUG + ".dat")
MAIN = robot.upto(59)


def require(condition, *message):
    if not condition:
        raise ValueError(*message)


def rotating(rings, plugs):
    """Distance to the swept tyres and gears, folding the two sides together."""
    x, y, z = np.vstack(body(rings, plugs)).reshape(-1, 3).T
    z = abs(z - 338)
    gaps = []
    for centre, radius, offset, half in [(970, 72, 210, 33), (1130, 72, 210, 33),
                                          (970, 53, 140, 11), (1130, 53, 140, 11), (1050, 33, 140, 11)]:
        radial = np.hypot(x - centre, y - 14) - radius
        gaps.append(np.hypot(radial.clip(0), (abs(z - offset) - half).clip(0)).min())
    return .4 * min(gaps)


def solids(ids):
    return [leads.solid(LIBRARY, PARTS[i-1]) for i in sorted(ids)]


def body(rings, plugs):
    return [surface(rings), *(SHELL @ plug[:3, :3].T + plug[:3, 3] for plug in plugs)]


def state(label, ids, names):
    """Length, bends and distances of cables that are in place together."""
    fixed = ribbon.scene(solids(ids))
    fitted = {}
    for name in names:
        key = name[0]
        centres, rings, plugs = robot.lead(name)
        length, flat, edge = ribbon.bends(centres, rings)
        gap, twist, cm = ribbon.gap(fixed, rings), ribbon.twist(centres, rings), BOOK["leads"][key]["cm"]
        pair = min((min(ribbon.gap(view, rings), ribbon.gap(ribbon.scene(body(rings, plugs)), line)) for view, line in fitted.values()), default=np.inf)
        print(f"{label}: {name} {length:.1f} of {cm} cm, bends {flat:.1f} mm over the flat and {edge:.1f} mm on edge, "
              f"turns {twist:.1f} degrees a mm, parts {gap:.2f} mm, cables {pair:.2f} mm")
        sweep = rotating(rings, plugs)
        print(f"  wheels and gears {sweep:.1f} mm")
        require(sweep > .5 and length < cm and flat >= 3.5 and edge >= 8 and gap > .5 and pair > .5, label, name)
        fitted[name] = ribbon.scene(body(rings, plugs)), rings
    return fitted


def near(view, points):
    import open3d as o3d
    return .4 * float(view.compute_distance(o3d.core.Tensor(np.reshape(points, (-1, 3)).astype(np.float32))).numpy().min())


def charging(fitted, ids):
    """The plug of the charger, 8 mm wide, comes to the socket below the ports 1 to 4 from behind."""
    line = np.column_stack([np.arange(1161, 1237), np.full(76, -106), np.full(76, 338)])
    gap = min(near(view, line) for view in [ribbon.scene(solids(ids-{69})), *(view for view, _ in fitted.values())]) - 4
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
    fitted = state("complete", MAIN, "43BC")
    charging(fitted, MAIN)
    state("motors", MAIN, ["B", "C", "3-loose", "4-loose"])
    state("loose", MAIN, [k+"-loose" for k in "43BC"])
    for k in "43BC":
        plug(55 if k in "34" else 56, BOOK["leads"][k]["from"], MAIN-{69,78,79,68,67,71,70}, [i+"-loose" for i in "43BC" if i!=k and k!="3"])
        plug(60 if k in "BC" else 61, "69:"+k, MAIN, [i for i in "43BC" if i!=k])
    for key in "34BC":
        _, rings, ends = robot.lead(key+"-loose")
        scene = ribbon.scene(body(rings,ends))
        for group, axis in [([69], [0,-1,0]), ([78,67,68],[0,0,-1]), ([79,70,71],[0,0,1])]:
            points = np.vstack(solids(group)).reshape(-1,3)[::4]
            gap = min(near(scene,points+np.array(axis)*d) for d in range(0,201,5))
            print(key,group,round(gap,2),"mm during removal")
            require(gap > .5, key, group)
