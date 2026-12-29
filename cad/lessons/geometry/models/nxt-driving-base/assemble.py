"""Write assembly.ldr, the finished robot. plan.json counts its parts from 1. Needs only the standard library."""
from collections import Counter
from pathlib import Path
from functools import partial
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import part as add, black, blue, yellow, grey, dark, outer_bearing

light, white, tan = 151, 15, 19  # Housings and axle pins as the PDF colours them
rows = ['0 NXT Driving Base - finished robot',
        '0 Name: assembly.ldr', '0 Author: Brick Studio, after Muhannad Al-Khodari / roboticarena.net',
        '0 Original design (c) 2020 EV3Lessons.com. Adaptation CC BY-NC-SA 4.0.',
        '0 https://creativecommons.org/licenses/by-nc-sa/4.0/',
        '0 https://ev3lessons.com/RobotDesigns/instructions/NXTBase.pdf',
        '0 See CREDITS.md for placement assumptions. +Z front, +Y down.']
part = partial(add, rows)


def stage(label):
    if rows[-1].startswith('1 '):
        rows.append('0 STEP')
    rows.append('0 // ' + label)


# The author starts with the right side (+X, seen from behind the robot).
for s, pages in ((1, '1-7'), (-1, '10-15')):
    out = 'xyz' if s == 1 else 'XyZ'
    stage('Pages ' + pages + ' - hub and upright')
    part(53787, light, s*60, 0, 0, 'XYz')
    part(3707, black, s*110, 0, 0)
    part(6558, blue, s*80, -40, -60, out)
    part(2780, black, s*70, -40, -20)
    part(3705, black, s*80, -40, -40)
    # The cross hole at the end of the beam sits on the 4L axle. The blue pin passes behind the beam.
    part(6629, dark, s*80, -40, -40, 'yXz')
    part(32009, dark, s*100, -40, 0, 'ZXy')
    for x in (45,115):
        part('32123a', yellow, s*x, -40, -40, 'Zyx')

    stage('Pages ' + pages + ' - axle support and front arm')
    part(32526, dark, s*100, 40, 0, 'zXY')
    outer_bearing(part, s)
    part(2780, black, s*110, 20, 0)
    for z in (0,20,40):
        part(2780, black, s*90, -40, z)
    part(6629, dark, s*60, 8, 196, 'YXZ')
    part(2780, black, s*70, -24, 72)
    part(2780, black, s*70, -8, 84)
    part(32209, dark, s*107, 8, 196, out)  # The stop rests on the outer face of the arm.
    if s == 1:
        stage('Pages 8-9 - axle bridge, shown at final insertion depth')
        part(32034, black, 0, -40, -80, 'Zyx')
        for side in (1,-1):
            part(4519, grey, side*40, -40, -80)
            part(59443, black, side*70, -40, -80, 'Zyx')
            part(4519, grey, side*100, -40, -80)

stage('Pages 16-18 - join the motors and fit the rear tie')
part(40490, dark, 0, 0, -220, 'yzx')
for s in (-1,1):
    for x in (40,60):  # Second, third, seventh and eighth holes of the beam
        part(2780, black, s*x, 0, -210, 'Zyx')
    part(43093, blue, s*90, -200, 0, 'xyz' if s == 1 else 'XyZ')
    part(2780, black, s*90, -160, 0)

stage('Page 19 - wheels and retaining levers')
for s in (-1,1):
    # 2 mm between hub and beam keep the tyre 1.2 mm off the yellow half bush.
    part(56145, grey, s*155, 0, 0, 'Zyx' if s == 1 else 'zyX')
    part(55976, black, s*155, 0, 0, 'Zyx')
    # The lever rests on the side of the tyre, 2.8 mm outside the edge of the rim. The axle ends 3 mm inside its cross hole.
    # The left peg points forwards and the right peg backwards, as drawn.
    part('33299b', grey, s*187, 0, 0, 'yxZ' if s == 1 else 'yXz')

# Page 20 has an NXT brick. The EV3 brick sits on the same four pins, here with its rechargeable battery.
stage('EV3 brick, ports A to D forward')
part('95646c01', white, 0, -200, -80)

stage('Pages 21-24 - rear rollers')
for s in (-1,1):
    # Two pins in the second and third low side holes, counted from the front.
    part(32140, dark, s*100, 20, -140, 'yxZ')
    for z in (-160,-180):
        part(2780, black, s*90, 20, z)
    part(3749, tan, s*110, 40, -200, 'xyz' if s == 1 else 'XyZ')
    part('4185a', grey, s*115, 40, -200, 'Zyx')

# The two hubs are part of the motor shortcuts. The cables are in plan.json.
# Page 25 by part family, with the EV3 brick instead of the NXT. The 4L upright axles and 8L wheel axles are distinct.
expected = Counter({
    '3749': 2, '43093': 2, '6558': 2, '32123a': 4, '3705': 2, '95646c01': 1,
    '59443': 2, '55976': 2, '32034': 1, '3707': 2, '2780': 26, '33299b': 2,
    '56145': 2, '4185a': 2, '4519': 4, '6629': 4, '53787': 2, '40490': 1,
    '32009': 2, '32523': 2, '32140': 2, '32526': 2, '32209': 2,
})
parts = [row.split() for row in rows if row.startswith('1 ')]
counts = Counter(fields[-1].removesuffix('.dat') for fields in parts)
assert counts == expected, (expected-counts, counts-expected)
# Check the three upper motor holes and separate transverse bridge, pages 1, 9 and 10.
for pid, depth in [('2780', -20), ('3705', -40), ('32123a', -40),
                   ('6558', -60), ('4519', -80), ('59443', -80), ('32034', -80)]:
    actual = [int(p[4]) for p in parts if p[-1] == pid+'.dat' and p[3] == '-40'
              and (pid != '2780' or abs(int(p[2])) == 70)]
    assert actual == [depth] * (2 if pid == '2780' else expected[pid]), (pid,actual)
Path(__file__).with_name('assembly.ldr').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
print(sum(row.startswith('1 ') for row in rows), 'part placements')
