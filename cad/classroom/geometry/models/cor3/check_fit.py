"""Offline COR3 seat, wiring, clearance and transmission checks in LDraw units.

Run from the repository root after tools/prepare_drawings.py. No device access.
"""
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
import sys

import numpy as np
import open3d as o3d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / 'cad' / name) for name in
                ('variants/simple-sugo-standard', 'variants', '')]
sys.path.append(str(ROOT / 'tools/routine-check'))

import count_guide
import draw
from assembly import basis, lib, placed, rotation
from connections import reference
from pull import joints, pull
from socket_marks import cross_arm
from step_plan import load

PLAN, LINES, FRAMES = load(HERE)
PARTS = {i: reference(line.split()) for i, line in LINES.items()}
# Ball in its cup and tyres on their rims. No pin or axle holds these.
SNAPPED = [(92, 102), (127, 128), (132, 133)]
TOOLS = ['collector', 'forks', 'hook']


def require(value, message):
    if not value:
        raise ValueError(message)


@cache
def mesh(key):
    name, transform = PARTS[key]
    return placed(lib.triangles(name), transform)


def centre(key):
    return PARTS[key][1][:3, 3]


def rows(keys):
    return [[PARTS[i][0][:-4], int(LINES[i].split()[1]),
             PARTS[i][1][:3, 3], PARTS[i][1][:3, :3]] for i in keys]


def check_frames():
    for frame in FRAMES:
        ids = frame.before.copy()
        moves = []
        for group, offset in frame.pull:
            if np.any(offset):
                moves.append((list(range(len(ids), len(ids) + len(group))), offset))
            ids.extend(group)
        if not moves:
            continue
        data = rows(ids)
        _, arrows = pull(lib, data, moves)
        shift = np.zeros((len(data), 3))
        for moved, offset in moves:
            shift[moved] = offset
        active = [(axis, pin[0]) for a, b, axis, pin, _ in joints(lib, data)
                  if np.linalg.norm(shift[a] - shift[b]) > .1]
        for a, b in arrows:
            require(any(np.linalg.norm(np.cross(np.asarray(a) - origin, axis)) < 1
                        for axis, origin in active), f"Spurious arrow at {frame.step['id']}")
    print(len(FRAMES), 'resolved steps with axial pulls and arrows checked')


def joints_and_stock(ids, name):
    counts = Counter(count_guide.norm(PARTS[i][0]) for i in ids)
    require(not count_guide.short(counts, [('45544', 1)]), f'Stock short for {name}')
    seats(ids)
    links = defaultdict(set)
    for i, j, *_ in joints(lib, rows(ids)):
        a, b = ids[i], ids[j]
        links[a].add(b)
        links[b].add(a)
    for i in ids:
        # The hook finger is deliberately free at one end.
        if lib.male(PARTS[i][0]) and i != 255:
            require(len(links[i]) > 1, (i, 'unseated pin or axle', links[i]))
    for i, j in SNAPPED:
        require(np.allclose(centre(i), centre(j)), 'Ball or tyre centre displaced')
        links[i].add(j)
        links[j].add(i)
    stack, seen = [1], set()
    while stack:
        i = stack.pop()
        if i not in seen:
            seen.add(i)
            stack.extend(links[i] - seen)
    require(set(ids) == seen, f'Loose parts in {name}: {set(ids) - seen}')
    firm(ids, name)
    require(links[29] == {25, 27, 28, 188} and links[36] == {34, 35}, 'Sensor seats')
    require(links[38] == {6, 39, 40, 41, 47}, 'Transverse drive tie')
    require(links[18] == {17, 19, 190}, 'Forward shaft, bevel or retainer')
    require(links[59] == {55, 58, 60, 70}, 'Stopped gear shaft')
    require(links[63] == {9, 14, 50, 55, 61, 62, 64, 66, 67, 195}, 'Tool shaft')
    print(name, len(ids), 'connected pieces within one core set, plus five leads')
    return links


def firm(ids, name):
    """Let only the two gear shafts, the mounted tool and the two rear sleeves turn."""
    tool = {i for i in ids if i > 200}
    turning = [{58, 59, 60}, {61, 62, 63, 64, 66, 67} | tool, {110, 112}, {111, 113}]
    for unit in moving_units(ids):
        require(unit in turning, f'Unit can move on its pins in {name}: {sorted(unit)}')


def moving_units(ids):
    """Find pieces that can still turn or slide together when every pin holds.

    A joint stops both ends of its overlap from moving sideways. A pin also stays put
    along its line and an axle in a cross hole cannot turn or slide. Friction in a round
    hole and contact between pieces do not count, so a unit on a single line of pins
    shows up here even when it looks firm.
    """
    data = rows(ids)
    limits, held = [], set()

    def limit(a, b, point, axis, turn=False):
        row = np.zeros(6 * len(ids))
        for n, sign in ((a, 1), (b, -1)):
            # Turns count per 100 LDU, which keeps them comparable with shifts.
            row[6 * n:6 * n + 6] = sign * (np.r_[0, 0, 0, axis] if turn
                                           else np.r_[axis, np.cross(point, axis) / 100])
        limits.append(row)

    for a, b, axis, (tip, end), hole in joints(lib, data):
        start, stop = sorted((np.asarray(p) - tip) @ axis for p in hole)
        near, far = max(start, 0), min(stop, np.linalg.norm(end - tip))
        cross = cross_arm(lib, data[b], (tip + near * axis, tip + far * axis))
        side = np.cross(axis, np.eye(3)[np.argmin(np.abs(axis))])
        side /= np.linalg.norm(side)
        for depth in (.9 * near + .1 * far, .1 * near + .9 * far):
            for direction in (side, np.cross(axis, side)):
                limit(a, b, tip + depth * axis, direction)
        pin = 'Pin' in lib.title(data[a][0] + '.dat')
        if cross or pin:
            limit(a, b, tip, axis)
        # A pin spinning by itself in round holes is no fault. Fix it in one of them.
        if cross or pin and a not in held:
            held.add(a)
            limit(a, b, tip, axis, turn=True)
    for i, j in SNAPPED:
        for direction in np.eye(3) if i in ids else ():
            for turn in (False, True):
                limit(ids.index(i), ids.index(j), np.zeros(3), direction, turn)
    system = np.array(limits)
    strain, modes = np.linalg.eigh(system.T @ system)
    free = modes[:, strain < 1e-9].T.reshape(-1, len(ids), 6)
    free = free - free[:, :1]  # Relative to the first beam of the frame.
    units = []
    for n, i in enumerate(ids):
        if np.abs(free[:, n]).max() < 1e-6:
            continue
        for m, unit in units:
            if np.abs(free[:, n] - free[:, m]).max() < 1e-6:
                unit.add(i)
                break
        else:
            units.append((n, {i}))
    return [unit for _, unit in units]


def seats(ids):
    """Every collar rests outside the holes and every pin or axle fills whole studs."""
    placed_rows = rows(ids)
    for i, j, axis, (tip, end), hole in joints(lib, placed_rows):
        start, stop = sorted((np.asarray(p) - tip) @ axis for p in hole)
        inside = min(stop, np.linalg.norm(end - tip)) - max(start, 0)
        whole = inside > 18 and abs(inside - 20 * round(inside / 20)) < 1.6
        # The gear shaft with a stop ends 1 mm inside the outer face of the red arm.
        short = 3 if (ids[i], ids[j]) == (59, 70) else 1.6
        require(whole or stop - start - inside < short, (ids[i], ids[j], 'Partly seated', inside))
        for collar in collars(PARTS[ids[i]][0]):
            require(not start + 1.5 < collar < stop - 1.5, (ids[i], ids[j], 'Collar inside a hole'))


@cache
def collars(part):
    """Centres of the collars of a pin, measured from its first end."""
    points = lib.triangles(part).reshape(-1, 3)
    wide = np.unique(points[np.linalg.norm(points[:, 1:], axis=1) > 6.95][:, 0])
    groups = np.split(wide, np.flatnonzero(np.diff(wide) > 8) + 1) if len(wide) else []
    return [(g[0] + g[-1]) / 2 - points[:, 0].min() for g in groups]


def wheels(links):
    for axle, motor, rim, bearing, stay in [(125, 47, 127, 153, 164), (130, 6, 132, 157, 173)]:
        require(links[axle] == {motor, axle + 1, rim, axle + 4, bearing}, 'Wheel shaft order')
        data = mesh(rim + 1).reshape(-1, 3)
        offset = np.abs(mesh(bearing)[..., 0]).min() - np.abs(data[:, 0]).max()
        require(offset >= 4.99, 'Tyre rubs bearing')
        require(np.isclose(np.linalg.norm(data[:, 1:], axis=1).max(), 70, atol=.5), 'Tyre size')
        frame = 84 if motor == 47 else 85
        # The complete swept cylinder bounds the tyre at every wheel angle.
        radius = np.linalg.norm(data[:, 1:], axis=1).max()
        stay_gap = -mesh(stay)[..., 1].max() - radius
        require(stay_gap >= 5, f'Upper stay {stay} within 2 mm of the tread: {stay_gap}')
        require(links[stay] == ({162, 166} if stay == 164 else {171, 175}), 'Brick stay pins')
        print('Minimum upper stay clearance over a full turn', round(stay_gap, 2), 'LDU')
        gap = -mesh(frame)[..., 2].max() - radius
        require(gap > 39, f'Rear frame {frame} too close to tread: {gap}')
        print('Minimum rear frame clearance over a full turn', round(gap, 2), 'LDU')
        require(np.sign(PARTS[rim][1][0, 2]) == np.sign(centre(rim)[0]), 'Rim reversed')
    print('Both 8L stacks have at least 5 LDU side clearance to the bearings')


def scene(triangles):
    raycast = o3d.t.geometry.RaycastingScene(nthreads=1)
    for tri in triangles:
        vertices = o3d.core.Tensor(tri.reshape(-1, 3).astype('float32'))
        indices = o3d.core.Tensor(np.arange(len(tri) * 3, dtype='uint32').reshape(-1, 3))
        raycast.add_triangles(vertices, indices)
    return raycast


def distance(target, points):
    return target.compute_distance(o3d.core.Tensor(points.astype('float32')), nthreads=1).numpy()


def gears():
    require(np.allclose(centre(58) - centre(19), [-20, 0, 20]), '12T bevel mesh')
    require(np.allclose(centre(64) - centre(60), [0, -40, 0]), '16T spur mesh')
    require(np.isclose(centre(59)[0] + 38, mesh(58)[..., 0].max()), 'Axle stop')
    for i, orientation, angle in [(58, 'Zyx', 45), (59, 'xyz', 45), (60, 'Zyx', 45),
                                  (63, 'xyz', 33.75), (64, 'Zyx', 33.75)]:
        expected = rotation(angle, 'x', [0, 0, 0])[:3, :3] @ np.reshape(basis(orientation), (3, 3))
        require(np.allclose(PARTS[i][1][:3, :3], expected, atol=1e-6), (i, 'Gear phase'))
    for driving, driven, axis in [(19, 58, 'z'), (60, 64, 'x')]:
        target = scene([mesh(driven)])
        teeth = np.unique(mesh(driving).reshape(-1, 3), axis=0)
        # Express each input in the rotating frame of the opposite gear.
        for turn in range(16):
            angle = -turn if driving == 19 else turn
            relative = (rotation(angle, 'x', centre(driven))
                        @ rotation(angle, axis, centre(driving)))
            require(distance(target, placed(teeth, relative)).min() < 1,
                    f'Lost gear contact at {turn} degrees')
    print('12:12 bevels and 16:16 spurs stay within 1 LDU through the stroke')


def wire_check(name, cable):
    """Check the rendered flat section, direction, bend and both keyed ends."""
    import leads
    from flat_cable import unit
    path, (first, last) = cable
    centres, rings = leads.profile(cable)
    width = rings[:, 4] - rings[:, 13]
    require(np.allclose(np.linalg.norm(width, axis=1), 16), 'Cable width on ' + name)
    require(np.allclose(np.linalg.norm(rings[:, 8] - rings[:, 0], axis=1), 6),
            'Cable thickness on ' + name)
    for index, pose in ((0, first), (-1, last)):
        require(np.allclose(centres[index], leads.wire_end(pose)), 'Cable end on ' + name)
        require(np.allclose(width[index], 16 * pose[:3, 0]), 'Ribbon reversed on ' + name)
    tangent = unit(np.diff(centres, axis=0))
    rate = np.linalg.norm(np.diff(tangent, axis=0), axis=1)
    radius = .5 * np.linalg.norm(centres[2:] - centres[:-2], axis=1) / np.maximum(rate, 1e-9)
    require(radius.min() > 12, f'Bend under 4.8 mm on {name}: {radius.min()}')
    require(np.all((np.diff(rings, axis=0) * tangent[:, None]).sum(axis=2) > 0),
            'Cable folded on ' + name)
    print(name, 'minimum sampled bend radius', round(float(radius.min()), 1), 'LDU')
    return centres, rings


def release_pad(pose):
    # 933c01 includes a tab at local X=1.5..9.5, Y=18..19.5, Z=17.
    # Sample a straight approach to the exposed lip from its latch side.
    pad = np.mgrid[2:10:1, 20:45:1, 14:19:1].reshape(3, -1).T
    return placed(pad, pose)


def check_loose_leads(items, routes):
    """Sample the depicted loose loops while a module slides into place."""
    import leads
    samples = {}
    checks = 0
    for frame in FRAMES:
        names = [n for n in frame.step.get('routes', []) if 'lead' in routes[n]]
        if not names:
            continue
        for name in names:
            if name not in samples:
                cable = leads.lead(routes, name, items)
                _, ends = leads.cable_mesh(cable)
                centres, rings = wire_check(name, cable)
                # The rounded ribbon is the union of radius-3 discs
                # along its 10 LDU core. Sample across that width.
                across = (rings[:, 4] - rings[:, 13]) / 16
                spans = centres[:, None] + np.arange(-5, 6, 2)[:, None] * across[:, None]
                cores = spans.reshape(-1, 3)
                shells = np.unique(np.concatenate(ends).reshape(-1, 3), axis=0)
                samples[name] = np.vstack([cores, shells]), len(cores)
        # The step must show every lead clear of all pieces as they are drawn.
        away = {i: np.asarray(offset) for group, offset in frame.pull for i in group}
        still = np.zeros(3)
        drawn = scene(mesh(i) + away.get(i, still) for i in frame.assembled)
        for name in names:
            points, count = samples[name]
            shift = away.get(routes[routes[name]['lead']]['device'], still)
            clearance = distance(drawn, points[:count] + shift).min() - np.sqrt(3**2 + 1**2)
            require(clearance > .5, (frame.step['id'], name, 'Lead drawn through a piece', clearance))
        for group, offset in frame.pull:
            targets = {}
            for name in names:
                moving = routes[routes[name]['lead']]['device'] in group
                if moving not in targets:
                    fixed = [i for i in frame.assembled if i not in group]
                    targets[moving] = scene(mesh(i) for i in (fixed if moving else group))
                points, count = samples[name]
                shift = np.asarray(offset) * (1 if moving else -1)
                # Express the lead in the frame of the opposing parts.
                # A lead threaded through the moving module follows it. Check
                # that one as drawn, before the module slides in.
                stops = 1 if routes[name].get('threaded') else 41
                positions = points + np.linspace(shift, np.zeros(3), 41)[:stops, None, :]
                clearance = distance(targets[moving], positions)
                clearance[:, :count] -= np.sqrt(3**2 + 1**2)  # include the half sample interval
                require(clearance.min() > .5,
                        (frame.step['id'], name, 'Pinched loose lead', clearance.min()))
                checks += 1
    print(checks, 'loose lead paths checked at 41 points per pull')


def cables(base):
    require(PARTS[161][0] == '95646c01.dat', 'EV3 pack missing')
    battery = next(m for n, m in lib.refs('95646c01.dat') if n == '95656.dat')
    pack = placed(lib.triangles('95656.dat'), PARTS[161][1] @ battery)
    battery_scene = scene([pack])
    for i in (6, 17, 47, 103, 104, 105):
        clearance = distance(battery_scene, mesh(i).reshape(-1, 3)).min()
        require(clearance >= .49, (i, 'Rechargeable pack clearance', clearance))
    import leads
    items = {i: (name[:-4], int(LINES[i].split()[1]), m) for i, (name, m) in PARTS.items()}
    surfaces, routed, obstacles = [], {}, {}
    chassis = scene(mesh(i) for i in base)
    routes = PLAN['routes']
    check_loose_leads(items, routes)
    for name, connector, socket, length in [
            ('tool', 17, 'A', 25), ('left', 47, 'B', 35), ('right', 6, 'C', 35),
            ('touch', 29, '1', 25), ('colour', 36, '4', 50)]:
        route = routes[name]
        require((route['device'], route['port']) == (connector, socket), 'Wrong ports on ' + name)
        start = routes[name + '-in']
        require(start['cm'] == length and start['lead'] == name, 'Wrong lead tray for ' + name)
        require(start['colour'] == route['colour'], 'Trace colour changed on ' + name)
        points, plugs = leads.lead(routes, name, items)
        first, loose = leads.lead(routes, name + '-in', items)
        require(np.allclose(first[:3], points[:3]) and np.allclose(loose[0], plugs[0]),
                'Device end moved on ' + name)
        for path, ends in [(points, plugs), (first, loose)]:
            for k, m in enumerate(ends):
                require(np.allclose(m[:3, :3].T @ m[:3, :3], np.eye(3)), 'Distorted plug')
                outward = path[1] - path[0] if not k else path[-2] - path[-1]
                require(np.allclose(outward / np.linalg.norm(outward), m[:3, 2]),
                        'Cable kink at plug on ' + name)
        wire, shells = leads.cable_mesh((points, plugs))
        centres, rings = wire_check(name, (points, plugs))
        # Test the flexible run even against its own motor/sensor and brick.
        # Include the broad faces as well as the two rounded edges.
        span = np.linspace(0, 1, 11)[:, None]
        broad = [rings[:, a, None] * (1 - span) + rings[:, b, None] * span
                 for a, b in ((8, 9), (17, 0))]
        gap = distance(chassis, np.concatenate([rings, *broad], axis=1)).min()
        print(name, 'minimum sampled ribbon to chassis', round(float(gap), 2), 'LDU')
        require(gap > .5, (name, 'Wire touches model', gap))
        # A plug seats against its own contacts. Check it against every other
        # piece, including the pack inside the composite EV3 placement.
        for own, plug, pose in zip((connector, 161), shells, plugs, strict=True):
            if own not in obstacles:
                obstacles[own] = scene(mesh(i) for i in base if i != own)
            vertices = np.unique(plug.reshape(-1, 3), axis=0)
            gap = distance(obstacles[own], vertices).min()
            require(gap > .5, (name, 'Plug fouls adjacent parts', gap))
            require(distance(battery_scene, vertices).min() > .5, 'Plug touches pack')
            require(distance(scene([mesh(own)]), vertices).min() < .1,
                    'Plug misses socket on ' + name)

            # Approach each socket axially over two studs. Motor and sensor
            # plugs go in before the bridge. Fit controller plugs in guide order.
            offsets = np.linspace(40 * pose[:3, 2], np.zeros(3), 41)
            approach = vertices + offsets[:, None, :]
            if own == 161:
                nearby = [battery_scene, obstacles[161], *routed.values()]
            else:
                stage = next(f for f in FRAMES if f.step['id'] == start['first'])
                nearby = [scene(mesh(i) for i in stage.assembled if i != own)]
            # Disconnect in reverse order, exposing the same tab again.
            access = release_pad(pose)
            for target in [scene([mesh(own)]), *nearby]:
                clear = distance(target, access).min()
                require(clear > .5, (name, own, 'Latch path', clear))
            for target in nearby:
                gap = distance(target, approach).min()
                require(gap > .5, (name, own, 'Blocked plug approach', gap))
        length_ldu = np.linalg.norm(np.diff(centres, axis=0), axis=1).sum()
        # 933c01 runs from the nose at local z=-19 to the wire at z=14.
        spare = length * 25 - length_ldu - 2 * 33
        require(spare > 37.5, f'Under 15 mm to spare on {name}: {spare}')
        triangles = np.concatenate([wire, *shells])
        # The two tyres and rear ball set a small fore-aft tilt. Resolve the
        # ground plane with the axle at y=z=0 and the ball at y=50, z=-200.
        pitch = np.arcsin((70 - 22.5) / np.hypot(50, 200)) - np.arctan2(50, 200)
        floor_gap = 70 - (triangles @ np.array([0, np.cos(pitch), -np.sin(pitch)])).max()
        require(floor_gap > 10, (name, 'Lead near floor', floor_gap))
        for other, target in routed.items():
            gap = distance(target, triangles.reshape(-1, 3)).min()
            require(gap > .5, (name, other, 'Leads touch', gap))
        routed[name] = scene([triangles])
        surfaces.append(triangles)
        print(name, 'nominal lead', length, 'cm, routed including plugs',
              round((length_ldu + 66) / 25, 1), 'cm')
    return surfaces


def battery_change(base, links, tools, fitted):
    """The charging plug reaches the finished robot and the EV3 comes off for AA batteries."""
    import leads
    # The socket lies between the two lower blocks under ports 1 to 4. The plug
    # needs the 20 LDU wide groove behind it over 30 mm.
    across = np.arange(-10, 11, 2)
    plug = np.array([(x, 80 + y, z) for x in across for y in across if np.hypot(x, y) <= 10
                     for z in range(-187, -111, 3)], float)
    plug = placed(plug, PARTS[161][1])
    for name, target in [('base', scene(mesh(i) for i in base if i != 161)),
                         ('leads', scene(fitted)),
                         *((name, scene(mesh(i) for i in ids)) for name, ids in tools.items())]:
        gap = distance(target, plug).min()
        require(gap > 5, ('Charging plug', name, gap))
        print('Charging plug to', name, round(float(gap), 1), 'LDU')
    # The EV3 carries the rechargeable pack here, which is deeper than the AA lid.
    # The unplugged leads hang as drawn in these steps.
    items = {i: (name[:-4], int(LINES[i].split()[1]), m) for i, (name, m) in PARTS.items()}
    hanging = {name: leads.lead(PLAN['routes'], name, items)
               for name in PLAN['crossed']['battery-lift']}
    require({PLAN['routes'][name]['lead'] for name in hanging} == {'tool', 'left', 'right', 'touch', 'colour'},
            'A lead is missing from the battery section')
    hanging = scene(np.concatenate([wire, *plugs]) for wire, plugs in map(leads.cable_mesh, hanging.values()))
    gone = set()
    for step in ('battery-button-beam', 'battery-colour-beam', 'battery-lift'):
        spec = PLAN['apart'][step]
        group, offset = spec['parts'], np.array(spec['offset'], float)
        gone |= set(group)
        rest = [i for i in base if i not in gone]
        near = set.union(*(links[i] for i in group)) & set(rest)
        points = np.unique(np.concatenate([mesh(i).reshape(-1, 3) for i in group]), axis=0)
        way = np.linspace(0, 1, int(np.linalg.norm(offset) / 4) + 1)
        paths = points + way[:, None, None] * offset
        clear = way * np.linalg.norm(offset) > 21  # The pins have left their holes.
        targets = {'the base': (scene(mesh(i) for i in rest if i not in near), slice(None)),
                   'its pins': (scene(mesh(i) for i in near), clear),
                   'the hanging leads': (hanging, slice(None)),
                   **{name: (scene(mesh(i) for i in ids), slice(None)) for name, ids in tools.items()}}
        for name, (target, part) in targets.items():
            gaps = distance(target, paths[part]).min(axis=1)
            # A piece may slide along a face that it touched from the start.
            require(gaps.min() > min(.5, gaps[0] - .05), (step, 'Way out blocked by', name, gaps.min()))
    print('EV3 comes off for new AA batteries after two beams, with any tool fitted')


def start_mark(target, ids, arm):
    """The rear edge of the arm shows the start angle on the front end of block 74.

    Seen from the button side the arm covers the top front corner of the block
    and leaves the bottom one showing. Measure the two angles where that ends.
    """
    pivot, frame = centre(63), PARTS[arm][1]
    require(np.isclose(np.degrees(np.arctan2(frame[2, 2], frame[1, 2])), 33.75), 'Start angle')
    leg = (mesh(arm).reshape(-1, 3) - frame[:3, 3]) @ frame[:3, :3]
    half = np.abs(leg[(leg[:, 2] > 40) & (leg[:, 2] < 80), 0]).max()
    block = mesh(74).reshape(-1, 3)
    limits = []
    for y in (block[:, 1].max(), block[:, 1].min()):
        down, ahead = y - pivot[1], block[:, 2].max() - pivot[2]
        limits.append(np.degrees(np.arctan2(ahead, down) + np.arcsin(half / np.hypot(ahead, down))))
    low, high = limits
    require(low + 4 < 33.75 < high - 4, f'Start mark {low} to {high}')
    # The program lowers the arm by 15 degrees from wherever it starts.
    tips = np.concatenate([np.unique(mesh(i).reshape(-1, 3), axis=0) for i in ids])
    lowest = placed(tips, rotation(low - 15 - 33.75, 'x', pivot))
    gap = distance(target, lowest).min()
    require(gap > 2, f'Tool reaches the base from the edge of the start mark: {gap}')
    print(f'Start mark holds from {low:.1f} to {high:.1f} degrees, tool',
          round(float(gap), 1), 'LDU clear 15 degrees below its lower edge')


def sweep(target, ids):
    tips = np.concatenate([np.unique(mesh(i).reshape(-1, 3), axis=0) for i in ids])
    minimum = float('inf')
    for degree in range(-18, 2):
        moved = placed(tips, rotation(degree, 'x', centre(63)))
        minimum = min(minimum, 70 - moved[:, 1].max(), distance(target, moved).min())
    require(minimum > 5, f'Tool clearance {minimum}')
    print('Sampled tool clearance', round(minimum, 1), 'LDU, including 3° past the command')


def main():
    check_frames()
    base = [i for s in PLAN['steps'] if not s.get('optional') for i in s['refs']]
    cover = set(PLAN['cover']['refs'])
    require(any(cover == {*base, *(i for s in PLAN['steps'] if s.get('optional') == n for i in s['refs'])}
                for n, _ in enumerate(TOOLS, 1)), 'The cover needs the base with one whole tool')
    require({PLAN['routes'][name].get('port') for name in PLAN['cover']['routes']} == set('ABC14'),
            'The cover needs all five leads in their ports')
    links = joints_and_stock(base, 'base')
    wheels(links)
    # Without the upper long pins the motor and both sensors tip on a single line.
    tipping = max(moving_units([i for i in base if i not in (191, 192)]), key=len)
    require({17, 29, 36} <= tipping, 'The search misses a motor on a single line of pins')
    # The guards later tie the two red arms together. They must hold without them.
    names = [s['id'] for s in PLAN['steps']]
    front = PLAN['steps'][:names.index('front-support-blocks') + 1]
    firm([i for s in front for i in s['refs']], 'the front before the guards')
    gears()
    leads = cables(base)
    battery_change(base, links, {name: [i for s in PLAN['steps'] if s.get('optional') == n for i in s['refs']]
                                 for n, name in enumerate(TOOLS, 1)}, leads)
    target = scene([mesh(i) for i in base if i not in (63, 64, 66, 67) and mesh(i)[..., 2].max() > 22]
                   + leads)
    for n, name in enumerate(TOOLS, 1):
        option = [i for s in PLAN['steps'] if s.get('optional') == n for i in s['refs']]
        joints_and_stock(base + option, name)
        sweep(target, option)
        start_mark(target, option, option[0])


if __name__ == '__main__':
    main()
