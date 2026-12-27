"""Recheck the parked Educator and each alternative directly from the tagged LDraw sources.

Uses nominal dimensions from the pinned LDraw parts in LDU (0.4 mm). Recover
the assembly frame first, except when checking the common floor. This checks
selected contacts, linkage geometry and lead length budgets, not material flex.
"""
from math import cos, degrees, dist, hypot, radians, sin
from math import asin, atan2
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from step_plan import part_rows

# Match the 70 LDU tyre to the rear ball of radius 22.5 at (0, 40, -260).
PITCH = asin((70 - 22.5) / hypot(40, 260)) - atan2(40, 260)


def check(label, ok):
    if not ok:
        raise ValueError(label)


def near(a, b):
    return dist(a, b) < .001


def level(v):
    x, y, z = v
    return x, y*cos(PITCH) + z*sin(PITCH), z*cos(PITCH) - y*sin(PITCH)


def world(v):
    x, y, z = v
    return x, y*cos(PITCH) - z*sin(PITCH), z*cos(PITCH) + y*sin(PITCH)


class Parts:
    def __init__(self, name=""):
        self.rows = []
        source = (HERE / name / "model.ldr").read_text().splitlines()
        for _, row in part_rows(source):
            fields = row.split()
            p = list(map(float, fields[2:5]))
            axes = [list(map(float, fields[i:14:3])) for i in (5, 6, 7)]
            if name != "cuboid":
                p, axes = level(p), [level(a) for a in axes]
            self.rows.append((Path(fields[-1]).stem, int(fields[1]), p, axes))

    def at(self, pid, pos, *, axis=None, colour=None):
        found = [(p, a) for k, c, p, a in self.rows if k == str(pid) and near(p, pos)
                 and (colour is None or c == colour)]
        check((pid, pos, "missing or doubled"), len(found) == 1)
        p, axes = found[0]
        if axis:
            check((pid, pos, "axis"), near(axes[axis[0]], axis[1]))
        return p, axes


def point(frame, x, y, z):
    p, (a, b, c) = frame
    return [p[i] + x*a[i] + y*b[i] + z*c[i] for i in range(3)]


def chassis():
    base = Parts()
    brick = base.at("99141c01", (0, -220, -80))
    battery = base.at(95656, point(brick, 0, 90, 0))
    check("battery hooks", all(near(a, b) for a, b in zip(brick[1], battery[1])))
    ball, _ = base.at(99948, (0, 40, -260))
    cup = base.at(92911, ball)
    # Socket cross holes at local X = ±20, Z = 40.
    base.at(4519, point(cup, -20, 0, 40))
    base.at(6558, point(cup, 20, 0, 40))
    floor = world(ball)[1] + 22.5
    for s in (-1, 1):
        rim, _ = base.at(56908, (s*150, 0, 0))
        tyre, _ = base.at(41897, rim, axis=(2, (-s, 0, 0)))
        check("tyre and ball tangent", abs(world(tyre)[1]+70-floor) < .001)
        shaft, _ = base.at(55013, (s*108, 0, 0), axis=(0, (-s, 0, 0)))
        tooth, _ = base.at(41669, (s*180, 0, 0), axis=(1, (s, 0, 0)))
        # Hub boss ends at 20. The cap starts at -10, its cross bore at -8.
        check("boss contact", abs(abs(tooth[0] - rim[0])-30) < .001)
        overlap = abs(shaft[0]) + 79.5 - (abs(tooth[0])-8)
        check("axle end in tooth", 15 < overlap <= 16)
        base.at(43093, (90*s, -28, 64), axis=(0, (-s, 0, 0)))
        base.at(43093, (90*s, -44, 52), axis=(0, (s, 0, 0)))
    centres = [p for pid, _, p, _ in base.rows if pid == "41897"]
    check("120 mm wheel track", abs(.4*dist(*centres) - 120) < .001)
    print("56 mm tyres, 120 mm track. Left motor B, right motor C.")
    print(f"Pitch {degrees(PITCH):.4f} deg, common floor {floor:.3f} LDU, "
          f"cap bore engagement {overlap:.2f} LDU")
    return base, floor


def attachments(base, floor):
    for name, s in (("color-down", 1), ("color-front", 1), ("touch", -1)):
        parts = Parts(name)
        fork = base.at(32348, (100*s, 4, 148))
        carrier = parts.at("33299a", (160*s, 4, 148))
        check("carrier on fork", near(point(fork, 0, -60*s, 0), carrier[0]))
        sensor = parts.at(95648 if s < 0 else 95650, point(carrier, 0, 20, 20))
        check("integral pin into sensor", near(point(carrier, 0, 20, 40), point(sensor, 0, 0, 20)))
        if name == "color-down":
            # The lens is 70 forward and 46.5 above the sensor axle.
            gap = floor - world(point(sensor, 0, -46.5, -70))[1]
            check("downward lens", 20 < gap < 23)
            print(f"Lens centre {gap*.4:.2f} mm above ground")
        elif name == "touch":
            # Relative to the axle, 99386 reaches 80 and 99385c01 reaches 70.
            button, shell = (point(sensor, 0, -40, z) for z in (-80, -70))
            check("button protrusion", abs(button[2]-shell[2]-10) < .001)
            check("free approach", max(p[2] for _, _, p, _ in base.rows) < shell[2])
        else:
            check("forward lens", near(point(sensor, 0, -46.5, -70), (140, -42.5, 198)))
    gyro = Parts("gyro")
    gyro.at(99380, (0, -216, -288), axis=(1, (0, 1, 0)))
    rear = base.at(32316, (0, -100, -220))
    front = Parts("ultrasonic")
    plan = json.loads((HERE / "ultrasonic/plan.json").read_text())
    blue = next(step for step in plan["steps"] if step["id"] == "ultrasonic-blue")
    (pins, offset), = blue["pull"]
    x, y, z = level(offset)
    check("ultrasonic pin collars stay behind the bar",
          sorted(pins) == [503, 505] and abs(x) + abs(y) < .001 and z < -20)
    eyes = front.at(95652, (0, 40, 60), axis=(2, (0, 0, -1)))
    bridge = base.at(64179, (0, -80, 40))
    for s in (-1, 1):
        cheek = gyro.at(32348, (s*20, -216, -288))
        check("bent mast end", near(point(cheek, 48, 0, 96), (20*s, -120, -240)))
        gyro.at(32054, point(rear, 0, -20, s*20), axis=(0, (0, 0, 1)))
        front.at(6558, point(bridge, -40, 20, -20*s), axis=(0, (0, 0, -1)))
        front.at(2780, point(eyes, 40*s, -40, -10))
        check("aperture ahead of bracket", point(eyes, 40*s, -40, -71)[2] > 90)
    print("Probe axes, touch face, mast and ultrasonic pin seats OK")


def fork_sweep(floor):
    lift = Parts("medium")
    pivot = (0, -80, 160)
    for s in (-1, 1):
        back = lift.at(41678, (s*40, -90, 60))
        front = lift.at(32291, back[0])
        lift.at(4519, (s*40, -100, 60))
        for dy in (-10, 10):
            lift.at(32054, point(back, dy, s*20, -20), axis=(0, (-s, 0, 0)))
            lift.at(2780, point(front, dy, 20, -s*10))
        beam = lift.at(32009, (90*s, 0, 160))
        check("fork pivot", near(point(beam, 80, 90*s, 0), pivot))
        lift.at(32062, point(beam, 0, 10*s, -160))
    lift.at(3706, (0, 0, 320))
    drive = lift.at(32072, (0, -80, 140), axis=(2, (0, 0, 1)))
    driven = lift.at(32072, (-20, -80, 160), axis=(2, (1, 0, 0)))
    check("axes intersect", near(point(drive, 0, 0, 20), point(driven, 0, 0, 20)))
    # An output knob pointing towards the motor meets the gap between two
    # input knobs turned together with the red drive shaft.
    check("output phase", near(point(driven, 0, -22, 0), (-20, -80, 138)))
    for y in (-22, 22):
        gap = dist(point(driven, 0, -22, 0), point(drive, -22, 0, 0) if y < 0 else point(drive, 0, 22, 0))
        check("input phase", 16 < gap < 17)
    red = lift.at(32062, (0, -80, 130))
    check("input key", near(red[1][1], drive[1][1]))
    black = lift.at(3706, (-50, -80, 160))
    check("output key", near(black[1][1], tuple(-x for x in driven[1][0])))
    heights = []
    for deg in range(91):
        angle = radians(deg)
        y = pivot[1] + 80*cos(angle) - 160*sin(angle)
        z = pivot[2] + 80*sin(angle) + 160*cos(angle)
        heights.append(floor - world((0, y, z))[1] - 9)
    check("crossbar above floor", min(heights) > 0 and heights == sorted(heights))
    print(f"Fork crossbar lower envelope at 0, 45 and 90 deg: "
          f"{heights[0]*.4:.1f}, {heights[45]*.4:.1f} and {heights[-1]*.4:.1f} mm")


def trace(points):
    """Sample the same Catmull–Rom centre line used by draw.tube."""
    import numpy as np
    q = np.array(points)
    ext = np.vstack([2*q[0] - q[1], q, 2*q[-1] - q[-2]])
    for i in range(len(q)-1):
        a, b, c, d = ext[i:i+4]
        for t in np.arange(24)/24:
            yield .5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (-a+3*b-3*c+d)*t**3)
    yield q[-1]


def leads():
    # Approximate centres of the EV3 sockets from parts 54732b and 11035.
    sockets = dict(zip("ABCD", [(x, -203, 59) for x in (-57, -29, -1, 27)]))
    sockets.update(zip("1234", [(x, -203, -219) for x in (-57, -19, 19, 57)]))
    base = json.loads((HERE / "plan.json").read_text())
    routes = dict(base["routes"])
    for key in base["options"]:
        routes.update(json.loads((HERE / key / "plan.json").read_text())["routes"])
    for name, route in routes.items():
        if name == "start":
            continue  # The far end is still loose in this view.
        length = route["mm"]
        path = [level(p) for p in trace(route["points"])]
        if name != "feed":
            check((name, "socket"), near(path[-1], sockets[route["port"]]))
        run = .4*sum(dist(a, b) for a, b in zip(path, path[1:]))
        check((name, run), run < length)
        for x, y, z in path:
            check((name, "tyre"), abs(abs(x)-150) > 40 or hypot(y, z) > 75)
            check((name, "ball"), dist((x, y, z), (0, 40, -260)) > 27.5)
            check((name, "ground"), world((x, y, z))[1] < 65)
        print(f"{name} route {run:.1f} mm of {length} mm")


def target():
    block = Parts("cuboid")
    stacks = set()
    for pid, colour, (x, y, z), axes in block.rows:
        if pid == "32523" and y == -20:
            for layer in (-60, -40, -20):
                block.at(32523, (x, layer, z), colour=colour)
            for edge in (x-20, x+20):
                block.at(6558, (edge, -20, z))
                block.at(2780, (edge, -70, z))
            block.at(2780, (x, -50, z))
            stacks.add(colour)
    check("four matching stacks", stacks == {1, 2, 4, 14})


def thread_plug(lib, drive, routes):
    """Sample the shell of a nominal 11.2 × 9.6 × 19.2 mm plug before fitting the lift."""
    from itertools import product
    import numpy as np
    from scipy.spatial.distance import cdist
    import open3d as o3d
    from connections import placed

    scene = o3d.t.geometry.RaycastingScene(nthreads=1)
    for name, mat in drive.values():
        triangles = placed(lib.triangles(name + ".dat"), mat)
        scene.add_triangles(triangles.reshape(-1, 3).astype(np.float32),
                            np.arange(len(triangles)*3, dtype=np.uint32).reshape(-1, 3))
    box = np.array([pt for pt in product(range(-14, 15, 4), range(-12, 13, 4), range(-24, 25, 4))
                    if any(abs(x) == size for x, size in zip(pt, (14, 12, 24)))])
    def sample(x, z, deg):
        c, s = cos(radians(deg)), sin(radians(deg))
        return box @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + [x, -89, z]
    views = ([sample(0, z, 0) for z in range(110, -78, -3)] +
             [sample(0, -78, d) for d in range(0, 91, 5)] +
             [sample(x, -78, 90) for x in range(0, -181, -3)])
    shell = np.array([world(p) for p in np.concatenate(views)], np.float32)
    gap = min(scene.compute_distance(shell, nthreads=1).numpy())
    check(("lift plug clearance", gap), gap > 4)
    # With the lift still in front of the frame, the loose lead must
    # curve around the brace without folding its 3.6 LDU radius tube.
    path = np.array(list(trace(routes["feed"]["points"])))
    distance = scene.compute_distance(path.astype(np.float32), nthreads=1).numpy()
    check("threaded lead body", min(distance) > 3.6)
    delta = np.diff(path, axis=0)
    a, b = delta[:-1], delta[1:]
    def norm(rows):
        return np.linalg.norm(rows, axis=1)
    radius = .5*norm(a)*norm(b)*norm(a+b) / np.maximum(norm(np.cross(a, b)), 1e-12)
    check("threaded lead bend", min(radius) > 3.6)
    print(f"Loose lead minimum sampled radius {min(radius)*.4:.1f} mm")
    for port in ("B", "C", "gyro"):
        lead = list(trace(routes[port]["points"]))
        check(("threaded lead", port), cdist(path, lead).min() > 7.2)
        distance = min(cdist(chunk, lead).min() for chunk in np.array_split(shell, 60))
        check(("plug and existing cable", port, distance), distance > 3.6)
    print(f"Nominal lift plug, sampled gap to chassis {gap * .4:.1f} mm")


def meshes():
    """Test cross alignment and lead clearances on the pinned LDraw meshes."""
    import numpy as np
    import open3d as o3d
    from scipy.spatial.distance import cdist
    root = HERE.parents[4]
    sys.path[:0] = [str(root / "cad"), str(root / "cad/variants"),
                    str(root / "tools"), str(root / "tools/routine-check")]
    import step_plan
    import audit_geometry as geometry
    from connections import placed, reference
    from pull import joints
    from socket_marks import cross_arm

    geometry.setup(root / "ldraw/used-parts.zip")
    lib = geometry.lib
    parts, routes = {}, {}
    base, rows, _ = step_plan.load(HERE)
    drive = {}
    for folder in [""] + base["options"]:
        plan, rows, frames = step_plan.load(HERE / folder)
        routes.update(plan.get("routes", {}))
        config = {} if folder == "cuboid" else drive.copy()
        for key, row in rows.items():
            name, mat = reference(row.split())
            parts[key] = (name[:-4], mat)
            config[key] = (name[:-4], int(row.split()[1]), mat[:3, 3], mat[:3, :3])
        if not folder:
            drive = config
        ids, values = list(config), list(config.values())
        for i, j, _, _, hole in joints(lib, values):
            arm = cross_arm(lib, values[j], hole)
            if arm is None:
                continue
            # The three rotating motor hubs can turn independently of their
            # shells. Their actual phases are set by the installed shafts.
            if (ids[i], ids[j]) in {(13, 1), (38, 26), (608, 601)}:
                continue
            alignment = max(abs(values[i][3][:, 1:].T @ arm))
            check((folder, ids[i], ids[j], "cross alignment"), alignment > .9999)

    # Compare the leading surfaces in the pitched model with a wall
    # normal to the direction of travel. The switch still needs travel.
    def front(key):
        name, mat = parts[key]
        return placed(lib.triangles(name + ".dat"), mat).reshape(-1, 3)[:, 2].max()
    button = front(303)
    projection = .4*(front(203) - button)
    check("down sensor before switch", 4 < projection < 5)
    check("forward sensor behind switch", front(103) < button)
    check("button clear of chassis and sonar",
          max(front(key) for key in parts if key // 100 in (0, 5)) < button - 10)
    print(f"Down sensor projects {projection:.2f} mm beyond touch button")
    thread_plug(lib, {key: parts[key] for key in drive}, routes)

    # Measure against every compatible body. The down and forward mountings
    # are two positions of the same four pieces.
    for option, ranges in (("front", (0, 1, 3, 4, 5)), ("down", (0, 2, 3, 4, 5)),
                           ("lift", (0, 4, 6))):
        scene = o3d.t.geometry.RaycastingScene(nthreads=1)
        for key, (name, mat) in parts.items():
            if key // 100 in ranges:
                tris = placed(lib.triangles(name + ".dat"), mat)
                scene.add_triangles(tris.reshape(-1, 3).astype(np.float32),
                                    np.arange(len(tris)*3, dtype=np.uint32).reshape(-1, 3))
        cable = ["B", "C", "gyro"]
        cable += ["A"] if option == "lift" else ["touch", "ultrasonic", "color-" + option]
        lines = {}
        for name in cable:
            path = np.array(list(trace(routes[name]["points"])))
            lengths = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
            distance = scene.compute_distance(path.astype(np.float32), nthreads=1).numpy()
            # The plug meshes flare into their sockets, where contact is expected.
            free = (lengths >= 24) & (lengths <= lengths[-1] - 24)
            check((option, name, "cable body"), min(distance[free]) > 3.6)
            for other, previous in lines.items():
                check((option, name, other, "lead clearance"), cdist(path, previous).min() > 7.2)
            if name == "ultrasonic":
                # Before the spare plug is inserted into the brick, the
                # last three waypoints lead out behind the rolling base.
                lead = routes[name]
                loose = np.array(list(trace(lead["points"][:5] + lead["looseEnd"])))
                along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loose, axis=0), axis=1))]
                gap = scene.compute_distance(loose.astype(np.float32), nthreads=1).numpy()
                check((option, "loose length"), along[-1] * .4 <= lead["mm"])
                check((option, "loose body"), min(gap[along >= 24]) > 3.6)
                check((option, "loose plug"), min(gap[along > along[-1]-24]) > 8)
                for other, previous in lines.items():
                    check((option, "loose", other), cdist(loose, previous).min() > 7.2)
            lines[name] = path
        print(f"{option}: {len(lines)} cable paths clear")

    # Rotate the two fork arms and their driving gears in the chassis frame.
    # The meshing surfaces can touch. The repository volume screen flags
    # overlaps from 700 LDU³ and the two gears have a much tighter bound here.
    level_matrix = geometry.rotation(-degrees(PITCH), "x", (0, 0, 0))
    def pose(key, rotation=np.eye(4)):
        name, mat = parts[key]
        return name, rotation @ level_matrix @ mat
    maximum = 0
    for deg in range(0, 91, 5):
        output = geometry.rotation(deg, "x", (0, -80, 160))
        motor = geometry.rotation(-deg, "z", (0, -80, 140))
        contact = geometry.shared(pose(624, output), pose(609, motor))
        if contact:
            maximum = max(maximum, contact[0])
        for arm in (633, 636):
            for support in (15, 17, 40, 42, 619, 631, 73, 86, 74, 80, 18, 1, 26):
                check((deg, arm, support), not geometry.shared(pose(arm, output), pose(support)))
    check(("knob wheel engagement", maximum), maximum < 100)
    # A symmetric stroke about the illustrated datum would jam the arms
    # against the bare sensor forks before the crossbar reached the floor.
    too_low = geometry.rotation(-25, "x", (0, -80, 160))
    for arm, support in ((633, 40), (636, 15)):
        check("lower limit", geometry.shared(pose(arm, too_low), pose(support)))
    print(f"Fork travel 0–90 degrees, maximum sampled gear contact {maximum} LDU³")


if __name__ == "__main__":
    base, floor = chassis()
    attachments(base, floor)
    fork_sweep(floor)
    target()
    leads()
    if "--meshes" in sys.argv:
        meshes()
