"""Recreate Seesaw from the illustrated instructions. Python 3.10+, no network."""
from math import cos, sin, radians
from pathlib import Path
import json


def basis(code):
    """Local axes expressed in world coordinates, capitals point backwards."""
    return sum(zip(*[[(1 if k.islower() else -1) * int(k.lower() == c)
                      for c in 'xyz'] for k in code]), ())


def tilt(code, degrees):
    """Rotate around the X axis."""
    c, s = cos(radians(degrees)), sin(radians(degrees))
    m = basis(code)
    return (*m[:3], *(c*a - s*b for a, b in zip(m[3:6], m[6:])),
            *(s*a + c*b for a, b in zip(m[3:6], m[6:])))


def part(number, color, x, y, z, orientation='xyz'):
    matrix = basis(orientation) if isinstance(orientation, str) else orientation
    a, b, c, d, e, f, g, h, i = matrix
    assert abs(a*(e*i-f*h) + b*(f*g-d*i) + c*(d*h-e*g) - 1) < 1e-7, (number, orientation)
    values = ' '.join(f'{v:.6f}'.rstrip('0').rstrip('.') if abs(v) > 1e-6 else '0'
                      for v in (x, y, z, *matrix))
    line = f'1 {color} {values} {number}.dat'
    assert line not in rows
    rows.append(line)


def stage(page, caption, eye):
    if steps:
        rows.append('0 STEP')
    rows.append(f'0 // Page {page}. {caption}')
    steps.append((page, eye))


black, blue, green, red, yellow, white, tan, grey = 0, 1, 2, 4, 14, 15, 19, 71
rows = ['0 Seesaw - reconstructed reference assembly',
        '0 Name: model.ldr', '0 Author: Brick Studio, after Young-jun Yi, Funers / JUNA Studio',
        '0 Original design (c) 2020 EV3Lessons.com. Adaptation CC BY-NC-SA 4.0.',
        '0 https://creativecommons.org/licenses/by-nc-sa/4.0/',
        '0 https://ev3lessons.com/RobotDesigns/instructions/Seesaw.pdf',
        '0 See CREDITS.md for placement assumptions. +Y down.']
steps = []

rotation = 'xyz'
origin = (0, 0, 0)


def place(number, color, x, y, z, orientation='xyz'):
    # A quarter-turn about the centre gives each of the four radial directions.
    r = basis(rotation)
    m = basis(orientation) if isinstance(orientation, str) else orientation
    rot = tuple(sum(r[3*i+k]*m[3*k+j] for k in range(3)) for i in range(3) for j in range(3))
    pos = tuple(origin[i] + sum(r[3*i+k]*p for k, p in enumerate((x, y, z))) for i in range(3))
    part(number, color, *pos, rot)



left = [1, -.56, .92]
back_view = [1, -.5, -.9]
whole = [1, -.42, .5]
right = [-1, -.53, -.85]
# The hub turns freely, so the legs may rest at any angle. The PDF draws 9.6 degrees,
# where the knee caps touch the forearms. At 12 degrees they pass each other.
link_angle = -12


def along(distance):
    """Offset (down, forward) of a point on a leg link, measured from its first hole."""
    return distance*sin(radians(-link_angle)), distance*cos(radians(link_angle))


def frame():
    p = place
    # The hub is turned so that its centre and one round hole lie along the lower link.
    p('99550c01', white, 0, 0, 0, 'xZy')
    p('99617c01', red, 0, 0, 0, tilt('xZy', link_angle))
    p(32009, grey, -20, 60, 60, 'zxy')
    for y in (-80, -40, 0, 20):
        p(6558, blue, 0, y, 60)
    for z in (100, 120):
        p(6558, blue, 0, 60, z)
    p(32009, white, 0, 60, 60, 'Yxz')
    p(32278, white, 0, 60, 200, 'yXz')


def back():
    p = place
    p(32009, grey, 20, 60, 60, 'zxy')
    for s in (-1, 1):
        for y in (-180, -140):
            p(2780, black, 30*s, y, 0)
        p(40490, grey, 40*s, -100, 0, 'zxy')
        # The author's page shows the upper pin at -120. There the arm is 5.4 LDU too short, see CREDITS.md.
        for y in (-100, -60):
            p(3673, grey, 50*s, y, 0)
        # Cross end in the hub centre, round end out. Long pin one hole along the link, its collar against the hub.
        p(43093, blue, 30*s, 0, 0, tilt('XyZ' if s == 1 else 'xyz', link_angle))
        p(6558, blue, 40*s, *along(20), 'xyz' if s == 1 else 'XyZ')


def links():
    p = place
    slope = tilt('yXz', link_angle)
    drop, reach = along(120)
    for s in (-1, 1):
        # Lower link next to the hub, upper link and upright one layer further out.
        p(32524, grey, 40*s, *along(60), slope)
        p(32524, grey, 60*s, drop/2-60, reach/2, slope)
        p(3673, grey, 50*s, drop, reach)
        p(3673, grey, 70*s, drop-60, reach)
        p(2780, black, 50*s, *along(80))
        p(32524, grey, 60*s, drop+20, reach, 'zxy')
        for y in (-40, -20, 20, 80):
            p(2780, black, 70*s, drop+y, reach)


def feet():
    p = place
    drop, reach = along(120)
    for s in (-1, 1):
        # The five-hole beam sits on the long blue pin and the black pin of the lower link.
        p(32316, grey, 60*s, *along(40), tilt('yXz', link_angle))
        p(32523, grey, 80*s, drop-40, reach, 'zxy')
        p(32526, grey, 80*s, drop+20, reach, 'zxy')
        for z in (0, 40):
            p(2780, black, 70*s, drop+100, reach+z)
        p(32523, grey, 60*s, drop+100, reach+20, 'yXz')


def grip():
    p = place
    for z in (160, 200):
        p(6558, blue, 0, 60, z)
    for s in (-1, 1):
        p(32526, grey, s*20, -20, 160, 'zxy')
    p(32073, grey, 0, -20, 160)
    p(3713, grey, 0, -20, 160, 'Zyx')
    # From the upper pin to the grip is 178.9 LDU. The arm is 120 + 63.2 long, so it closes with
    # these two angles and the elbow up. With the elbow down the legs would meet the arm sooner.
    upper, fore, elbow = 17.5316, 25.4622, (-63.8523, 114.42615)
    for s in (-1, 1):
        p(59443, red, s*50, -20, 160, 'Zyx')
        p(43093, blue, s*70, -20, 160, 'XyZ' if s == 1 else 'xyz')
        p(32524, grey, s*60, -100+60*sin(radians(upper)), 60*cos(radians(upper)), tilt('yXz', -upper))
        p(3749, tan, s*70, *elbow, tilt('xyz' if s == 1 else 'XyZ', -fore))
        p(32140, grey, s*80, *elbow, tilt('yXz', -fore))


origin = (0, 0, -500)
stage(2, 'First motor, one side stay and the white beams.', left)
frame()
stage(3, 'Second stay, back beams and hub pins.', back_view)
back()
stage(4, 'Leg links and uprights.', left)
links()
stage(5, 'Outer link beams, knees and feet.', left)
feet()
stage(7, 'Grip and arms.', left)
grip()
origin, rotation = (0, 0, 500), 'XyZ'
stage(8, 'Second rider faces the first.', right)
for unit in (frame, back, links, feet, grip):
    unit()

stage(9, 'Splice the three main rails.', whole)
part(32278, white, 0, 60, 0, 'yXz')
for t in (-1, 1):
    for s in (-1, 1):
        part(32316, grey, 20*s, 60, 140*t, 'yXz')
    for z in (100, 140, 160, 180):
        part(6558, blue, 0, 60, z*t)
    part(32073, grey, 0, 60, t*120)

stage(10, 'Fit both EV3 supports.', whole)
for t in (-1, 1):
    for s in (-1, 1):
        part(32013, black, s*60, 60, t*120, 'yzx' if s == 1 else 'YzX')
        part(6558, blue, s*60, 40, t*120, 'Yxz')
    part(32524, grey, 0, 40, t*120, 'Zyx')
stage(11, 'Centre the EV3.', whole)
part(95646, white, 0, -60, 0, 'XyZ')

stage(12, 'Build the pivot and white base.', [1, -.62, .7])
part(32278, white, 0, 220, 0, 'yXz')
for s in (-1, 1):
    # Seen from the near side (s = 1), the near foot points left and the far foot right.
    part(32009, white, 20*s, 220, 0, 'ZXy' if s == 1 else 'zxy')
    # The last foot hole is a cross hole: the cross end of the blue pin goes in it.
    part(43093, blue, 10*s, 220, -80*s, 'xyz' if s == 1 else 'XyZ')
    part(6558, blue, 20*s, 220, -40*s, 'XyZ' if s == 1 else 'xyz')
    part(48989, grey, 20*s, 220, 120*s, 'yzx')
    part(32278, white, 40*s, 220, 0, 'yXz')

stage(13, 'Fit the side frames.', [1, -.36, .59])
for s in (-1, 1):
    for z in (-100, 80):
        part(2780, black, 50*s, 220, z*s)
    part(64178, grey, 100*s, 220, 0)

stage(14, 'Join stand to beam with the pivot axle.', [1, -.12, .5])
part(32073, grey, 0, 60, 0)
for s in (-1, 1):
    part(3713, grey, 40*s, 60, 0, 'Zyx')

Path(__file__).with_name('model.ldr').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
captions = json.loads(Path(__file__).with_name('steps.json').read_text(encoding='utf-8'))
assert len(captions) == len(steps)
for note, (page, eye) in zip(captions, steps):
    assert (note['page'], note['eye']) == (page, eye) and len(note['text']) == 4
