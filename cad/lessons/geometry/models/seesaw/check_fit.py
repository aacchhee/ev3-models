"""Measure both cables of the Seesaw against every part, the swing of the legs, the tilt and the battery change.

Usage: python -B cad/lessons/geometry/models/seesaw/check_fit.py FOLDER_WITH_LDRAW_ZIP
Coordinates in LDraw units, 25 LDU are 1 cm. Y points down.
"""
from pathlib import Path
import sys

import numpy as np

import generate as g
import ribbon
from connections import placed
from flat_cable import surface

EV3 = g.EV3
# Parts of the first rider that move with the hub. The second rider has the same rows, 74 further on.
HUB = [2, 18, 19, 25, 26, 27, 29, 31, 37, 39, 41, 47, 53]
LOWER = [28, 30, 38, 40]
SHIN = [32, 33, 34, 35, 36, 42, 43, 44, 45, 46, 48, 49, 50, 51, 52, 54, 55, 56, 57, 58]
STAND = range(175, 195)
PEGS = {165, 167, 170, 172}  # The four blue pins under the EV3.
TRAVEL = np.linspace(9.75, 63.25, 7)  # The hub at both stops of the legs, in degrees below level. The model stands at 12.
TILT = 16  # The seesaw touches the table a little earlier.
LEAST = 2.  # Free space around a cable in mm.
library = None


def solid(row, design=None):
    part, _, at, turn = row
    return library.triangles(f"{design or part}.dat") @ np.reshape(turn, (3, 3)).T + np.array(at)


def tilt(degrees):
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def leg(angle, rider):
    """Both legs of a rider with the hub at this angle."""
    face = 1 - 2*rider  # The riders look at each other.
    turn = tilt(-(angle-12)*face)
    hub, seat = np.array([0, 0, -500.*face]), np.array([0, -60., -500*face])
    knee = np.array([0, 120*np.sin(np.radians(12)), (-500 + 120*np.cos(np.radians(12)))*face])
    shift = turn @ (knee-hub) + hub - knee
    out = []
    for ids, middle in ((HUB, hub), (LOWER, seat)):
        out += [(solid(g.parts[i-1+74*rider]) - middle) @ turn.T + middle for i in ids]
    return out + [solid(g.parts[i-1+74*rider]) + shift for i in SHIN]


def places(design):
    """Cable sockets in the drawing of a part."""
    if design.replace("\\", "/").split("/")[-1] == "54732bs01.dat":
        return [np.eye(4)]
    return [at @ inner for name, at in library.refs(design) for inner in places(str(name))]


def seated(where):
    """The plug in the plan sits in a real socket of the part and its latch lies in the keyway."""
    ref, _, port = where.partition(":")
    row = g.parts[int(ref)-1]
    plug = np.array([[1., 0, 0, 0], [0, -1, 0, -17], [0, 0, -1, 9], [0, 0, 0, 1]])  # In the frame of the socket.
    seats = [g.matrix(row) @ place @ plug for place in places(row[0] + ".dat")]
    plug = g.matrix(g.sheets.plug(g.parts, where))
    return min(max(np.abs(seat[:3, 3]-plug[:3, 3]).max(), 20*np.abs(seat[:3, :3]-plug[:3, :3]).max()) for seat in seats)


def pipe(start, end, radius):
    """A round bar for the charging plug or a fingertip."""
    start, end = np.array(start, float), np.array(end, float)
    along = ribbon.unit(end-start)
    u = ribbon.unit(np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else [1, 0, 0]))
    t = np.linspace(0, 2*np.pi, 13)[:, None]
    rim = radius*(np.cos(t)*u + np.sin(t)*np.cross(along, u))
    a, b = start+rim, end+rim
    return np.array([[a[i], a[i+1], b[i]] for i in range(12)] + [[a[i+1], b[i+1], b[i]] for i in range(12)])


def cloud(faces):
    return np.concatenate([faces.reshape(-1, 3), faces.mean(1), ((faces+np.roll(faces, 1, 1))/2).reshape(-1, 3)])


def distance(view, points):
    import open3d as o3d
    return .4*float(view.compute_distance(o3d.core.Tensor(points.astype(np.float32))).numpy().min())


def need(ok, text):
    print(("" if ok else "CHECK ") + text)
    if not ok:
        need.failed.append(text)


need.failed = []


def pair(names, around, title):
    """Length, bends, twist and free space of two cables that lie together."""
    shell, bodies, rings = library.triangles("933c01.dat"), {}, {}
    view = ribbon.scene(around)
    for name in names:
        centres, rings[name], plugs, _ = g.cable(name)
        length, flat, edge = ribbon.bends(centres, rings[name])
        turn, free = ribbon.twist(centres, rings[name]), ribbon.gap(view, rings[name])
        cm = g.routes[name]["cm"]
        need(length <= cm-1 and flat >= 7 and edge >= 15 and turn <= 1.5 and free >= LEAST,
             f"{title}, {name}: {length:.1f} of {cm} cm, bends {flat:.1f} mm over the flat and {edge:.1f} mm on edge, "
             f"twist {turn:.2f} degrees per mm, {free:.1f} mm free")
        bodies[name] = [surface(rings[name]), *(placed(shell, pose) for pose in plugs)]
    one, two = names
    free = min(ribbon.gap(ribbon.scene(bodies[one]), rings[two]), ribbon.gap(ribbon.scene(bodies[two]), rings[one]))
    need(free >= 1, f"{title}: {free:.1f} mm between the two cables")
    return bodies, rings


def main():
    global library
    library = g.Library(Path(sys.argv[1]) / "ldraw-library.zip")
    moving = {i+74*r for r in (0, 1) for i in HUB+LOWER+SHIN}
    still = {i: solid(row) for i, row in ((k+1, v) for k, v in g.parts.items()) if i not in moving and i != EV3}
    swing = [t for angle in TRAVEL for rider in (0, 1) for t in leg(angle, rider)]
    brick = [solid(g.parts[EV3-1]), solid(g.parts[EV3-1], "95646c01")]  # With AA batteries and with the thicker battery.
    centre = np.array(g.parts[192-1][2]) * [0, 1, 1]
    rocking = [(still[i]-centre) @ tilt(way) + centre for i in STAND for way in (-TILT, -TILT/2, TILT/2, TILT)]
    charger = pipe([0, 20, 141], [0, 20, 214], 12)
    finished = [*still.values(), *swing, *brick, *rocking, charger]

    for name in "BC":
        for where in g.routes[name]["plugs"]:
            off = seated(where)
            need(off < .75, f"Plug {name} at {where}: {off:.2f} LDU from the socket of the part")
    bodies, rings = pair("BC", finished, "Finished, all leg positions and tilts, charging plug in")
    low = max((rings[name] @ tilt(way))[..., 1].max() for name in "BC" for way in (-TILT, TILT))
    floor = max(still[i][..., 1].max() for i in STAND)
    need(low < floor-50, f"The cables stay {(floor-low)*.4:.0f} mm above the table when the seesaw tilts")

    # The way of each plug into its socket and room for a finger on its latch. The plug in the next port stays in.
    shell = library.triangles("933c01.dat")
    for name in "BC":
        other = bodies["C" if name == "B" else "B"]
        for where in g.routes[name]["plugs"]:
            pose = g.matrix(g.sheets.plug(g.parts, where))
            hosts = {int(where.partition(":")[0])}
            view = ribbon.scene([*(t for i, t in still.items() if i not in hosts), *swing, *([] if EV3 in hosts else brick), *other])
            free = min(distance(view, cloud(placed(shell, pose)) + pose[:3, 2]*way) for way in range(0, 72, 4))
            need(free > .4, f"Plug {name} at {where}: {free:.1f} mm beside its way in")
            tip = (pose @ [5.5, 21, 25, 1])[:3]  # The end of the latch sticks out 3 mm in front of the socket.
            finger = cloud(pipe(tip, tip + pose[:3, 1]*50, 14))
            everything = ribbon.scene([*still.values(), *swing, *brick, *other])
            free = distance(everything, finger)
            need(free > 0, f"Plug {name} at {where}: {free:.1f} mm beside a finger on the latch")

    # The battery change. The EV3 goes straight up, then it turns on its side in the hand.
    beside = ribbon.scene([*(t for i, t in still.items() if i not in PEGS), *swing])
    way = min(distance(beside, cloud(brick[1]) + [0, -up, 0]) for up in range(10, 151, 10))
    need(way > .3, f"The EV3 on its way up: {way:.1f} mm to the other parts")
    for title, names, pose in (("Lifted", ("B-lifted", "C-lifted"), "lifted"), ("Turned", ("B-turned", "C-turned"), "turned")):
        around = [*still.values(), *swing, *(placed(t, g.poses[pose]) for t in brick)]
        if pose == "turned":
            row = g.parts[EV3-1]
            lid = solid(["99143", 71, np.add(row[2], [0, 90, 0]), row[3]])
            out = g.poses[pose][:3, :3] @ [0, 1, 0]
            around += [placed(lid, g.poses[pose]) + out*way for way in range(0, 181, 20)]
        pair(names, around, title)
    if need.failed:
        raise SystemExit(f"{len(need.failed)} checks failed")


if __name__ == "__main__":
    main()
