"""Check H25 against the exported LDraw file and the local pinned parts archive."""
from functools import cache
import json
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from home_steps import Vec, X, Y, Z, U, turn
from plates import prepare
from seats import Model, close, distance, match, parallel

model = Model(HERE / "model.ldr")
one, parts = model.one, model.parts


def require(label, ok):
    if not ok:
        raise ValueError(label)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def meshes():
    # Expand the actual face vertices. Extremes along a direction also bound
    # every interior point of each triangle or quadrilateral.
    ids = {"60483", "32123a", "4519", "95648", "41669", "64392", "64682", "57519", "32348", "32054",
           "32009", "55013", "6587", "10928", "3649", "6589", "41239", "32525"}
    prepare.BUILD.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=prepare.BUILD) as tmp:
        prepare.geometry(ids, prefix=Path(tmp).name + "/")
        data = json.loads((Path(tmp) / "cad.json").read_text(encoding="utf8"))

    @cache
    def vertices(name):
        result = set()
        for line in data[name]:
            row = line.split()
            if row[0] == "1":
                offset = Vec(*map(float, row[2:5]))
                a, b, c = (Vec(*map(float, row[i:14:3])) for i in range(5, 8))
                for x, y, z in vertices(row[-1].lower().replace(chr(92), "/")):
                    result.add(offset + x*a + y*b + z*c)
            else:
                for i in range(2, len(row), 3):
                    result.add(Vec(*map(float, row[i:i+3])))
        return result

    return {key: [v*.05 for v in vertices(key + ".dat")] for key in ids}


local = meshes()


def world(part):
    return [part.at(*v) for v in local[part.pid]]


def motors():
    plan = json.loads((HERE / "plan.json").read_text(encoding="utf8"))
    indices = {key: n for n, step in enumerate(plan["steps"], 1) for key in step["refs"]}
    require("two complete large motors", len(parts("99550c01")) == len(parts("99617c01")) == 2)
    for case, rotor, stage in ((26, 27, 5), (125, 126, 15)):
        shell, hub = one("99550c01", stage), one("99617c01", stage)
        close("rotor centre", shell.p, hub.p)
        parallel("rotor axis", shell.x, hub.x)
        require("hub already installed", indices[case] == indices[rotor])
    print("Two large motors, each with a coaxial captive rotor in the same step")


def rotation():
    match("load shafts", [p.p for p in parts(6587)],
          [Vec(x, -1.91, -16) for x in (-12, -5)])
    for wheel in parts(57519):
        shaft, = [r for r in parts(6587) if abs(r.p.x-wheel.p.x) < .01]
        parallel("load", wheel.p-shaft.p, shaft.x)
        require("stud up", shaft.x == U)
    floor = [max(v.y for v in world(r)) for r in
             parts(6587) + parts(57519) + parts(32054, 3, 10)]
    require("eight skids and two loads", max(floor) < .001 and
            sum(abs(y) < .001 for y in floor) == 10)
    pointer, switch = one(41669), one(95648)
    drive, ring = one(32270, 5), one(32498)
    close("base pitch", drive.p-ring.p, 3*Z)
    close("12T half tooth", drive.x, turn(Z, X, 15))
    close("36T at index", ring.x, X)
    close("pointer angle", pointer.x, ring.x)
    close("pointer at switch height", pointer.p, switch.p+4*X)
    match("bushes above pointer", [p.p for p in parts(3713, 7)], [pointer.p+U, pointer.p+2*U])
    close("stop shaft", one(55013).y, ring.x)
    close("motor C", one("99617c01", 5).y, drive.x)
    close("shaft C", one(3706, 5).y, drive.x)
    parallel("pointer axis", pointer.p-ring.p, Y)
    support, shaft = one(32009, 7), one(55013)
    close("second hole of the stopped shaft support", support.at(z=-7), shaft.p+3.5*Y)
    close("key in the rotating carrier", one(32013, 13).x, shaft.y)
    # The end cross would lock the swivel. Compare the actual surface radii
    # of the round port and rotating shaft, excluding the recessed stop head.
    bore = min(hypot(v.x, v.z) for v in world(support))
    radius = max(hypot(v.x, v.z) for v in world(shaft) if v.y < -.15)
    require("free round bearing", bore >= .2999 and .295 < radius <= .3001)
    close("motor peg below the bent arm", support.at(x=3), one(48989, 5).at(y=1) + Y)
    close("switch pin", support.at(z=-4), parts(6558, 6)[1].p+Y)
    close("switch axle", support.at(z=-3), one(3706, 6).p+2.5*Y)
    # The at-rest button mesh is uncompressed. Check the side from which
    # the pointer approaches, then bound clearance once away from the index.
    normal = turn(X, Z, 37)
    last = None
    for angle in range(31):
        blade = [v.x*turn(X,Z,angle) + v.y*Y + v.z*turn(Z,-X,angle)
                 for v in world(pointer)]
        gap = min(dot(v, normal) for v in blade) - max(dot(v, normal) for v in world(switch))
        if angle == 30:
            require("withdrawn pointer clearance", gap > .45)
        if last is not None:
            require("pointer moves away from switch", gap > last-.001)
        last = gap
    print(f"Feet and loads level, nominal pivot radius {20*bore:.2f} LDU, "
          f"pointer clearance at 30° at least {20*gap:.2f} LDU")


def directions():
    """Follow the sign of each large motor through its gears to the arm."""
    # At positive speed the hub turns about minus the housing's x axis. This is
    # the sense that drives the Robot Educator forwards at positive speed.
    def drive(motor, pinion, gear, ratio):
        axis = -one("99550c01", motor).x
        arm = gear.p-pinion.p
        close("external gear pair", arm.unit()*3, arm-dot(arm, axis)*axis)
        return -ratio*axis

    ring, lower = one(32498), one(3737, 20)
    wrist = one(99455).p
    base = drive(5, one(32270, 5), ring, 12/36)
    lift = drive(15, one(3737, 15), lower, 8/40)
    # rotation() withdraws the pointer by turning X towards Z, that is about -Y.
    close("C leaves the switch at negative speed", -base.unit(), U)
    require("and swings the arm away from the EV3",
            dot(-base.cross(wrist-ring.p), wrist-one("99141c01").p) > 0)
    require("B lowers the arm at positive speed", lift.cross(wrist-lower.p).y > 0)
    print("Large motor signs: C- leaves the switch and the EV3, C+ returns. B+ lowers, B- lifts")


def platform():
    # PDF pp.40–42. The fourth holes of 84 on the right and 79 on the
    # left take the two pairs of pins immediately beside the centre joint.
    require("44 black friction pins", len(parts(2780)) == 44)
    for side in (-1, 1):
        beam, = [p for p in parts(32525, 11) if p.p.x*side > 0]
        pins = [p for p in parts(2780, 11, 12) if abs(p.p.x-side*1.5) < .01 and abs(p.p.z) == 2]
        match("two fourth-hole platform pins", [p.p for p in pins],
              [beam.at(z=2*j)+.5*side*X for j in (-1, 1)])
        arms = [p for p in parts(6629, 12) if p.p.x*side > 0]
        match("platform bent arms", [p.p + .5*side*X for p in pins], [a.at(z=1) for a in arms])
        for pin in pins:
            parallel("platform pin orientation", pin.x, beam.y)
    print("Both pairs of fourth-hole platform pins bridge the grey and black beams")


def shoulder():
    hub, lower = one(3737, 15), one(3737, 20)
    upper = lower.p + 3*U
    close("lift pitch", lower.p-hub.p, 3*U)
    close("lift hub key", one("99617c01", 15).y, hub.y)
    close("lift half tooth", hub.y, turn(Y, Z, 22.5))
    match("wrist", [r.p for r in parts(32556, 26)], [p-21*Z for p in (lower.p, upper)])
    match("outer rails", [p.at(z=6) for p in parts(41239) if abs(p.p.x) > 1.9],
          [p+2*s*X for p in (lower.p, upper) for s in (-1, 1)])
    match("inner rails", [p.at(z=-6 if p.pid == '41239' else -5)
                           for p in parts(41239)+parts(32525) if abs(p.p.x) < 1.1 and p.stage >= 19],
          [p-21*Z+s*X for p in (lower.p, upper) for s in (-1, 1)])
    keyed = one("99550c01", 15)
    for shaft in parts(44294, 15) + parts(4519, 15):
        parallel("rear cross axle keys", shaft.y, keyed.y)
    for pin in parts(43093, 16, 17, 28):
        parallel("lift side key", pin.y, keyed.y)
    sensor = one(95650)
    tab = one(32009, 19)
    close("colour sensor orientation", sensor.z, Z)
    close("white tab below the lenses", tab.x, U)
    require("white target", tab.colour == 15)
    margin = float("inf")
    for angle in range(-10, 11):
        # The upper and lower arms are parallel and pivot three pitches
        # apart. In the lower arm frame the sensor stays facing the tab.
        near = sensor.at(z=-3.5).z + 3*sin(radians(angle))
        margin = min(margin, near - max(v.z for v in world(tab)))
    require("colour sensor to tab", margin > .5)
    print(f"Sensor-to-tab axial gap at least {20*margin:.2f} LDU over ±10°. "
          "Verify reflected light on the bench.")
    stops, pins, screws, blocks, gaps = [], [], [], [], []
    for s in (-1, 1):
        def side(pid, *steps):
            part, = [p for p in parts(pid, *steps) if s*p.p.x > 0]
            return part

        bracket, cheek = side(32271, 16), side(32271, 17, 28)
        elbow, stay = side(32140, 17, 28), side(40490, 16)
        close("shoulder", cheek.p, upper+3*s*X)
        close("lower", cheek.at(z=3), lower.p+3*s*X)
        close("motor bearing", cheek.at(z=6), hub.p+3*s*X)
        close("brace", stay.at(z=4), hub.p+2*s*X)
        for j in (0, 1):
            p = elbow.at(x=j, z=3)
            close("short elbow", p+s*X, cheek.at(z=5-j))
            pins.append(p+.5*s*X)
            p = stay.at(z=3-j)
            close("angled joint", p+s*X, cheek.at(x=.8*(1+j), z=6+.6*(1+j)))
            (pins if j == 0 else blocks).append(p+.5*s*X)
            stops.append(bracket.at(x=.8*j, z=6+.6*j))
        pinion, gear = side(10928), side(3649)
        close("8T centre", pinion.p, hub.at(x=4*s))
        close("40T centre", gear.p, lower.at(x=4*s))
        close("pinion key", pinion.x, hub.y)
        parallel("wheel key", gear.x, lower.y)
        carrier, panel = side(42003, 16), one(64392 if s > 0 else 64682)
        close("panel face", panel.y, -carrier.z)
        for j in (0, 1):
            p = carrier.at(y=j)
            close("panel socket", panel.at(z=2+j), p-panel.y)
            screws.append(p-.5*panel.y)
        skin = world(panel)
        # A lift about X cannot widen the rails along X.
        edge = min(s*v.x for v in skin)
        for rail in parts(41239)+parts(32525):
            if rail.stage >= 19:
                require("rail plane", max(s*v.x for v in world(rail)) <= edge+.00001)
        for gear_part, angle in ((pinion, 92), (gear, 24)):
            n = turn(Y, -Z, angle)
            radius = max(hypot(v.x, v.y) for v in local[gear_part.pid])
            gaps.append(min(dot(v-gear_part.p, n) for v in skin)-radius)

    require("gear cylinders", min(gaps) > .24)
    match("yoke", [p.p for p in parts(32054, 18)], stops)
    match("cheek pins", [p.p for p in parts(2780, 17, 28)], pins)
    match("cheek axle pins", [p.p for p in parts(43093, 17, 28)], blocks)
    match("panel pins", [p.p for p in parts(2780, 29)], screws)
    for p in parts(2780, 29):
        parallel("panel pin direction", p.x, one(64392).y)
    print(f"Yoke, cheeks, rails and panels seated, gear cylinders clear by {min(gaps)*20:.2f} LDU")


def reflector():
    """Check the two lens centrelines in the lower link frame, in hole pitches."""
    tab, sensor = one(32009, 19), one(95650)
    base = tab.at(x=4)
    top = base+U
    axles = parts(4519, 30)
    sides, rings = parts(60483, 30), parts("32123a", 30)
    match("target axle centres", [p.p for p in axles], [base, top])
    match("keyed target sides", [p.p for p in sides], [base-X, base+X])
    match("upper round holes", [p.at(z=1) for p in sides], [top-X, top+X])
    match("captured yellow pair", [p.p for p in rings], [top-.25*X, top+.25*X])
    for shaft in axles:
        parallel("target axle", shaft.x, tab.y)
        parallel("target key", shaft.y, tab.x)
        require("ends flush within 1 LDU", 1.45 < max(v.x for v in world(shaft)) <= 1.5
                and -1.5 <= min(v.x for v in world(shaft)) < -1.45)
    for side in sides:
        parallel("target side bore", side.y, X)
        close("target side up", side.z, U)
    for ring in rings:
        parallel("reflector axle", ring.z, X)
        require("yellow", ring.colour == 14)
    # Both half bushes key onto the upper shaft and fill the gap between
    # the two black sides. The lower shaft keys into both sides and the tab.
    ends = [(min(v.x for v in world(p)), max(v.x for v in world(p)))
            for p in sorted(sides+rings, key=lambda p: p.p.x)]
    require("no side play in target stack", all(abs(a[1]-b[0]) < .001
                                                for a, b in zip(ends, ends[1:])))
    require("bush above tab", min(v.y for v in world(tab))
            - max(v.y for ring in rings for v in world(ring)) > .095)

    # The 95650 housing origin is its mounting hole. Read the actual LED
    # and phototransistor centres from the pinned LDraw assembly.
    from zipfile import ZipFile
    with ZipFile(prepare.source("ldraw-library.zip")) as archive:
        rows = archive.read("ldraw/parts/95650.dat").decode("utf8").splitlines()
    lenses = {row[-1]: sensor.at(*(float(x)/20 for x in row[2:5]))
              for line in rows if line.startswith("1 ") and
              (row := line.split())[-1] in ("11013.dat", "99396.dat")}
    require("both optical components", len(lenses) == 2)
    # Look along -Z at the joined outer rims. A disk inscribed in the
    # 16-sided flanges bounds the silhouette even as the top axle turns.
    for ring in rings:
        rim = [v-top for v in world(ring) if abs(v.x) < .001
               and hypot(v.y-top.y, v.z-top.z) > .449]
        angles = sorted({round(atan2(v.y, v.z) % (2*pi), 4) for v in rim})
        require("full contact rim", len(angles) >= 16 and
                max(b-a for a, b in zip(angles, angles[1:]+[angles[0]+2*pi])) < .394)
    radius = .449*cos(.394/2)
    rail_y = min(v.y for p in parts(41239) if abs(p.p.y-sensor.p.y) < .001 for v in world(p))
    target = [v for p in sides+rings+axles for v in world(p)]
    require("target clear of upper rails", rail_y-max(v.y for v in target) > .095)
    gaps, overlap = [], []
    for angle in range(-10, 11):
        # The pivots stay three pitches apart as the two links rotate
        # together. Only the relative translation changes in this frame.
        dy = 3*(1-cos(radians(angle)))
        dz = 3*sin(radians(angle))
        gaps.append(sensor.at(z=-3.5).z+dz-max(v.z for v in target))
        for lens in lenses.values():
            require("lens centred between sides", abs(lens.x-top.x) < .001)
            overlap.append(radius-abs(lens.y+dy-top.y))
    require("yellow target under both optical axes", min(overlap) > .05)
    require("sensor stays clear of target", min(gaps) > .5)
    print(f"Target at ±10°: minimum sampled optical margin {20*min(overlap):.2f} LDU, "
          f"face clearance {20*min(gaps):.2f} LDU. Measure reflected light on the real arm.")


def gripper():
    bevel, pinion = one(6589), one(32270, 23)
    jaw = pinion.p+Y
    close("bevel shaft", bevel.p, jaw+.85*Z)
    close("bevel phase", bevel.x, turn(X, Y, 45))
    parallel("pinion phase", pinion.x, Z)
    seat = one(99773, 22).at(y=-.25)
    close("triangle seat", max(v.z for v in world(bevel))*Z, seat.z*Z)
    close("bevel key", bevel.x, next(p for p in parts(32073, 22) if distance(p.p, jaw) < .01).y)
    fixed = {}
    pivot_pins = []
    for s in (-1, 1):
        fixed[s] = jaw+2*s*X+U
        for j in (-1, 1):
            finger, = [p for p in parts(32348) if s*p.p.x > 0 and j*(p.p.z-jaw.z) > 0]
            close("finger hinge", finger.p, fixed[s]+2*j*Z)
            shaft, = [p for p in parts(32073, 24) if distance(p.p, fixed[s]) < .01]
            close("finger key", shaft.y, finger.z)
            gear, = [p for p in parts("3648b") if j*(p.p.z-jaw.z) > 0]
            close("24T key", gear.x, bevel.x)
            crank = gear.at(.5*s, -.5*s)
            close("crank", crank, jaw+2*j*Z+s/sqrt(2)*X)
            pivot_pins.extend([crank+.5*j*Z, finger.at(z=1)+.5*j*Z])
            link, = [p for p in parts(32523, 25) if s*p.p.x > 0 and j*(p.p.z-jaw.z) > 0]
            close("crank end", link.at(z=-1), crank+j*Z)
            close("finger end", link.at(z=1), finger.at(z=1)+j*Z)
    match("crank pins", [p.p for p in parts(3673, 25)], pivot_pins)
    # Opposite crank holes orbit the same shaft. At each angle solve the
    # intersections of a 2-pitch connecting rod and 1-pitch finger lever.
    outline = {(v.x, v.z) for v in local["32348"]}

    def fingers(angle):
        """Lever direction, inner edge and tip on each side."""
        levers, edges, tips = {}, [], []
        for s in (-1, 1):
            crank = jaw+s/sqrt(2)*turn(X, Y, angle)
            d = fixed[s]-crank
            r = hypot(*d)
            u = (3-r*r)/(2*r)
            require("link reach", abs(u) <= 1)
            t = levers[s] = u*d.unit() + s*sqrt(1-u*u)*Z.cross(d.unit())
            require("link closure", abs(distance(fixed[s]+t, crank)-2) < .00001)
            axis = s*Z.cross(t)
            edges.append(min(s*(fixed[s].x+x*axis.x+z*t.x) for x, z in outline))
            tips.append(fixed[s]+2.4*axis+4.8*t)
        return levers, sum(edges), tips[1].x-tips[0].x

    levers, _, opening = fingers(0)
    for finger in parts(32348):
        close("open tangent", finger.z, levers[1 if finger.p.x > 0 else -1])
    for angle in range(0, 71):
        gap = fingers(angle)[1]
        if gap <= 0:
            break
        margin = gap
    require("first overlap of projected fingers", angle == 67)
    # The open pose is the end of travel. Either sense of A closes the jaws alike.
    for angle in (10, 35):
        gap = fingers(angle)[2]
        require("jaws close from the open pose", gap < opening-.1)
        require("the same whichever way A turns", abs(gap-fingers(-angle)[2]) < .00001)
    print(f"Four links, open tip centres {opening:.3f} pitches apart, {gap:.3f} after 35° either way, "
          f"finger projections separate through 66° by {20*margin:.2f} LDU")


def leads():
    # Mouth centres of 54732b and 11035, in pitches. The gripper translates
    # with the parallel linkage. The sensor rotates with the upper beam.
    brick = one("99141c01")
    sockets = {
        "A": (brick.at(-2.85, .85, 6.95), 500),
        "B": (brick.at(-1.45, .85, 6.95), 350),
        "C": (brick.at(-.05, .85, 6.95), 250),
        "1": (brick.at(-2.85, .85, -6.95), 250),
        "3": (brick.at(.95, .85, -6.95), 350),
    }
    ends = {
        "A": one(99455).at(0, -.15, 9.05),
        "B": one("99550c01", 15).at(0, -3, -11.95),
        "C": one("99550c01", 5).at(0, -3, -11.95),
        "1": one(95648).at(0, -2.35, 1.45),
        "3": one(95650).at(0, -2.35, 1.45),
    }
    routes = json.loads((HERE / "plan.json").read_text(encoding="utf8"))["routes"]
    for key, (socket, budget) in sockets.items():
        route = routes[key]
        path = [Vec(*point)*.05 for point in route["points"]]
        close("device end " + key, path[0], ends[key])
        close("brick end " + key, path[-1], socket)
        length = 8*sum(distance(a, b) for a, b in zip(path, path[1:]))
        require("cable length " + key, length < budget == 10*route["cm"])
    pivot = one(3737, 20).p+3*U
    max_mm = dict.fromkeys(sockets, 0)
    for angle in range(-10, 11):
        y, z = turn(Y, Z, angle), turn(Z, U, angle)
        for key, p in ends.items():
            if key == "A":
                p += 21*(Z-z)
            if key == "3":
                x0, y0, z0 = p-pivot
                p = pivot+x0*X+y0*y+z0*z
            for yaw in range(-30, 31):
                q = p if key in ("C", "1") else (
                    p.x*turn(X, -Z, yaw)+p.y*Y+p.z*turn(Z, X, yaw))
                max_mm[key] = max(max_mm[key], 8*distance(q, sockets[key][0]))
    for key, length in max_mm.items():
        budget = sockets[key][1]
        require("lead " + key, length <= budget)
        print(f"{key} maximum direct distance {length:.1f} mm for {budget} mm")


if __name__ == "__main__":
    motors()
    rotation()
    directions()
    platform()
    shoulder()
    reflector()
    gripper()
    leads()
