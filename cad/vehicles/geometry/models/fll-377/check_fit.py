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


assert len(parts) == 101
brick = at(95646, 0, 0, 0)
sensor = at(95652, 40, 20, -160)
ball = at(99948, 0, 180, -160)
socket = at(92911, *ball[1])
upper = at(11954, 0, 80, -200)
lower = at(11954, 0, 100, -200)
for s in (-1, 1):
    arch = at(32009, s*100, -80, -60)
    low = at(32525, s*100, 80, -60)
    upright = at(40490, s*120, 80, -60)
    motor = at(95658, s*80, 120, 140)
    rear = at(32526, s*120, -80, 60)
    for z in (0, 40):
        for y, rail, offset in ((-80, arch, -60-z), (80, low, 60+z)):
            peg = at(2780, 90*s, y, z)
            joint(peg, (-10*s,), 0, brick, (80*s, z, -y), 0)
            joint(peg, (10*s,), 0, rail, (0, 0, offset), 1)
    for y, rail, offset in ((0, arch, 80), (80, low, 0)):
        peg = at(43093 if y == 0 else 2780, s*110, y, -60)
        cross = 10 if y == 0 else -10*s
        joint(peg, (cross,), 0, rail, (offset, 0, 0), 1)
        joint(peg, (-cross,), 0, upright, (0, 0, y-80), 1)
    for z in (60, 100):
        peg = at(43093 if z == 100 else 2780, s*110, -80, z)
        cross = 10 if z == 100 else -10*s
        joint(peg, (cross,), 0, arch, (0, 0, -60-z), 1)
        joint(peg, (-cross,), 0, rear, (0, 0, z-60), 1)
    for y in (-60, -40):
        peg = at(43093 if y == -40 else 2780, s*110, y, 140)
        cross = 10 if y == -40 else -10*s
        joint(peg, (cross,), 0, motor, (20*s, 0, y-120), 0)
        joint(peg, (-cross,), 0, rear, (y+80, 0, 80), 1)
    for z in (160, 240):
        bridge = at(32525, 0, -100, z)
        for x in (s*60, s*100):
            peg = at(2780, x, -90, z)
            joint(peg, (-10,), 0, bridge, (0, 0, x), 1)
            joint(peg, (10,), 0, motor, (x-s*80, 140-z, -200), 2)
    axle = at(44294, s*120, 120, 140)
    wheel = at(56908, s*160, 120, 140)
    joint(motor, (), 0, axle, (-40*s,), 0)
    joint(wheel, (), 2, axle, (40*s,), 0)
    joint(wheel, (), 2, at(41897, *wheel[1]), (), 2)
    for x in (120, 135, 185):
        joint(axle, ((x-120)*s,), 0, at(3713 if x == 120 else '32123b', s*x, 120, 140), (), 2)
    # Full hub circle behind the rechargeable battery, which is 18 deeper. Upper tie and angle beam above the tyre.
    assert motor[1][2] - 29 > 90 + 18
    assert wheel[1][1] - 70 > rear[1][1]+40+9
    nose = at(32526, s*120, 160, -200)
    bottom = at(40490, s*100, 160, -120)
    for z, vertical in ((-200, nose), (-60, upright)):
        peg = at(2780, s*110, 160, z)
        joint(peg, (10*s,), 0, vertical, (() if z == -200 else (0, 0, 80)), 1)
        joint(peg, (-10*s,), 0, bottom, (0, 0, z+120), 1)
    # Cable axle through the last hole of both lower rails, locked outside.
    keeper = at(3708, 0, 160, -40)
    joint(keeper, (s*100,), 0, bottom, (0, 0, 80), 1)
    joint(keeper, (s*115,), 0, at('32123b', s*115, 160, -40), (), 2)
    peg = at(2780, s*110, 80, -160)
    joint(peg, (10*s,), 0, nose, (40, 0, 80), 1)
    joint(peg, (-10*s,), 0, low, (0, 0, -100), 1)
    for panel, y, v in ((upper, 80, -1), (lower, 100, 1)):
        peg = at(2780, s*110, y, -200)
        joint(peg, (-10*s,), 0, panel, (0, 0, 100*s*v), 2)
        joint(peg, (10*s,), 0, nose, (0, 0, 160-y), 1)
        cross = at(40490, 0, y+40*v, -180)
        spacer = at(32523, s*60, y+40*v, -200)
        for x in (s*40, s*80):
            pin = at(6558, x, y+40*v, -200)
            joint(pin, (-20,), 0, panel, (-20, -40, x*v), 0)
            joint(pin, (), 0, spacer, (0, 0, x-60*s), 1)
            joint(pin, (20,), 0, cross, (0, 0, x), 1)
    pin = at(2780, s*40, 90, -200)
    joint(pin, (-10,), 0, upper, (0, 0, -s*40), 1)
    joint(pin, (10,), 0, lower, (0, 0, s*40), 1)
    pin = at(2780, s*20, 140, -170)
    joint(pin, (-10,), 0, at(40490, 0, 140, -180), (0, 0, 20*s), 1)
    joint(pin, (10,), 0, socket, (20*s, 0, 40), 1)

for x in (20, 60):
    pin = at(6558, x, 40, -160)
    joint(pin, (-20,), 0, at(40490, 0, 40, -180), (0, 0, x), 1)
    for z in (-160, -140):
        block = at(6536, x, 20, z)
        axle = at(4519, 40, 20, z)
        joint(pin, (z+160,), 0, block, (0, 20), 2)
        joint(axle, (x-40,), 0, block, (), 0)
        joint(axle, (), 0, sensor, (0, 0, z+160), 0)
# Both centre rays clear the foremost panel. No cone model or cable simulation.
for x in (-40, 40):
    eye = point(sensor, (x, -40, -71))
    assert eye[2] < upper[1][2]-30 and eye[1]+29 < upper[1][1]-49
# Room for the 11 or 12 LDU thick sensor cable between brick (y 139) and cable axle (radius 6).
assert keeper[1][1]-6-139 >= 14
pitch = math.atan2(60, 300)-math.asin((70-22.5)/math.hypot(300, 60))
assert abs(60*math.cos(pitch)-300*math.sin(pitch)+22.5-70) < .001
print(f'{len(parts)} parts, {len(groups)} steps, contact pitch {math.degrees(pitch):.2f} deg')
print('Both ultrasonic centres clear the nose. Wheel and ball contacts share a plane.')
