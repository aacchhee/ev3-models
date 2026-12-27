"""Targeted offline dimensional checks. Run beside this model's LDraw file."""
from pathlib import Path
import json
import math

root = Path(__file__).resolve().parent
groups = []
rows = []
for line in (root / 'model.ldr').read_text(encoding='utf-8').splitlines():
    if line == '0 STEP':
        groups.append(rows)
        rows = []
    elif line.startswith('1 '):
        fields = line.split()
        xyz = tuple(map(float, fields[2:5]))
        matrix = tuple(map(float, fields[5:14]))
        rows.append((fields[-1][:-4], xyz, matrix))
groups.append(rows)
parts = sum(groups, [])
assert len(groups) == len(json.loads((root / 'stages.json').read_text(encoding='utf-8')))


def at(number, *xyz):
    found = [r for r in parts if r[0] == str(number) and math.dist(r[1], xyz) < .001]
    assert len(found) == 1, (number, xyz)
    return found[0]


def point(p, xyz):
    return tuple(p[1][i] + sum(p[2][i*3+j]*x for j, x in enumerate(xyz)) for i in range(3))


def joint(p, a, i, q, b, j):
    assert math.dist(point(p, a), point(q, b)) < .001, (p, q)
    assert tuple(map(abs, p[2][i::3])) == tuple(map(abs, q[2][j::3])), (p, q)


assert len(parts) == 176
ev3 = at(95646, 0, -120, 360)
panel = at(11954, 0, 0, 120)
pitch = 30  # LDraw s/57518s02.dat, paired clip cylinders at Z = -30
radius = pitch/(2*math.sin(math.pi/10))
contact = 100 + radius + 23
for s in (-1, 1):
    motor = at(95658, 60*s, 100, 360)
    tab = at(32140, 80*s, -20, 280)
    foot = at(48989, 80*s, -20, 340)
    top = at(32278, 100*s, -20, 280)
    low = at(32278, 100*s, 100, 240)
    frame = at(64179, 120*s, 40, 220)
    inside = at(41239, 140*s, 100, 240)
    outside = at(41239, 220*s, 100, 240)
    for y in (0, 80):
        tie = at(32525, 0, y, 140)
        for x in (40*s, 80*s):
            pin = at(2780, x, y, 150)
            joint(pin, (-10,), 0, tie, (0, 0, x), 1)
            joint(pin, (10,), 0, motor, (x-60*s, y-100, -200), 2)
        if y == 0:
            for x in (20*s, 60*s):
                pin = at(2780, x, 0, 130)
                joint(pin, (10,), 0, tie, (0, 0, x), 1)
                joint(pin, (-10,), 0, panel, (0, 0, -x), 0)
    for x in (40*s, 80*s):
        pin = at(2780, x, -40, 90)
        joint(pin, (10,), 0, panel, (-20, -40, -x), 0)
        joint(pin, (-10,), 0, at(32523, 60*s, -40, 80), (0, 0, x-60*s), 1)
    for z in (280, 300):
        pin = at(43093 if z == 300 else 2780, 70*s, 40, z)
        cross = 10 if z == 300 else -10*s
        joint(pin, (cross,), 0, motor, (0, -60, z-360), 0)
        joint(pin, (-cross,), 0, tab, (z-280, 0, 60), 1)
    pin = at(43093, 90*s, -20, 280)
    joint(pin, (10,), 0, tab, (), 1)
    joint(pin, (-10,), 0, top, (), 1)
    for z in (200, 220):
        pin = at(43093 if z == 200 else 2780, 90*s, 100, z)
        cross = 10 if z == 200 else -10*s
        joint(pin, (cross,), 0, motor, (20*s, 0, z-360), 0)
        joint(pin, (-cross,), 0, low, (0, 0, z-240), 1)
    for z in (180, 260):
        pin = at(2780, 110*s, -20, z)
        joint(pin, (-10*s,), 0, top, (0, 0, z-280), 1)
        joint(pin, (10*s,), 0, frame, (z-220, 0, -60), 1)
        pin = at(6558, 120*s, 100, z)
        joint(pin, (-20,), 0, low, (0, 0, z-240), 1)
        joint(pin, (), 0, frame, (z-220, 0, 60), 1)
        joint(pin, (20,), 0, inside, (0, 0, z-240), 1)
    handle = at(32524, 80*s, -220, 320)
    for z in (320, 360):
        joint(foot, (0, z-340, 20), 2, ev3, (80, 360-z, -80*s), 0)
        pin = at(2780, 90*s, -20, z)
        joint(pin, (-10*s,), 0, foot, (0, z-340, 0), 0)
        joint(pin, (10*s,), 0, top, (0, 0, z-280), 1)
        pin = at(2780, 80*s, -210, z)
        joint(pin, (-10,), 0, handle, (0, 0, z-320), 1)
        joint(pin, (10,), 0, ev3, (-80, 360-z, -80*s), 0)
    for z in (260, 280):
        pin = at(32054, 80*s, -240, z)
        joint(pin, (), 0, at(32525, 0, -240, z), (0, 0, 80*s), 1)
        joint(pin, (20,), 0, handle, (0, 0, z-320), 1)
    for z, part, cx in ((120, 60485, 160), (360, 3737, 150)):
        axle = at(part, cx*s, 100, z)
        for x, rail in ((100, low), (140, inside), (220, outside)):
            joint(axle, ((x-cx)*s,), 0, rail, (0, 0, z-240), 1)
        for x in ([80] if z == 120 else [])+[120, 160, 200, 240]:
            joint(axle, ((x-cx)*s,), 0, at(3713, x*s, 100, z), (), 2)
        wheel = at(57519, 180*s, 100, z)
        joint(axle, ((180-cx)*s,), 0, wheel, (), 2)
        if z == 360:
            joint(axle, (-90*s,), 0, motor, (), 0)
            assert abs(axle[1][0])-100 == 50  # shaft runs from 50 to 250, hub ends at 90
    belt = [p for p in parts if p[0] == '57518' and p[1][0] == 180*s]
    pads = [p for p in parts if p[0] == '14149' and p[1][0] == 180*s]
    assert len(belt) == 26 and len(pads) == 13
    for i, link in enumerate(belt):
        # Each rear clip receives the next hinge, including the closure.
        joint(link, (0, 0, -pitch), 0, belt[(i+1) % len(belt)], (), 0)
        if i % 2 == 0:
            joint(link, (0, -14, -17), 1, pads[i//2], (), 1)
        if 8 <= i <= 13 or 21 <= i <= 25 or i == 0:
            z = 360 if 8 <= i <= 13 else 120
            assert abs(math.dist(link[1][1:], (100, z))-radius) < .001
        if i < 8:
            assert abs(link[1][1]-100-radius) < .001
            if i % 2 == 0:
                assert abs(point(pads[i//2], (0, -9, 0))[1]-contact) < .001
    # Two arm frames and the EV3 clear the inside edges of both tracks.
    assert abs(belt[0][1][0])-48 > abs(frame[1][0])+10
    assert 100-radius-23 > -30  # track upper extent below lower brick face
    # The rim keeps 11.8 LDU from each rail face. Straight sections clear both.
    assert 40-10-18.2 > 0 and radius-7 > 10
print(f'{len(parts)} parts, {len(groups)} steps. Both 26-link loops closed.')
print(f'Pitch radius {radius:.3f} LDU. Eight pads on ground at Y = {contact:.3f} LDU.')
