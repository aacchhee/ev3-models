"""Rebuild the independent LDraw assembly. Requires only the Python standard library."""
from pathlib import Path


def basis(code):
    """Local axes in world coordinates. Uppercase denotes a negative direction."""
    return sum(zip(*[[(1 if k.islower() else -1) * int(k.lower() == c)
                      for c in 'xyz'] for k in code]), ())


def part(number, color, x, y, z, orientation='xyz'):
    m = basis(orientation) if isinstance(orientation, str) else orientation
    a, b, c, d, e, f, g, h, i = m
    assert abs(a*(e*i-f*h) + b*(f*g-d*i) + c*(d*h-e*g) - 1) < 1e-7, (number, orientation)
    values = ' '.join(f'{v:.6f}'.rstrip('0').rstrip('.') if abs(v) > 1e-6 else '0'
                      for v in (x, y, z, *m))
    line = f'1 {color} {values} {number}.dat'
    assert line not in rows
    rows.append(line)


def stage(title):
    if any(r.startswith('1 ') for r in rows):
        rows.append('0 STEP')
    rows.append('0 ' + title)


black, blue, red, yellow, white, orange, grey, dark = 0, 1, 4, 14, 15, 25, 71, 72
rows = ['0 SamBot',
        '0 Name: model.ldr', '0 Author: Brick Studio, after Anderson Harayashiki Moreira',
        '0 Original design (c) 2020 EV3Lessons.com. Adaptation CC BY-NC-SA 4.0.',
        '0 https://creativecommons.org/licenses/by-nc-sa/4.0/',
        '0 https://ev3lessons.com/RobotDesigns/instructions/SamBot.pdf',
        '0 See CREDITS.md for placement assumptions. +Z front, +Y down.']

stage('Pages 2-5. Large motors and rear frames')
part(95658, white, 0, 0, 0, 'xZy')
for s in (-1, 1):
    for y in (-180, -140):
        part(2780, black, 30*s, y, 0)
    part(95658, white, 100*s, 0, 0, 'xZy')
    for y in (-180, -140):
        part(6558, blue, 140*s, y, 0, 'xyz' if s == 1 else 'XyZ')
    part(32523, blue, 140*s, -160, 0, 'zxy')
    part(64179, grey, 100*s, -160, 0, 'yzx')

stage('Pages 6-10. Crossbar and lower frames')
for x in (-120, -80, -20, 20, 80, 120):
    part(2780, black, x, -210, 20, 'yXz')
part(41239, grey, 0, -220, 20, 'Zyx')
for x in (-100, 0, 100):
    for y in (-80, -40):
        part(6558, blue, x+20*(x//100), y, 60, 'xyz' if x >= 0 else 'XyZ')
for s in (-1, 1):
    part(32526, grey, 120*s, -40, 140, 'YXZ')
    part(64179, grey, 80*s, -60, 60, 'yzx')

stage('Pages 11-12. First front beam')
for x in (-140, -20, 20, 140):
    part(2780, black, x, -100, 70, 'zyX')
part(32278, grey, 0, -100, 80, 'yzx')

stage('Pages 13-14. Second front beam')
for x in (-120, 120):
    part(2780, black, x, -100, 90, 'zyX')
part(32278, grey, 0, -100, 100, 'yzx')

stage('Pages 15-19. Two fork supports')
# The collar of each 3L pin in this stage lies on the outer face, so one hole length stays exposed.
for s in (-1, 1):
    for z in (80, 140):
        part(6558, blue, 120*s, -40, z, 'XyZ' if s == 1 else 'xyz')
    part(6558, blue, 40*s, -100, 100, 'Zyx')
    part(32526, grey, 100*s, -40, 80, 'yXz')
    part(48989, grey, 120*s, -20, 160, 'Zyx')
    part(32526, grey, 140*s, -40, 80, 'yXz')
    part(2780, black, 120*s, -40, 170, 'zyX')
    part(6558, blue, 120*s, 0, 160, 'Zyx')

stage('Pages 20-25. Projecting frame and paired T brackets')
part(64178, grey, 0, -100, 160, 'Zyx')
for s in (-1, 1):
    for z in (140, 180):
        part(6558, blue, 80*s, -100, z, 'xyz' if s == 1 else 'XyZ')
    part(60484, black, 80*s, -140, 160, 'zxy')
    part(60484, black, 100*s, -60, 160, 'zXY')
    part(48989, grey, 120*s, -80, 160, 'Zyx')
    part(32526, grey, 140*s, -60, 80, 'Yxz')

stage('Pages 26-29. Side braces and uprights')
for s in (-1, 1):
    out = 'xyz' if s == 1 else 'XyZ'
    part(32140, grey, 160*s, -60, 60, 'yXz')
    part(43093, blue, 150*s, -60, 60, out)
    for y, z in [(-60, 80), (-60, 120), (-40, 120), (-80, 160), (-20, 160)]:
        part(2780, black, 150*s, y, z)
    part(32524, grey, 160*s, -40, 160, 'zxy')

for s in (1, -1):
    stage('Page 30. First bent arm' if s == 1 else 'Pages 31-32. Tilted controller and second arm')
    if s == -1:
        # Page 31 seats the EV3 on the first arm. The short bent leg sets the screen angle:
        # move the black pin beside the blue tip. The blue tip now goes into hole 2.
        # This shifts the EV3 by (0, -12, 16), clearing the battery shown on page 37.
        part('95646c01', white, 0, -332, 176, (-1, 0, 0, 0, .6, -.8, 0, -.8, -.6))
    out = 'xyz' if s == 1 else 'XyZ'
    part(6629, black, 100*s, -120, 160, 'zXY')
    part(43093, blue, 90*s, -120, 160, out)
    # The end cross hole is square to the short leg, which rises 24 LDU over 32 LDU.
    part(43093, blue, 90*s, -256, 208, (s, 0, 0, 0, -.6, -.8*s, 0, .8, -.6*s))
    for y, z in [(-140, 160), (-244, 192)]:
        part(2780, black, 90*s, y, z)

stage('Pages 33-36. Scoop made with eight brick separators')
part(3703, grey, 0, 10, 180, 'XYz')
for x in range(-140, 141, 40):
    part(96874, orange, x, -14, 180, 'XYz')
part(3703, grey, 0, -30, 180, 'XYz')

stage('Pages 37-40. Reinforced underside')
part(3703, grey, 0, 10, 140, 'XYz')
for x in (-140, 140):
    part(2780, black, x, 0, 130, 'zyX')
part(3703, grey, 0, 10, 120, 'XYz')
for x in (-100, -40, 40, 100):
    part(3020, grey, x, 18, 150, 'ZYX')

stage('Pages 41-43. Three weights and baseplate')
part('73090b', black, 0, -30, 90, 'XYz')
for x in (-60, 60):
    part('73090b', black, x, 18, 90, 'XYz')
part(3028, grey, 0, 26, 130, 'XYz')

stage('Page 44. Two axles of different length')
# Each axle ends level with a hub face, and 40 LDU stand out for the wheel.
# The black axle joins the middle and the left motor. The grey axle turns the right wheel alone.
part(32073, grey, 120, 0, 0)
part(3737, black, -70, 0, 0)

stage('Page 45. Wheels')
for s in (-1, 1):
    for piece in (56145, 55978):
        part(piece, black, s*150, 0, 0, 'Zyx' if s == 1 else 'zyX')

stage('Pages 46-49. Vertical ultrasonic sensors')
for s in (-1, 1):
    for x in (100, 120):
        part(2780, black, s*x, -210, 100, 'yXz')
    part(32140, grey, 120*s, -220, 160, 'XyZ' if s == 1 else 'xYZ')
    part(43093, blue, 120*s, -210, 160, 'Yxz')
    part(2780, black, 120*s, -210, 120, 'yXz')
    part(95652, white, 120*s, -200, 140, 'YXZ' if s == 1 else 'yxZ')

stage('Page 50. Touch sensor beside the screen')
# Page 50 inset: the short end of each 3L pin sits in the sensor, the long end crosses the beam.
for z in (-80, -40):
    part(6558, blue, -100, -332+.8*z, 176+.6*z, 'xyz')
part(32523, grey, -100, -380, 140, (0, -1, 0, .6, 0, .8, -.8, 0, .6))
# PDF page 50 shows both long pins through the sensor's outer mounting holes.
part(95648, white, -120, -380, 140, (1, 0, 0, 0, .6, .8, 0, -.8, .6))

# Preserve the original placement identifiers in the same order as the plan.
tagged = []
part_id = 0
for row in rows:
    if row.startswith('1 '):
        part_id += 1
        tagged.append(f'0 !BRICKSTUDIO ID {part_id}')
    tagged.append(row)
rows = tagged
Path(__file__).with_name('model.ldr').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
print(sum(row.startswith('1 ') for row in rows), 'part placements')
