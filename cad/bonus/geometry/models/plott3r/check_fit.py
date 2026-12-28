"""Check the PLOTT3R rollers, drives, carriage and EV3 joints offline."""

import argparse
from collections import Counter
from math import dist
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[0]), str(HERE.parents[1])]
from bonus import turned
from connections import Library, model, placed



def surface_crossings(left, right):
    """Count edges passing through a triangle interior, excluding mere touches."""
    def nearby(a, b):
        lo, hi = b.min((0, 1)), b.max((0, 1))
        return a[((a.max(1) >= lo) & (a.min(1) <= hi)).all(axis=1)]

    left = nearby(left, right)
    if not len(left):
        return 0
    right = nearby(right, left)
    if not len(right):
        return 0
    select = ((left.max(1)[:, None] >= right.min(1))
              & (left.min(1)[:, None] <= right.max(1))).all(axis=2)
    ia, ib = np.nonzero(select)
    if not len(ia):
        return 0

    def intersect(edges, faces):
        # Signed distance at each end locates the cut through the face plane.
        # Three signed subareas then distinguish points inside the triangle.
        a, b, c = faces.transpose(1, 0, 2)
        normal = np.cross(b-a, c-a)
        scale = np.einsum('ij,ij->i', normal, normal)
        d = np.einsum('nij,nj->ni', edges-a[:, None], normal)
        ends = np.roll(edges, -1, axis=1)
        delta = d - np.roll(d, -1, axis=1)
        t = np.divide(d, delta, out=np.zeros_like(d), where=np.abs(delta) > 1e-10)
        cut = edges + t[:, :, None]*(ends-edges)
        inside = (t > 1e-6) & (t < 1-1e-6)
        for u, v in ((a, b), (b, c), (c, a)):
            side = np.cross((v-u)[:, None], cut-u[:, None])
            inside &= np.einsum('nij,nj->ni', side, normal) > 1e-6*scale[:, None]
        return int(np.count_nonzero(inside))

    return intersect(left[ia], right[ib]) + intersect(right[ib], left[ia])


def rotation(axis, degrees):
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    x_rotation = np.array([[1., 0., 0.], [0., c, -s], [0., s, c]])
    return np.roll(x_rotation, (axis, axis), axis=(0, 1))



def articulated_model(path, hub_rotation):
    """Expand only the medium motor in an otherwise identical LDraw MPD."""
    lines = path.read_text(encoding='utf8').splitlines()
    main, motor = 'plott3r.ldr', 'plott3r-medium.ldr'
    indices = [i for i, s in enumerate(lines) if s.startswith('1 ')]
    i = indices[179]
    if len(indices) != 273 or not lines[i].endswith(' 99455.dat'):
        raise ValueError('Expected the medium motor at placement 180')
    lines[i] = lines[i].rsplit(' ', 1)[0] + ' ' + motor
    lines[1] = f'0 Name: {main}'
    angle = ' '.join('0' if abs(q) < 1e-8 else f'{q:.6f}'.rstrip('0').rstrip('.')
                     for q in hub_rotation.flat)
    result = [
        f'0 FILE {main}', *lines, '0 NOFILE',
        f'0 FILE {motor}', '0 EV3 medium motor with phased output',
        f'0 Name: {motor}',
        '0 // One 99455 motor. Only the axle hub turns relative to the housing.',
        '1 16 0 0 0 1 0 0 0 1 0 0 0 1 99535c01.dat',
        f'1 4 0 0 0 {angle} 99543.dat', '0 NOFILE',
    ]
    return ('\n'.join(result) + '\n').encode('utf8')


def check(archive, articulated=None):
    library = Library(archive)
    path = HERE / 'model.ldr'
    rows = model(library, path)

    def at(index, part):
        _, name, transform = rows[index-1]
        if name != f'{part}.dat':
            raise ValueError((index, name, part))
        return transform

    def point(index, part, *offset):
        return placed(np.array(offset), at(index, part))

    def same(a, b, description):
        if dist(a, b) > 0.001:
            raise ValueError((description, a, b))

    if len(rows) != 273:
        raise ValueError(('placement count', len(rows)))

    counts = Counter((f[-1], int(f[1])) for line in path.read_text(encoding='utf8').splitlines()
                     if (f := line.split()) and f[0] == '1')
    for part, colour, quantity in [(2780, 0, 75), (6628, 0, 6), (32525, 4, 4),
                                   (40490, 0, 8), (87082, 71, 4)]:
        if counts[f'{part}.dat', colour] != quantity:
            raise ValueError(('parts', part, colour, quantity))

    # The off-centre wheel hubs must face away from the joiner and middle bush.
    for first, z in ((15, 60), (37, -60)):
        for dx, part, x in [(1, 59443, 10), (3, 3713, -20), (4, 56145, -40),
                            (6, 56145, 40), (8, 3713, 60), (9, 3713, -60)]:
            part_name = f'{part}.dat'
            (bore,) = library.holes(part_name)
            ends = placed(np.array(bore), at(first+dx, part))
            same(ends.mean(axis=0), [x, 0, z], ('hub or sleeve', first+dx))
            if abs(abs(ends[0, 0] - ends[1, 0]) - (40 if part == 59443 else 20)) > 0.001:
                raise ValueError(('unexpected bore direction', first+dx))

    # Verify every individual allowance, including the length inside the eye.
    for eye, pin, kind in ((144, 143, 3673), (235, 239, 2780), (236, 240, 2780)):
        (bore,) = library.holes('87082.dat')
        transform = at(eye, 87082)
        a, b = placed(np.array(bore), transform)
        c, d = placed(library.pin_axis(f'{kind}.dat'), at(pin, kind))
        axis = (b-a) / np.linalg.norm(b-a)
        offsets = np.array([c-a, d-a])
        error = np.max(np.linalg.norm(np.cross(offsets, axis), axis=1))
        along = offsets @ axis
        depth = min(np.linalg.norm(b-a), max(along)) - max(0, min(along))
        if error > .001 or abs(depth-20) > .001 or abs(axis @ transform[:3, 0]) > .00001:
            raise ValueError(('pin eye', eye, pin, error, depth))
        print(f'87082 #{eye} / {kind} #{pin}: {error:.4f} LDU off axis, {depth:.4f} LDU seated')

    def mesh(index):
        _, name, transform = rows[index-1]
        return placed(library.triangles(name).reshape((-1, 3)), transform)

    def shaft(index, pid):
        return placed(library.pin_axis(f'{pid}.dat'), at(index, pid))

    def crossing(ends, index, pid, centre, minimum):
        # Evaluate the actual socket orientation, centre and axial overlap.
        unit = ends[1] - ends[0]
        unit /= np.linalg.norm(unit)
        target = np.array(centre)
        offset = np.linalg.norm(np.cross(target-ends[0], unit))
        for hole in library.holes(f'{pid}.dat'):
            bore = placed(np.array(hole), at(index, pid))
            if dist(bore.mean(axis=0), target) > 0.001:
                continue
            error = np.max(np.linalg.norm(np.cross(bore-ends[0], unit), axis=1))
            lo, hi = sorted(bore @ unit)
            left, right = sorted(ends @ unit)
            depth = min(hi, right) - max(lo, left)
            if max(offset, error) < 0.001 and depth >= minimum - 0.001:
                return depth
        raise ValueError(('no coaxial seat', index, pid, centre, minimum, ends))

    def stopped(index, collar, tip):
        # 87083 has a 2 LDU flange at local +38..+40. Check its bearing
        # face and include the bevelled free end in the clearance test.
        ends = placed(np.array([[38., 0, 0], [-40., 0, 0]]), at(index, 87083))
        same(ends[0], collar, ('stop plane', index))
        same(ends[1], tip, ('axle end', index))
        return ends

    # Pages 2, 7, 28–30. The feed and outer axles share the same rotor.
    feed = stopped(11, [-70, 0, 0], [-148, 0, 0])
    outer = stopped(128, [-228, 0, 0], [-150, 0, 0])
    crossing(feed, 4, 32184, [-80, 0, 0], 20)
    crossing(feed, 54, 41239, [-120, 0, 0], 20)
    engagements = [crossing(axis, 124, 95658, [-160, 0, 0], limit)
                   for axis, limit in ((feed, 19), (outer, 41))]
    tip_gap = feed[1, 0] - outer[1, 0]
    if tip_gap < 1:
        raise ValueError(('rotor axle tips', tip_gap))
    for index, pid, x, axis in ((12, 32270, -100, feed), (127, 32269, -200, outer)):
        same(point(index, pid, 0, 0, 0), [x, 0, 0], ('gear centre', index))
        if abs(at(index, pid)[0, 2]) < .999 or np.ptp(mesh(index)[:, 0]) > 20.01:
            raise ValueError(('gear width or axis', index))
        if min(axis[:, 0]) > x-10 or max(axis[:, 0]) < x+10:
            raise ValueError(('gear seat', index))
    stop_gap = mesh(127)[:, 0].min() - outer[0, 0]
    print(f'#124 rotor nominal depths {engagements[0]:.2f}, {engagements[1]:.2f}, '
          f'tip gap {tip_gap:.2f}, inferred outer stop gap {stop_gap:.2f} LDU')


    # Pages 2–10. Both keyed rollers turn as units. A half-tooth turn
    # on each 36t wheel places a space opposite the 12t pinion's tooth.
    roll = rotation(0, 180/36)
    up = np.array([0., 1., 0.])
    same(at(12, 32270)[:3, 1], up, 'feed pinion phase')
    for start, gear, z in ((15, 50, 60), (37, 49, -60)):
        same(point(gear, 32498, 0, 0, 0), [-100, 0, z], 'roller gear')
        for index in (*range(start, start+10), gear):
            mat = rows[index-1][2]
            same(mat[:3, 1], roll @ up, ('roller phase', index))
            same(mat[1:3, 3], [0, z], ('roller centreline', index))

    # Pages 38–40. The bevel and its input shaft turn together. The
    # motor's housing stays fixed while its red output rotates inside it.
    # The crank stands 3-4-5 off the motor's axis. Its axle turns both gears
    # below it, and three times as far the bevel.
    corner = point(204, 32140, 0, 0, 60) - point(204, 32140, 0, 0, 0)
    same(corner, [48, 0, -36], 'long arm of the crank')
    drawn = np.degrees(np.arctan2(36, 48))
    for index, pid in ((206, 32498), (207, 32269), (208, 87083)):
        key = at(index, pid)[:3, 1 if pid == 87083 else 0]
        same([np.degrees(np.arctan2(-key[2], key[0])) % 90], [drawn], ('crank axle phase', index))
    bevel = rotation(2, (180/12 + 3*drawn) % (360/12))
    for index, pid, z in ((181, 32062, 70), (182, 6589, 67)):
        same(point(index, pid, 0, 0, 0), [-200, -40, z], 'medium drive')
        same(at(index, pid)[:3, 1], bevel @ up, ('medium drive phase', index))
    same(at(182, 6589)[:3, 2], [0, 0, -1], 'outward bevel teeth')
    gear_face = mesh(182)[:, 2]
    same([min(gear_face), max(gear_face)], [60, 70], 'bevel extent')
    same([min(mesh(180)[:, 2])], [70], 'motor face')
    shaft_ends = placed(np.array([[-20., 0, 0], [20., 0, 0]]), at(181, 32062))
    crossing(shaft_ends, 180, 99455, [-200, -40, 80.5], 20)


    # The stock 99455 shortcut fixes both children at the same clocking.
    # In the optional MPD only the output hub follows the keyed red axle.
    children = dict(library.refs('99455.dat'))
    if set(children) != {'99535c01.dat', '99543.dat'} or any(
            not np.allclose(t, np.eye(4)) for t in children.values()):
        raise ValueError('Unexpected medium motor parts or offsets')
    housing = at(180, 99455)
    same(housing[:3, :3].ravel(), np.diag([-1, -1, 1]).ravel(), 'fixed motor body')
    same(housing[:3, 3], [-200, -40, 70], 'motor origin')
    axle = at(181, 32062)[:3, :3]
    key = np.column_stack((axle[:, 2], axle[:, 1], -axle[:, 0]))
    same(key.ravel(), bevel.ravel(), 'axle clocking')
    hub_rotation = housing[:3, :3].T @ key @ housing[:3, :3]
    hub = housing.copy()
    hub[:3, :3] = housing[:3, :3] @ hub_rotation
    same(-hub[:3, 0], axle[:, 2], 'first arm of axle cross')
    same(-hub[:3, 1], axle[:, 1], 'second arm of axle cross')
    same(hub[:3, 2], -axle[:, 0], 'output axis')
    bore, = library.holes('99543.dat')
    output = placed(np.array(bore), hub)
    same(output[0], housing[:3, 3], 'moving axle socket')
    if mesh(181)[:, 2].max() > output[1, 2]:
        raise ValueError('Axle exceeds the output bore')
    print('99455 housing fixed, 99543 hub and 32062 axle aligned in articulated MPD')

    def triangles(index):
        return mesh(index).reshape((-1, 3, 3))

    # Use the identical six-decimal matrix for the hub and axle. Mixing
    # an unrounded trig value with a rounded placement perturbs mating faces.
    rotor = placed(library.triangles('99543.dat'), hub)
    shell = placed(library.triangles('99535c01.dat'), housing)
    for label, part_mesh in (('rotor', rotor), ('housing', shell)):
        for index in (181, 182):
            if surface_crossings(part_mesh, triangles(index)):
                raise ValueError(('medium drive contact', label, index))
    # The 6589 axle hole and notched 32062 share idealised surfaces. The
    # local unturned pair is the control for this same keyed engagement.
    control_a = library.triangles('32062.dat') @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]])
    control_b = library.triangles('6589.dat') @ np.diag([-1, 1, -1]) - [0, 0, 3]
    reference_hits = surface_crossings(control_a, control_b)
    if surface_crossings(triangles(181), triangles(182)) != reference_hits:
        raise ValueError('Bevel/axle engagement differs from the unturned pair')
    print(f'No edge crossings with moving hub or housing. Keyed bevel/axle '
          f'has {reference_hits} edge hits, identical to zero-angle control.')

    # The 12t pinion advances 30 degrees per tooth. External spur gears
    # counter-rotate. The perpendicular bevel pair uses the same signed
    # sense around +Z and +Y for equal tangential velocity at the mesh.
    # The rest pose of the bevel pair is the one with the crank along the motor.
    for small, large, axis_a, axis_b, sense, rest in (
        (12, 49, 0, 0, -1, 0), (12, 50, 0, 0, -1, 0), (182, 206, 2, 1, 1, -3*drawn),
    ):
        origin_a, origin_b = (rows[i-1][2][:3, 3] for i in (small, large))
        a, b = triangles(small)-origin_a, triangles(large)-origin_b
        counts = []
        for angle in np.linspace(rest, rest-30, 121):
            pinion = a @ rotation(axis_a, angle).T + origin_a
            wheel = b @ rotation(axis_b, sense*angle/3).T + origin_b
            counts.append(surface_crossings(pinion, wheel))
        if counts[0] or counts[-1]:
            raise ValueError(('gear tooth crossing at rest', small, large, counts[0], counts[-1]))
        print(f'#{small}/#{large} zero crossings at rest, {np.count_nonzero(counts)} '
              f'of 121 samples with flank crossings, peak {max(counts)} edge hits')

    # Pages 42 and 44–45. Only the peg of a 32054 goes into the two
    # aligned members. Its hollow 1L bush stays on the insertion side.
    for index, first, second in (
        (53, (51, 32316, [-160, 20, -140]), (125, 6536, [-160, 0, -140])),
        (61, (58, 40490, [-160, 80, 140]), (209, 64179, [-160, 60, 140])),
        (55, (54, 41239, [-120, 0, -140]), (124, 95658, [-140, 0, -140])),
        (56, (54, 41239, [-120, 0, -180]), (124, 95658, [-140, 0, -180])),
    ):
        peg = placed(np.array([[-10., 0, 0], [30., 0, 0]]), at(index, 32054))
        for member in (first, second):
            crossing(peg, *member, 20)
        print(f'#{index} fully seated through #{first[0]} into #{second[0]}')

    # Pages 38–39. The transverse shaft fills the cross holes of the motor's
    # ears. Three pins go through the round holes beside it into the 9L beams.
    fixing = stopped(198, [-150, -80, 120], [-228, -80, 120])
    crossing(fixing, 197, 40490, [-160, -80, 120], 20)
    for x in (-180, -220):
        crossing(fixing, 180, 99455, [x, -80, 120], 18)
    for index, rail, x, z in ((186, 188, -240, 100), (187, 188, -240, 140), (185, 197, -160, 140)):
        crossing(shaft(index, 2780), 180, 99455, [-221 if x < -200 else -179, -80, z], 16)
        crossing(shaft(index, 2780), rail, 40490, [x, -80, z], 20)
    upright = stopped(208, [-200, -130, 20], [-200, -52, 20])
    crossing(upright, 192, 48989, [-200, -80, 20], 20)
    crossing(upright, 204, 32140, [-200, -120, 20], 20)
    for i, part, y in ((206, 32498, -60), (207, 32269, -100)):
        same(point(i, part, 0, 0, 0), [-200, y, 20], ('vertical gear', i))
        lo, hi = sorted(upright[:, 1])
        if abs(at(i, part)[1, 2]) < .999 or min(hi, y+10)-max(lo, y-10) < 18:
            raise ValueError(('upright gear engagement', i))
    print('#198 through inner rail and motor lugs, #208 through crank, gears and support')

    # Pages 31 and 36. The top pins use the first round hole of each leg.
    # The cross hole above them stays empty.
    for leg, peg, post, x in ((140, 133, 130, -1), (141, 134, 130, -1), (167, 160, 157, 1), (168, 161, 157, 1)):
        z = at(leg, 32009)[2, 3]
        crossing(shaft(peg, 2780), leg, 32009, [220*x, 0, z], 20)
        crossing(shaft(peg, 2780), post, 32316, [200*x, 0, z], 20)
        same(point(leg, 32009, 0, 0, 0), [220*x, 140, z], ('leg foot', leg))
    print('Four stand legs pinned through their second hole')

    # Pages 20–21. Both links hang on the third hole from each rail end.
    # The tyre turns about its axis, so its largest radius bounds every angle.
    for link, pins, tyres, z in ((88, (86, 87), (42, 44), -1), (91, (89, 90), (20, 22), 1)):
        for ball, end, rail in ((pins[0], 0, 34), (pins[1], 160, 10)):
            same(point(ball, 6628, -10, 0, 0), point(link, 32293, 0, 0, end), ('link ball', ball))
            crossing(shaft(ball, 6628), rail, 32278, [at(ball, 6628)[0, 3], 20, 100*z], 20)
        tread = max(np.hypot(*(mesh(i)[:, 1:] - [0, 60*z]).T).max() for i in tyres)
        # Cut the straight bar of the link at the middle of a tyre.
        a = triangles(link)
        b = np.roll(a, -1, axis=1)
        cut = (a[..., 0]-30) * (b[..., 0]-30) < 0
        a, b = a[cut], b[cut]
        bar = a + (30-a[:, :1]) / (b-a)[:, :1] * (b-a)
        near = np.hypot(bar[:, 1], bar[:, 2]-60*z).min()
        if not 1 < tread-near < 2:
            raise ValueError(('link and tread', link, tread, near))
        print(f'link #{link} lies {tread-near:.2f} LDU inside the nominal tread radius {tread:.2f}')

    # Pages 53–55. Every upper elbow points down under the blue pin.
    # The EV3 sits one hole higher than there, so that the rechargeable battery stays above the table.
    same(point(257, 95646, 0, 0, 120), [340, 40, -280], 'EV3 output end')
    same(point(257, 95646, 90, 0, 0), [250, 40, -160], 'speaker side')
    # The outer pins #258-260 and #262-264, the blue ones #261 and #265 and the
    # inner pins #270-273 stand in this order from top to bottom.
    for side, outer, inner, upper, post in ((-1, 258, 270, 266, 167), (1, 262, 272, 268, 168)):
        inner_z, outer_z = -160 + side*40, -160 + side*80
        for pin, y, elbow in ((outer, 40, upper), (outer+1, 60, upper+1), (outer+2, 80, upper+1)):
            crossing(shaft(pin, 2780), elbow, 32140, [240, y, outer_z], 20)
            crossing(shaft(pin, 2780), 257, 95646, [259, y, outer_z], 18)
        for pin, y, elbow in ((outer+3, 40, upper), (inner, 60, upper), (inner+1, 80, upper+1)):
            ends = shaft(pin, 6558 if y == 40 else 2780)
            if y == 40:
                crossing(ends, 257, 95646, [259, y, inner_z], 18)
            crossing(ends, elbow, 32140, [240, y, inner_z], 20)
            crossing(ends, post, 32009, [220, y, inner_z], 20)
            print(f'#{pin} seated in elbow #{elbow} and post #{post} at Y={y}, Z={inner_z}')

    for index, x in ((124, -160), (142, 160)):
        same(point(index, 95658, 0, 0, 0), [x, 0, 0], 'motor hub')
    # Pages 46–48. The arms hang on the second hole, a round one, and swing.
    # The cross holes at their ends hold the front axle and stay empty at the back.
    for arm, near, x in ((216, 211, 80), (220, 213, -80)):
        for index in (near, near+6):
            crossing(shaft(index, 32073), arm, 32009, [x, *at(index, 32073)[1:3, 3]], 20)
        same(point(arm, 32009, 0, 0, -140), [x, -100, 100], ('arm pivot', arm))
    for block, near, x in ((221, 211, 100), (222, 213, -100)):
        crossing(shaft(near, 32073), block, 6536, [x, -100, 100], 19)

    # Pages 50–52. The last ball pin stands in the middle hole of the outer flat block.
    crossing(shaft(255, 6628), 244, 32184, [-40, -120, 0], 18)
    for index, z in ((255, 0), (205, 100)):
        same(point(index, 6628, -10, 0, 0), point(256, 32005, 0, 0, z), 'link socket')
    same(point(241, 41678, 0, 0, 0), [90, -120, -20], 'slider fork')

    def extents(ids):
        vertices = np.vstack([mesh(i) for i in ids])
        return np.array([vertices.min(axis=0), vertices.max(axis=0)])

    guides = [i for i in range(92, 124) if rows[i-1][1] == '32525.dat']
    if len(guides) != 2:
        raise ValueError(('guide count', guides))
    guide_left, guide_right = -np.inf, np.inf
    for i in guides:
        bounds = extents([i])
        sign = 1 if bounds[0, 2] > 0 else -1
        runner = extents([223 if sign == 1 else 230])
        support = extents([246, 247] if sign == 1 else [241, 242])
        gap = min(sign*bounds[:, 2]) - max(sign*runner[:, 2])
        seat = bounds[0, 1] - support[1, 1]
        across = min(bounds[1, 2], support[1, 2]) - max(bounds[0, 2], support[0, 2])
        if gap < .99 or abs(seat) > .01 or across < 17.99:
            raise ValueError(('runner, guide, fork', i, gap, seat, across))
        guide_left = max(guide_left, bounds[0, 0])
        guide_right = min(guide_right, bounds[1, 0])
        print(f'guide #{i} runner side gap {gap:.3f}, nominal fork seat {seat:.3f} LDU')

    # Turn the crank all the way round and let the link push the carriage.
    # The drawn pose is one of these, page 52 gives no motor angle.
    axis = point(204, 32140, 0, 0, 0)
    ball, socket = point(205, 6628, -10, 0, 0), point(255, 6628, -10, 0, 0)
    same(ball, [-140, -140, 0], 'crank ball')
    reach = abs(axis[2]-socket[2]) + np.hypot(*(ball-axis)[[0, 2]])
    if reach > 99:
        raise ValueError(('the crank cannot turn round', reach))
    def boxed(part):
        return part, part.min((0, 1)), part.max((0, 1))

    def touch(a, b):
        return (a[1] < b[2]).all() and (b[1] < a[2]).all() and surface_crossings(a[0], b[0])

    turning, sliding = range(204, 209), range(223, 256)
    # The bevel turns too, and the upright axle fills its round bearing.
    still = [boxed(triangles(i)) for i in range(1, 223) if i not in (*turning, 182, 192)]
    # The felt pen of page 51 is only drawn. It has to fit into the clamp and travel with it.
    _, _, stands, rings = runpy.run_path(str(HERE / 'assemble.py'))['PROPS']['pen']
    quads = np.array([line.split()[2:] for line in turned(rings)], float).reshape(-1, 4, 3) + stands
    marker = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
    if any(touch(boxed(marker), boxed(triangles(i))) for i in range(1, 274)):
        raise ValueError('the pen does not fit')
    print(f'Pen {2*max(r for _, r, _ in rings)*.4:.1f} mm thick stands free in the clamp')
    forks = [extents(pair)[:, 0] for pair in ((241, 246), (242, 247))]
    pen, shifts = extents([249, 250]).mean(axis=0)[0], []
    for degree in range(0, 360, 10):
        turn = rotation(1, degree)
        tip = axis + turn @ (ball-axis)
        slider = tip[0] + np.sqrt(100**2 - (tip[2]-socket[2])**2)
        shift = np.array([slider-socket[0], 0, 0])
        shifts.append(shift[0])
        # At the far ends one pair of forks overhangs. The other carries the slide.
        seats = [min(guide_right, b+shift[0]) - max(guide_left, a+shift[0]) for a, b in forks]
        if min(seats) < 9 or max(seats) < 38:
            raise ValueError(('forks leave the guides', degree, seats))
        heading = np.degrees(np.arctan2(tip[2]-socket[2], slider-tip[0]))
        bar = boxed((triangles(256)-socket) @ rotation(1, heading).T + socket + shift)
        crank = [boxed((triangles(i)-axis) @ turn.T + axis) for i in turning]
        carriage = [boxed(t+shift) for t in (*map(triangles, sliding), marker)]
        # The link touches nothing but its two balls, #205 and #255.
        pairs = [(a, b) for a in [*crank, *carriage, bar] for b in still]
        pairs += [(a, b) for a in crank for b in carriage]
        pairs += [(bar, part) for part in [crank[0], *crank[2:], *carriage[:32], *carriage[33:]]]
        if any(touch(a, b) for a, b in pairs):
            raise ValueError(('contact while the crank turns', degree))
    print(f'Full crank turn in 10 degree steps without contact, transverse reach {reach:.2f} of 100 LDU, '
          f'pen X from {pen+min(shifts):.1f} to {pen+max(shifts):.1f}. No physical test is implied.')

    # Pages 32-35. The hub of the second large motor #142 carries the rod #144-#147 round on the pin #143.
    # The red joiner #147 at the top slides up and down between the upright beams #98 and #122, so the rod
    # leans. It pushes the long beams #223 and #230 up and may touch nothing else.
    eye, top = (point(i, pid, 0, 0, 0)*[0, 1, 1] for i, pid in ((144, 87082), (147, 32034)))
    same(eye, [0, 20, 0], 'the rod starts at its lowest')
    under = extents([223, 230])[1, 1]
    walls = [extents([122])[1, 2], extents([98])[0, 2]]
    fixed = [boxed(triangles(i)) for i in range(1, 223) if i not in (*range(143, 148), *turning, 182, 192)]
    lifts, squeeze = {}, 0
    for degree in range(0, 360, 5):
        foot = rotation(0, degree) @ eye
        lean = rotation(0, np.degrees(np.arcsin(foot[2]/dist(eye, top))))
        rod = [(triangles(i)-eye) @ lean.T + foot for i in range(144, 148)]
        squeeze = max(squeeze, rod[3][..., 2].max()-walls[1], walls[0]-rod[3][..., 2].min())
        # Leave out the last touch of the joiner's ends on the walls, measured above.
        rod[3] = rod[3] * [1, 1, 1-squeeze/30 if squeeze > 0 else 1]
        if any(touch(boxed(a), b) for a in rod for b in fixed):
            raise ValueError(('contact while the pen motor turns', degree))
        lifts[degree] = max(0, under - min(a[..., 1].min() for a in rod))
    if squeeze > .25:
        raise ValueError(('the joiner jams between the upright beams', squeeze))
    first = min(d for d in lifts if lifts[d] > 0)
    for shift in shifts:
        if any(touch(boxed(triangles(i)+[shift, -lifts[180], 0]), b) for i in sliding for b in still):
            raise ValueError(('contact of the lifted carriage', shift))
    print(f'Pen motor: full turn in 5 degree steps. The joiner slides between #98 and #122, at worst '
          f'{squeeze:.2f} LDU too wide on a side. It meets the carriage by {first} degrees and lifts it '
          f'by {lifts[180]:.1f} LDU at 180, {lifts[15]:.1f} at 15')
    print('273 placements, two roller stacks, three open eyes and both crank sockets checked.')
    if articulated is not None:
        if articulated.suffix.lower() != '.mpd':
            raise ValueError('Choose an .mpd output file')
        articulated.write_bytes(articulated_model(path, hub_rotation))
        print(f'Wrote {articulated} with 273 top-level placements and one motor submodel.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--articulated', type=Path, metavar='OUTPUT.mpd',
                        help='Write a model with the medium motor output turned to match the axle')
    args = parser.parse_args()
    check(args.archive, args.articulated)
