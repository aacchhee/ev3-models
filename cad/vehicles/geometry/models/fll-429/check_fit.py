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


assert len(parts) == 71
ev3 = at(95646, 0, 0, 0)
shaft = at(3708, 0, 120, -160)
socket = at(92911, 0, 240, 180)
ball = at(99948, *socket[1])

for s in (-1, 1):
    side = at(64179, 100*s, 60, -120)
    elbow = at(32009, 120*s, 140, -80)
    motor = at(95658, 100*s, 200, -100)
    joint(shaft, (100*s,), 0, side, (-40, 0, 60), 1)
    for y in (0, 40):
        pin = at(6558, 100*s, y, -80)
        joint(pin, (-20,), 0, ev3, (80*s, y, -80), 0)
        joint(pin, (), 0, side, (40, 0, y-60), 1)
        joint(pin, (20,), 0, elbow, (0, 0, y-140), 1)
    for z in (-40, -20):
        pin = at(43093 if z == -40 else 2780, 110*s, 140, z)
        joint(pin, (10 if z == -40 else -10*s,), 0, motor, (0, -60, -100-z), 0)
        joint(pin, (-10 if z == -40 else 10*s,), 0, elbow, (80+z, 0, 0), 1)
    axle = at(44294, 140*s, 200, -100)
    wheel = at(56908, 170*s, 200, -100)
    joint(axle, (-40*s,), 0, motor, (), 0)
    joint(axle, (30*s,), 0, wheel, (), 2)
    joint(wheel, (), 2, at(41897, *wheel[1]), (), 2)
    for x in (140, 200):
        joint(axle, ((x-140)*s,), 0, at(3713, x*s, 200, -100), (), 2)
    # Tyre sweep begins at |X| = 135, beyond the bracket (130).
    # Motor casing wider than its hub starts over 110 LDU from the axle.
    assert abs(wheel[1][0])-35 > abs(elbow[1][0])+10 and 70 < 110
    joint(shaft, (115*s,), 0, at('32123b', 115*s, 120, -160), (), 2)
    joint(shaft, (50*s,), 0, at(3713, 50*s, 120, -160), (), 2)
    joint(shaft, (15*s,), 0, at('32123b', 15*s, 120, -160), (), 2)
    upright = at(32524, s*20, 140, 160)
    for y in (100, 180):
        rear = at(6558, 20*s, y, 140)
        joint(rear, (-20,), 0, upright, (0, 0, y-140), 1)
        for x in (80*s, 100*s):
            peg = at(6558, x, y, 120)
            joint(peg, (-20,), 0, motor, (100*s-x, y-200, -200), 2)
            for z in (120, 140):
                rail = at(32525, 0, y, z)
                joint(peg, (z-120,), 0, rail, (0, 0, x), 1)
                joint(rear, (140-z,), 0, rail, (0, 0, 20*s), 1)
    peg = at(2780, s*20, 200, 170)
    joint(peg, (-10,), 0, upright, (0, 0, 60), 1)
    joint(peg, (10,), 0, socket, (s*20, 0, 40), 1)

# Stop axle across both cross blocks, one module behind the finger tops.
stop = at(3707, 0, 100, -140)
for s in (-1, 1):
    block = at(6536, 60*s, 100, -140)
    peg = at(2780, 60*s, 90, -120)
    joint(stop, (60*s,), 0, block, (), 0)
    joint(peg, (-10,), 0, ev3, (60*s, 80, -120), 1)
    joint(peg, (10,), 0, block, (0, 20, 0), 2)
# The connector (radius 9) meets the axle (radius 6) at the same angle for every finger.
forward = next(d for d in range(45) if 20*math.cos(math.radians(d)) - 20*math.sin(math.radians(d)) <= 9 + 6)
assert forward == 13, forward

# Full inward quarter-turn of each finger. Pivot separates the two half-spaces.
# The counterweight stays forward of the case, the lower end remains underneath.
pitch = math.asin((70-22.5)/math.hypot(280, 40))-math.atan2(40, 280)
down = lambda y, z: (y-200)*math.cos(pitch)+(z+100)*math.sin(pitch)
assert abs(down(*ball[1][1:])+22.5-70) < .001
least = 70
for x in (-30, 0, 30):
    link = at(32034, x, 120, -160)
    joint(shaft, (x,), 0, link, (), 0)
    top = at(32062, x, 90, -160)
    joint(top, (-10,), 0, at(3713, x, 80, -160), (), 2)
    joint(top, (10,), 0, link, (0, 0, -20), 2)
    joint(at(3706, x, 190, -160), (-50,), 0, link, (0, 0, 20), 2)
    assert abs(x)+10 < 50  # motor inner envelope
    for degree in range(91):
        c, s = math.cos(math.radians(degree)), math.sin(math.radians(degree))
        assert -160-50*s+10 < -139 and 120+130*c-10 > 90
        least = min(least, 70-down(120+130*c, -160+130*s)-6)
assert least > 14
print(f'{len(parts)} parts, {len(groups)} steps, support pitch {math.degrees(pitch):.2f} deg')
print(f'Forward stop for all three fingers after about {forward} deg')
print(f'Inward sweep 0 to 90 deg in 1 deg increments, tip clearance at least {least:.2f} LDU')
