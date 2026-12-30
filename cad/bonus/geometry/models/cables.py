"""Flat EV3 cables with keyed plugs in the pictures of the bonus guides. The curve itself comes from cad/ribbon.py.

LEADS in an assemble.py holds one entry for each cable, named after its port:
    "B": dict(cm=25, device=#n, brick=#n, by=#n, ways=[(step, way), ...])
Optional deviceOut replaces OUT at the device end when a beam limits the approach.
Each way holds from its step on until the next one. It has
    ends     which plugs sit in their socket: "device", "brick", both as "device brick", or "" for a loose cable
    points   control points of the centreline from the device to the EV3. A loose plug sits on its end of them
    flat     {point: [x, y, z]} direction of the width there, as in ribbon.py
    level    side of the latch of a loose plug, one direction or one for each end
    until    last step whose parts are in its way, when the later ones are still on the table
    named    True for port letters although nothing moves, to compare the cables
    fold     True when a part close behind a plug makes the cable turn right there, more sharply than elsewhere
    carry    how far behind a plug the cable comes along when a picture pulls that plug out, in LDU, one length or one
             for each end. The shift fades out over it. Without it a cable that turns back runs through its own plug.
    pulled   {points, flat} of its own for pictures with a plug pulled out, where parts are in the way of carry
    away     True when it belongs to a unit as drawn in its first step, moved by PULL and POSE
A picture shows a cable when it shows part #by, the device when left out. In the step where a way begins the cable has
its full colour, plugs that go in now are pulled out with an arrow, and these or a loose one carry the port letter.
"""
from functools import cache
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[3]))
import ribbon  # noqa: E402 - needs the path above
from flat_cable import surface  # noqa: E402

PLUG, SOCKET = "933c01.dat", "54732bs01.dat"
# Sockets of the EV3 by their X position. A to D are at +Z, 1 to 4 at -Z.
PORTS = {"A": -57, "B": -29, "C": -1, "D": 27, "1": -57, "2": -19, "3": 19, "4": 57}
OUT = 46  # How far a plug is pulled out, in LDU.
TIP = -19  # Local Z of the front of a plug.
MOUTH = -2  # Where the front of the socket is on a seated plug.
ENDS = "device", "brick"
FOLD = 2.2  # Least bend over the flat of a cable that folds behind its plug, in mm. Elsewhere it is 3.5.
TWIST = 5  # Degrees that a cable may turn about itself in 1 mm.


def box(low, high):
    """Triangles around a block between two corners."""
    corner = np.array([[(low, high)[i >> axis & 1][axis] for axis in range(3)] for i in range(8)], float)
    sides = (0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)
    return corner[[[(a, b, c), (a, c, d)] for a, b, c, d in sides]].reshape(-1, 3, 3)


FRONT = box((-85, -80, -100), (85, 0, 100))  # Kept free in front of the EV3, in its own axes.


def shifted(z):
    pose = np.eye(4)
    pose[2, 3] = z
    return pose


def frame(row):
    """The pose of a part in a drawing."""
    pose = np.eye(4)
    pose[:3] = np.column_stack([np.reshape(row[3], (3, 3)), row[2]])
    return pose


class Leads:
    def __init__(self, library, table, pulls=None, poses=None):
        self.library, self.table = library, table
        self.pulls, self.poses = pulls or {}, poses or {}
        self.shapes = {}  # LDraw lines of every different cable, for the renderer.

    @cache
    def sockets(self, design):
        if Path(design).name == SOCKET:
            return [np.eye(4)]
        return [at @ pose for name, at in self.library.refs(design) for pose in self.sockets(name)]

    def seat(self, row, port=None):
        """The pose of a plug in the socket of this part. Local Z leaves the socket, X is the width, +Y the latch."""
        poses = self.sockets(row[0]+".dat")
        if port:
            side = 1 if port in "ABCD" else -1
            poses = [p for p in poses if abs(p[0, 3]-PORTS[port]) < .1 and p[2, 3]*side > 0]
        pose, = poses
        socket = np.eye(4)
        socket[:3, 3] = 0, -17, 9
        return frame(row) @ pose @ socket @ np.diag([1, -1, -1, 1])

    def way(self, name, n):
        """The way of a cable in step n and whether it begins there."""
        since, way = max(((s, w) for s, w in self.table[name]["ways"] if s <= n), key=lambda sw: sw[0], default=(0, None))
        return way, since == n

    def curve(self, name, way, rows, out=(0, 0)):
        """Centreline, cross-sections and the poses of both plugs. rows are the drawn parts by #n."""
        if any(out):
            way = way | way.get("pulled", {})
        lead, points, plugs = self.table[name], np.array(way["points"], float), []
        level = np.broadcast_to(way.get("level", [0, -1, 0]), (2, 3))
        along = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
        moved = points.copy()
        carry = np.broadcast_to(way.get("carry", 0), 2)
        for end, line, up, away, length in zip(ENDS, (points[::-1], points), level, out, carry):
            if end in way["ends"]:
                pose = self.seat(rows[lead[end]], name if end == "brick" else None)
            else:
                pose = ribbon.loose(line, up)
            if away and length:
                behind = along if end == "device" else along[-1]-along
                fade = (1+np.cos(np.pi*np.minimum(behind/length, 1)))/2
                moved += away * fade[:, None] * pose[:3, 2]
            plugs.append(pose @ shifted(away))
        return *ribbon.cable(moved, *plugs, way.get("flat", {}), 2 if way.get("fold") else 6), plugs

    def shape(self, rings, plugs):
        lines = [*ribbon.quads(rings), *(
            " ".join(["1 47", *(f"{v:.4f}" for v in (*pose[:3, 3], *pose[:3, :3].ravel())), PLUG]) for pose in plugs)]
        key = "cable-"+hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]
        self.shapes[key+".dat"] = lines
        return key

    def triangles(self, rings, plugs):
        shell = self.library.triangles(PLUG)
        return [surface(rings), *(shell @ pose[:3, :3].T + pose[:3, 3] for pose in plugs)]

    def picture(self, n, rows, off=False, eye=None, seated=False):
        """The cables of a picture of step n: (port, row, new or not, arrows, [(letter, point, arrow)], triangles) for each.

        off is for a step that takes things apart. It shows the plugs just out of their sockets.
        A loose plug hidden from the side eye gets no letter. seated is for the finished robot, without arrows or letters.
        """
        found, others = [], None
        for name, lead in self.table.items():
            way, new = self.way(name, n)
            new &= not seated
            if not way or lead.get("by", lead["device"]) not in rows:
                continue
            old = self.way(name, n-1)[0] if new and n > 1 else None
            before = old["ends"] if old else ""
            if old and old.get("away") and before == way["ends"]:
                new = False  # Its unit has only slid into place.
            if off and new and (going := [end for end in ENDS if end in before and end not in way["ends"]]):
                way = old | {"named": False}
            else:
                going = [end for end in ENDS if new and end in way["ends"] and end not in before]
            if any(end in way["ends"] and lead[end] not in rows for end in ENDS):
                continue
            distance = {"device": lead.get("deviceOut", OUT), "brick": OUT}
            _, rings, plugs = self.curve(name, way, rows, [distance[end]*(end in going) for end in ENDS])
            arrows = []
            for end, pose in zip(ENDS, plugs):
                if end in going:
                    line = [tuple((pose[:3, 3]+z*pose[:3, 2]).tolist()) for z in (TIP-1, MOUTH-distance[end])]
                    arrows.append(line[::-1] if off else line)
            # Letters go to the plugs that move and to a loose one for the EV3. The number is the arrow they depend on.
            moved, tags = [end for end in ENDS if end in going], []
            for end, pose in zip(ENDS, plugs) if new else ():
                if end not in going:
                    if not way.get("named") and (end == "device" or end in way["ends"]):
                        continue
                    if eye is not None:
                        if others is None:
                            others = ribbon.scene([self.solid(row) for row in rows.values() if row[0]+".dat" not in self.shapes])
                        if not ribbon.seen(others, pose[:3, 3]+18*pose[:3, 2], eye):
                            continue
                tags.append((name, tuple((pose[:3, 3]+30*pose[:3, 2]).tolist()), moved.index(end) if end in going else -1))
            row = [self.shape(rings, plugs), 0, [0, 0, 0], [1, 0, 0, 0, 1, 0, 0, 0, 1]]
            found.append((name, row, new, arrows, tags, self.triangles(rings, plugs)))
        return found

    def spans(self, last):
        """Every way as (name, way, first step, last step)."""
        for name, lead in self.table.items():
            for (first, way), after in zip(lead["ways"], [*(step for step, _ in lead["ways"][1:]), last+1]):
                yield name, way, first, after-1

    def placed(self, parts, way, step):
        """The parts as a way finds them: in their seats, or as drawn in this step."""
        if not way.get("away"):
            return parts
        found = []
        for i, (since, (pid, col, at, turn)) in enumerate(parts, 1):
            for ids, move in self.poses.get(f"{step:02}", []):
                if i in ids:
                    at, turn = move(at, turn)
            for ids, shift in self.pulls.get(f"{step:02}", []):
                if i in ids:
                    at = [a+b for a, b in zip(at, shift)]
            found.append((since, [pid, col, at, turn]))
        return found

    def solid(self, row):
        return self.library.triangles(row[0]+".dat") @ np.reshape(row[3], (3, 3)).T + row[2]

    def around(self, parts, name, first, final, gone=(), sweep=None):
        """Triangles of everything but cables that is there in these steps, with both batteries and the floor.

        A box in front of the EV3 keeps cables off its display and buttons.
        """
        found = [self.solid(row) for i, (step, row) in enumerate(parts, 1) if step <= final
                 and not any(since <= first and final <= until and i in ids for since, until, ids in gone)]
        step, (_, _, at, turn) = parts[self.table[name]["brick"]-1]
        if step <= final:
            low = np.add(at, np.reshape(turn, (3, 3)) @ [0, 90, 0])
            found += [self.solid([battery, 0, low, turn]) for battery in ("95656", "99143")]
            found.append(FRONT @ np.reshape(turn, (3, 3)).T + at)
        for i, move in sweep(final) if sweep else ():
            pid, col, at, turn = parts[i-1][1]
            found.append(self.solid([pid, col, *move(at, turn)]))
        low = max(solid[..., 1].max() for solid in map(self.solid, (row for _, row in parts)))
        a, b, c, d = ([x, low, z] for x, z in ((-2000, -2000), (2000, -2000), (2000, 2000), (-2000, 2000)))
        return [*found, np.array([[a, b, c], [a, c, d]], float)]

    def check(self, parts, last, gone=(), sweep=None):
        """Stop when a cable is too short, bends too sharply or touches a part, a battery or another cable.

        parts are the rows with the step that adds each. gone is the table GONE of the guide. sweep(step) gives
        [(#n, move), ...] for parts that move in the model as built then. move is as in POSE.
        """
        faults = []
        drawn = {}
        spans = list(self.spans(last))
        for k, (name, way, first, final) in enumerate(spans):
            now = self.placed(parts, way, first)
            rows = {i: row for i, (_, row) in enumerate(now, 1)}
            here = self.around(now, name, first, way.get("until", final), gone, sweep)
            centres, rings, plugs = self.curve(name, way, rows)
            length, flat, edge = ribbon.bends(centres, rings)
            rest = ribbon.bends(centres[15:-15], rings[15:-15])[1] if way.get("fold") else flat
            free, twist = ribbon.gap(ribbon.scene(here), rings), ribbon.twist(centres, rings)
            text = (f"cable {name} from step {first}: {length:.1f} of {self.table[name]['cm']} cm, bends {flat:.1f} mm over "
                    f"the flat and {edge:.1f} mm on edge, twist {twist:.1f}° per mm, {free:.1f} mm from the parts")
            print(" ", text)
            if length > self.table[name]["cm"] or flat < (FOLD if way.get("fold") else 3.5) or rest < 3.5 or edge < 8 or twist > TWIST or free <= .5:
                faults.append(text)
            drawn[k] = rings, ribbon.scene(self.triangles(rings, plugs))
            for j in range(k):
                other, _, begin, end = spans[j]
                if other != name and begin <= final and first <= end and min(
                        ribbon.gap(drawn[j][1], rings), ribbon.gap(drawn[k][1], drawn[j][0])) <= .5:
                    faults.append(f"cables {other} from step {begin} and {name} from step {first} touch")
        return faults


def annotate(file, tags):
    """Write the port letters into a finished drawing and keep its credits."""
    from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
    image = Image.open(file)
    info = PngImagePlugin.PngInfo()
    for key, value in image.text.items():
        info.add_text(key, value)
    image = image.convert("RGB")
    draw, size = ImageDraw.Draw(image), max(image.size)//55
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", round(size*1.3))
    inside = {letter for letter, at in tags if all(0 <= v <= side for v, side in zip(at, image.size))}
    for letter, (x, y) in tags:
        if letter in inside and not all(0 <= v <= side for v, side in zip((x, y), image.size)):
            continue  # The other end of this cable is beside a close-up, a letter without its plug would mislead.
        x, y = (min(max(v, size+2), side-size-2) for v, side in zip((x, y), image.size))
        draw.rounded_rectangle([x-size, y-size, x+size, y+size], radius=size//4, fill="white", outline="#253541", width=2)
        draw.text((x, y), letter, font=font, anchor="mm", fill="#253541")
    image.save(file, pnginfo=info)
