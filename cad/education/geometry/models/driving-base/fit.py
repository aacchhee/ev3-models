"""Recheck the parked Educator and each alternative directly from the tagged LDraw sources.

Uses nominal dimensions from the pinned LDraw parts in LDU (0.4 mm). Recover
the assembly frame first, except when checking the common floor. This checks
selected contacts, linkage geometry and the drawn leads, not material flex. With
--meshes it also passes plugs, leads and modules through every supported build.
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


def studio():
    """Read every part and lead once. Part IDs and lead names are unique across the modules."""
    root = HERE.parents[4]
    for path in ("tools/routine-check", "tools", "cad/variants", "cad"):
        if str(root / path) not in sys.path:
            sys.path.insert(0, str(root / path))
    import step_plan
    from connections import reference

    parts, routes, plans, frames = {}, {}, {}, {}
    names = [""]
    for folder in names:
        plan, rows, steps = step_plan.load(HERE / folder)
        if not folder:
            names += plan["options"]
        plans[folder], frames[folder] = plan, steps
        routes.update(plan.get("routes", {}))
        parts.update((key, reference(row.split())) for key, row in rows.items())
    return parts, routes, plans, frames


def leads(parts, routes):
    """Seat both plugs, then check length, bending, folds and the rolling surfaces."""
    import numpy as np
    import leads as flat
    from flat_cable import unit

    shapes = {}
    for name, route in routes.items():
        centres, rings, plugs = shapes[name] = flat.geometry(route, parts)
        run = flat.length(centres)
        check((name, "length", run), route["mm"] - run > 5)
        steps = np.diff(centres, axis=0)
        size = np.linalg.norm(steps, axis=1)
        tangent = steps/size[:, None]
        curve = np.diff(tangent, axis=0)/((size[1:] + size[:-1])/2)[:, None]
        width = unit(rings[1:-1, 4] - rings[1:-1, 13])
        bend = 1/np.linalg.norm(curve, axis=1).max()
        edge = 1/abs((curve*width).sum(1)).max()
        check((name, "bend", bend), bend > 12)
        # A flat lead turns easily across its thin side only.
        check((name, "edgewise bend", edge), edge > 45)
        # Compare each cut with the one before it, carried along without turning.
        across = unit(rings[:, 4] - rings[:, 13])
        last = across[:-1] - (across[:-1]*tangent).sum(1)[:, None]*tangent
        turn = abs(np.arctan2((np.cross(last, across[1:])*tangent).sum(1), (last*across[1:]).sum(1)))
        check((name, "twist"), (turn/size).max() < 1/100)
        check((name, "fold"), ((np.diff(rings, axis=0)*tangent[:, None]).sum(-1) > .5).all())
        x, y, z = np.array(level(rings.reshape(-1, 3).T))
        check((name, "tyre"), ((abs(abs(x)-150) > 35) | (np.hypot(y, z) > 72)).all())
        check((name, "ball"), (np.sqrt(x*x + (y-40)**2 + (z+260)**2) > 26).all())
        # The robot lies on its back while the ultrasonic lead goes underneath.
        check((name, "ground"), rings[..., 1].max() < 62)
        print(f"{name} lead {run:.0f} mm of {route['mm']} mm, tightest bend {.4*bend:.1f} mm")
    return shapes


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


def selections():
    """The 52 supported builds: any sensors with one colour position, or the lift with or without the gyro."""
    from itertools import product
    sensors = [[colour, *(name for name, used in zip(("touch", "gyro", "ultrasonic"), chosen) if used)]
               for colour in ("", "color-down", "color-front")
               for chosen in product((0, 1), repeat=3)]
    builds = [[name for name in names if name] for names in sensors] + [["medium"], ["medium", "gyro"]]
    # The cuboid stands apart from the robot, so it doubles the choice without a new contact.
    return builds, 2*len(builds)


def scene(*meshes):
    """Return a function that gives the smallest distance from some points to these meshes.

    Points more than 12 mm outside the surrounding box are not measured. When that leaves
    none, the distance to the box is a safe lower bound.
    """
    import numpy as np
    import open3d as o3d
    found = o3d.t.geometry.RaycastingScene()
    points = np.concatenate([mesh.reshape(-1, 3) for mesh in meshes]).astype(np.float32)
    found.add_triangles(points, np.arange(len(points), dtype=np.uint32).reshape(-1, 3))
    low, high = points.min(0), points.max(0)

    def gap(at):
        at = np.asarray(at, np.float32).reshape(-1, 3)
        away = np.linalg.norm(np.maximum(0, np.maximum(low - at, at - high)), axis=1)
        near = at[away < 30]
        if not len(near):
            return float(away.min())
        return float(found.compute_distance(near).numpy().min())
    return gap


def spread(triangles, step=2.):
    """Points on every face, no further apart than the step."""
    import numpy as np
    found = []
    for a, b, c in triangles:
        n = max(1, int(np.ceil(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/step)))
        u, v = np.meshgrid(*[np.linspace(0, 1, n+1)]*2)
        inside = u + v < 1.0001
        found.append(a + u[inside][:, None]*(b-a) + v[inside][:, None]*(c-a))
    return np.unique(np.concatenate(found).round(2), axis=0)


def cable_paths(parts, routes, plans, frames, shapes):
    """Test seated leads, plug approaches and sliding modules in every supported build."""
    import numpy as np
    import leads as flat
    from connections import placed
    from flat_cable import surface
    lib = flat.lib

    def body(ids):
        return [placed(lib.triangles(parts[i][0]), parts[i][1]) for i in ids]
    own = {name: [i for step in plan["steps"] for i in step["refs"]] for name, plan in plans.items()}
    used = {folder: {r for frame in frames[folder] for r in frame.step.get("routes", [])
                     if not routes[r].get("loose")} for folder in plans}
    loose = {folder: {r for r in plan.get("routes", {}) if routes[r].get("loose")} for folder, plan in plans.items()}
    solid = {folder: scene(*body(ids)) for folder, ids in own.items()}
    ribbon, tied, skin = {}, {}, {}
    for name, (centres, rings, plugs) in shapes.items():
        broad = [rings[:, [a]]*(1-f) + rings[:, [b]]*f for a, b in ((8, 9), (17, 0)) for f in (.25, .5, .75)]
        ribbon[name] = np.concatenate([rings, *broad], axis=1)
        tied[name] = scene(surface(rings), *flat.shells(plugs))
        ends = np.concatenate([m.reshape(-1, 3) for m in flat.shells(plugs)])
        skin[name] = np.concatenate([ribbon[name][::4].reshape(-1, 3), np.unique(ends, axis=0)])

    # 1. Every seated lead against every part and lead that can share the robot.
    builds, total = selections()
    check("supported builds", total == 52)
    gaps = {}
    for build in builds:
        fitted = ["", *build]
        present = sorted(r for folder in fitted for r in used[folder])
        for i, name in enumerate(present):
            for folder in fitted:
                if (name, folder) not in gaps:
                    # Contact is expected where the ribbon enters its two plugs.
                    gaps[name, folder] = solid[folder](ribbon[name][12:-12])
                    check((name, folder or "chassis", gaps[name, folder]), gaps[name, folder] > 4)
            for other in present[:i]:
                if (name, other) not in gaps:
                    gaps[name, other] = tied[other](skin[name])
                    check((name, other, gaps[name, other]), gaps[name, other] > 2.5)
    print(f"{total} builds, {len(gaps)} seated pairs, closest lead {.4*min(gaps.values()):.1f} mm")

    def partners(folder):
        """Modules that some supported build combines with this one, with the chassis first."""
        return ["", *(name for name in plans if name and name != folder
                      and any({name, folder} - {""} <= set(build) for build in builds))]

    # Leads with a spare end, at the steps that show them with their module in place.
    for folder in plans:
        for frame in frames[folder]:
            step = frame.step
            for name in step.get("routes", []):
                if not routes[name].get("loose") or routes[name].get("moved"):
                    continue
                spaces = [scene(*body(frame.assembled))] if frame.assembled else []
                if "only" not in step:
                    spaces += [solid[""], *(tied[r] for other in partners(folder) for r in used[other])]
                gap = min(space(ribbon[name][12:-12]) for space in spaces)
                check((step["id"], name, gap), gap > 4)

    # 2. Straight entry of the real plug at each step that connects one, with 8 mm of straight
    # cable behind it, and a line to the catch. Every compatible module and lead is in place,
    # except that the captions take off the gyro mast before inputs 2 and 3 are used.
    stub = [(x, y, z) for x in range(-8, 9, 4) for y in (-3, 0, 3) for z in range(14, 35, 4)]
    plug = np.concatenate([spread(lib.triangles(flat.PLUG)), stub])
    catch = np.array([(x, y, 15) for x in (-3, 0, 3) for y in range(20, 61, 2)], float)
    tight = []
    for folder, plan in plans.items():
        for frame in frames[folder]:
            step = frame.step
            for end in plan.get("illustrations", {}).get(step["id"], {}).get("plugs", []):
                name, = step["routes"]
                route = routes[name]
                key, port = (route["device"], None) if end == "device" else (flat.BRICK, route["port"])
                seat = flat.seated(*parts[key], port)
                others = [] if "only" in step else partners(folder)
                if port in ("2", "3"):
                    others = [other for other in others if other != "gyro"]
                near = [i for i in frame.assembled if i not in own[""]] if folder else []
                home = [i for i in own[""] if "only" not in step]
                spaces = [scene(*body(i for i in near + home if i != key))]
                spaces += [solid[other] for other in others if other]
                spaces += [tied[r] for other in others for r in used[other] if r != name]
                entry = np.concatenate([placed(plug, seat) + d*seat[:3, 2] for d in range(0, 35, 3)])
                gap = min(space(entry) for space in spaces)
                room = min(space(placed(catch, seat)) for space in spaces)
                check((step["id"], end, "plug entry", gap), gap > 2.5)
                check((step["id"], end, "catch", room), room > 4)
                tight.append((gap, step["id"], end))
    print(f"{len(tight)} straight plug entries, closest {.4*min(tight)[0]:.1f} mm at {' '.join(min(tight)[1:])}")

    # 3. Slide each module on, past every lead that may already be connected. The two side
    # sensors carry their own lead with them.
    passed = []
    for folder in plans:
        joining = next((f.step for f in frames[folder] if f.step.get("join") and "only" not in f.step), None)
        if not folder or folder == "cuboid":
            continue
        (ids, offset), = joining["pull"]
        module = scene(*body(ids))
        count = int(np.ceil(np.linalg.norm(offset)/6))
        shifts = [np.multiply(offset, k/count) for k in range(count+1)]
        waiting = ["gyro-loose"] if folder == "gyro" else []
        for name in waiting + [r for other in partners(folder) for r in used[other]]:
            passed.append((module(np.concatenate([skin[name] - v for v in shifts])), folder, name))
        for name in joining.get("routes", []):
            if name in waiting or folder == "medium":
                continue
            travel = np.concatenate([skin[name] + v for v in shifts])
            for other in partners(folder):
                for space in (solid[other], *(tied[r] for r in used[other])):
                    passed.append((space(travel), name, other or "chassis"))
    check(("sliding module", min(passed)), min(passed)[0] > 4)
    print(f"{len(passed)} sliding modules and leads, closest {.4*min(passed)[0]:.1f} mm "
          f"for {' and '.join(min(passed)[1:])}")

    # 4. Pass the real spare plug of the lift lead under the EV3 and turn it behind the left brace,
    # with its catch up. Then compare the drawn lead before and after the lift is pushed on.
    way = [((0, -85, z), 0) for z in range(110, -79, -6)]
    way += [((0, -85, -78), angle) for angle in range(6, 91, 6)]
    way += [((x, -85, -78), 90) for x in range(-6, -187, -6)]
    shell = spread(lib.triangles(flat.PLUG), 3)
    poses = []
    for at, angle in way:
        # Local -Z leads and +Y is the catch.
        travel, up = np.array([-sin(radians(angle)), 0, -cos(radians(angle))]), np.array([0, -1, 0])
        poses.append(shell @ np.array([np.cross(up, -travel), up, -travel]) + at)
    poses = np.array(world(np.concatenate(poses).T)).T
    spaces = [space for other in ("", "gyro") for space in (solid[other], *(tied[r] for r in used[other]))]
    threaded = [min(space(points) for space in spaces) for points in (poses, skin["feed"], skin["held"])]
    check(("lift lead under the EV3", threaded), min(threaded) > 4)
    print(f"Spare lift plug clears the chassis by {.4*threaded[0]:.1f} mm")

    # 5. Swing the fork from its lowest to its highest position.
    fork = scene(*body(range(633, 640)))
    reach = 1e9
    for name in ("A", "B", "C", "gyro"):
        x, y, z = level(skin[name].T)
        for angle in range(0, 91, 5):
            c, s = cos(radians(angle)), sin(radians(angle))
            turned = world((x, (y+80)*c + (z-160)*s - 80, (z-160)*c - (y+80)*s + 160))
            reach = min(reach, fork(np.array(turned).T))
    check(("fork and leads", reach), reach > 20)
    print(f"Fork stays {.4*reach:.0f} mm from the leads")


def battery_change(parts, routes, plans, frames):
    """Take the base apart in the order of the battery section, with every other module still in place.

    Each unit slides out on the drawn line. Only the parts it was pressed onto may touch it.
    """
    import numpy as np
    import leads as flat
    import vox
    from connections import placed
    from flat_cable import surface
    vox.g.setup(HERE.parents[4] / "ldraw/used-parts.zip")
    steps = json.loads((HERE / "batteries.json").read_text(encoding="utf8"))["steps"]
    lib = flat.lib
    shape = {i: (name[:-4], m) for i, (name, m) in parts.items()}
    bounds = {i: np.array(vox.aabb(*shape[i])) for i in shape}
    held = {f"{step['id']} {name}": route for step in steps
            for name, route in flat.battery_leads(step, routes).items()}
    shapes = leads(parts, held)

    fitted = set(frames[""][-1].assembled)
    others = [i for name, plan in plans.items() if name not in ("", "gyro", "cuboid")
              for step in plan["steps"] for i in step["refs"]]
    moves, closest, unplugged = 0, [], []
    for step in steps:
        for unit, offset in step.get("off", []):
            if step.get("show"):
                continue
            fitted -= set(unit)
            offset = np.array(offset, float)
            count = int(np.ceil(np.linalg.norm(offset)/2))
            module = unit[0] not in frames[""][-1].assembled
            for a in unit:
                way = [np.minimum(bounds[a][0], bounds[a][0]+offset), np.maximum(bounds[a][1], bounds[a][1]+offset)]
                for b in [*fitted, *others]:
                    if not vox.near(way, bounds[b], pad=-.01):
                        continue
                    seat = vox.count(*shape[a], *shape[b])[0]
                    for k in range(1, count+1):
                        shift = offset*k/count
                        if vox.near(bounds[a]+shift, bounds[b]):
                            extra = vox.count(shape[a][0], vox.shiftm(shape[a][1], shift), *shape[b])[0] - seat
                            check((step["id"], a, b, "way out", extra), extra <= 72)
            body = scene(*[placed(lib.triangles(parts[i][0]), parts[i][1]) for i in unit])
            for name in ("B", "C"):
                if flat.BRICK in unit:
                    continue
                _, rings, plugs = shapes[f"{step['id']} {name}"]
                skin = np.concatenate([rings.reshape(-1, 3), *[m.reshape(-1, 3) for m in flat.shells(plugs)]])
                gap = min(body(skin - offset*k/count) for k in range(count+1))
                check((step["id"], name, "lead", gap), gap > (2.5 if module else 4))
                closest.append((gap, step["id"], name))
            moves += 1
        # The leads still have room beside everything that stays on the base.
        still = scene(*[placed(lib.triangles(parts[i][0]), parts[i][1]) for i in fitted if i != flat.BRICK])
        for name in flat.battery_leads(step, routes):
            gap = still(shapes[f"{step['id']} {name}"][1][12:-12])
            check((step["id"], name, "lead on the base", gap), gap > 4)
            closest.append((gap, step["id"], name))
        for port in step.get("unplug", []):
            # Each plug slides straight out, past the other modules and the leads next to it.
            pulled = flat.unplugged(port, parts[flat.BRICK])["out"]
            seat = flat.seated(*parts[flat.BRICK], port)
            plug = np.concatenate([placed(lib.triangles(flat.PLUG), seat).reshape(-1, 3) + d*seat[:3, 2]
                                   for d in range(0, pulled+1, 3)])
            rest = scene(*[placed(lib.triangles(parts[i][0]), parts[i][1])
                           for i in [*fitted, *others] if i != flat.BRICK])
            near = [scene(surface(rings), *flat.shells(plugs)) for rings, plugs in
                    [shapes[f"{step['id']} {name}"][1:] for name in ("B", "C")]
                    + [flat.geometry(route, parts)[1:] for route in routes.values()
                       if not route.get("loose") and route["port"] not in ("2", "B", "C", port)]]
            gap = min(space(plug) for space in [rest, *near])
            check((step["id"], port, "plug on its way out", gap), gap > 2.5)
            unplugged.append((gap, port))
    print(f"{len(unplugged)} plugs come out straight, closest {.4*min(unplugged)[0]:.1f} mm at {min(unplugged)[1]}")
    print(f"{moves} units come off in a straight line, closest lead {.4*min(closest)[0]:.1f} mm "
          f"at {' '.join(min(closest)[1:])}")


def meshes():
    """Test cross alignment, the sensor faces and the fork travel on the pinned LDraw meshes."""
    import numpy as np
    import step_plan
    import audit_geometry as geometry
    from connections import placed, reference
    from pull import joints
    from socket_marks import cross_arm

    geometry.setup(HERE.parents[4] / "ldraw/used-parts.zip")
    lib = geometry.lib
    parts, drive = {}, {}
    base, _, _ = step_plan.load(HERE)
    for folder in [""] + base["options"]:
        _, rows, _ = step_plan.load(HERE / folder)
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
    parts, routes, plans, frames = studio()
    shapes = leads(parts, routes)
    if "--meshes" in sys.argv:
        cable_paths(parts, routes, plans, frames, shapes)
        battery_change(parts, routes, plans, frames)
        meshes()
