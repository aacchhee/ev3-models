"""Rebuild COR3 with removable controller stays and direct-drive hubs."""
from functools import partial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import part, tilt, black, blue, red, yellow, white, grey, dark

tan, chrome = 19, 383
rows = [
    '0 COR3 - adapted EV3 base',
    '0 Name: model.ldr',
    '0 Author: Brick Studio, after Michael Buss Andersen',
    '0 Original guide (c) 2020 EV3Lessons.com. Redraw CC BY-NC-SA 4.0.',
    '0 https://creativecommons.org/licenses/by-nc-sa/4.0/',
    '0 https://ev3lessons.com/RobotDesigns/instructions/COR3.pdf',
    '0 +Z front, +Y down. See CREDITS.md for changes and stock.',
]
place = partial(part, rows)


def stage(page, label):
    if rows[-1].startswith('1 '):
        rows.append('0 STEP')
    rows.append(f'0 // PDF {page} - {label}')


stage(3, 'Inner rail')
place(32524, grey, 40, -60, -20, 'yXz')
place(6558, blue, 60, -60, -80)
place(6558, blue, 60, -60, -40)
place(6558, blue, 60, -60, -20)
place(2780, black, 50, -60, 0)

stage(3, 'Outer angles')
place(95658, white, 60, 0, 0)
place(32526, white, 60, -60, -20, 'Yxz')
place(32526, white, 80, -60, -80, 'Yxz')

stage(4, 'First T and pins')
place(60484, black, 20, -140, 60, 'yXz')
place(2780, black, 30, -140, 100)
place(2780, black, 30, -140, 80)
place(2780, black, 30, -140, 60)

stage(4, 'First tower')
place(32140, red, 40, -80, 60, 'zXY')
place(32526, grey, 40, -140, 100, 'ZXy')

stage(5, 'Tower mounting')
place(6558, blue, 40, -60, 60)
place(43093, blue, 50, -80, 60, 'XyZ')

stage(5, 'Medium motor')
place(99455, white, 0, -80, 70, 'XyZ')
place(3705, black, 0, -80, 90, 'zYx')
place(32270, black, 0, -80, 80)

stage(6, 'Triangular bracket')
place(99773, grey, -5, -40, 60, 'zxy')
place(99773, grey, 5, -40, 60, 'zxy')
place(4519, grey, 0, -40, 100)
place(3713, grey, 20, -40, 100, 'Zyx')

stage(6, 'Touch pins')
place(60483, black, -20, -40, 100, 'zxy')
place(6558, blue, -20, -20, 60, 'XyZ')
place(60483, black, -20, -20, 80, 'yxZ')
place(32062, red, -30, -20, 80)
place(2780, black, -30, -20, 100)

stage(7, 'Touch sensor')
place(95648, white, -40, -20, 80, 'xYZ')

stage(8, 'Colour spacers')
place(2780, black, 10, -40, 60)
place(2780, black, 10, 0, 60)
place(62462, grey, 30, -40, 60)
place(62462, grey, 30, 0, 60)
place(2780, black, 50, -40, 60)
place(2780, black, 50, 0, 60)

stage(9, 'Colour sensor')
place(95650, white, 60, -20, 60, 'XZY')

stage(9, 'Lock both triangles')
place(4519, grey, 0, -40, 20)

stage(10, 'First side and rear shaft')
place(32073, grey, 0, 0, -160)

stage(12, 'Rear spacers')
place(3713, grey, 20, 0, -160, 'Zyx')
place(3713, grey, 0, 0, -160, 'Zyx')
place(3713, grey, -20, 0, -160, 'Zyx')

stage(13, 'Second rail')
place(32524, grey, -40, -60, -20, 'yXz')
place(6558, blue, -60, -60, -80, 'XyZ')
place(6558, blue, -60, -60, -40, 'XyZ')
place(6558, blue, -60, -60, -20, 'XyZ')
place(2780, black, -50, -60, 0)

stage(14, 'Opposite drive')
place(95658, white, -60, 0, 0)
place(32526, white, -60, -60, -20, 'Yxz')
place(32526, white, -80, -60, -80, 'Yxz')

stage(10, 'Second T and pins')
place(60484, black, -20, -140, 60, 'yXz')
place(2780, black, -30, -140, 100)
place(2780, black, -30, -140, 80)
place(2780, black, -30, -140, 60)

stage(10, 'Second tower')
place(32140, red, -40, -80, 60, 'zXY')
place(32526, grey, -40, -140, 100, 'ZXy')

stage(15, 'Mount second tower')
place(6558, blue, -40, -60, 60, 'XyZ')
place(43093, blue, -50, -80, 60)

stage(17, 'Stopped shaft')
place(32270, black, -20, -80, 100, tilt('Zyx', 45))
place(87083, dark, -48, -80, 100, tilt('xyz', 45))

stage(13, 'Close both sides')
place(94925, grey, -60, -80, 100, tilt('Zyx', 45))

stage(15, 'Transverse output')
place('32123b', yellow, -5, -120, 100, tilt('Zyx', 11.25))
place('32123b', yellow, 5, -120, 100, tilt('Zyx', 11.25))
place(60485, grey, 0, -120, 100, tilt('xyz', 11.25))

stage(16, 'Outer gear pair')
place(94925, grey, -60, -120, 100, tilt('Zyx', 11.25))
place(3713, grey, 60, -120, 100, tilt('Zyx', 11.25))

stage(16, 'Output sleeves')
place(59443, red, -90, -120, 100, tilt('Zyx', 11.25))
place(59443, red, 90, -120, 100, tilt('Zyx', 11.25))

stage(17, 'Front axle pins')
place(43093, blue, -70, -60, 40, 'XyZ')
place(43093, blue, 70, -60, 40)

stage(17, 'Two short arms')
place(32140, red, -80, -60, 40, 'yXz')
place(32140, red, 80, -60, 40, 'Yxz')

stage(18, 'Front support blocks')
place(2780, black, -90, -60, 80)
place(2780, black, -90, -60, 100)
place(42003, dark, -100, -60, 100, 'YZx')
place(2780, black, 90, -60, 80)
place(2780, black, 90, -60, 100)
place(42003, dark, 100, -60, 100, 'YZx')

stage(20, 'Rear anchors')
place(32013, black, -60, 0, -180)
place(6558, blue, -80, 0, -180)
place(2780, black, -90, 0, -140)
place(32013, black, 60, 0, -180)
place(6558, blue, 80, 0, -180, 'XyZ')
place(2780, black, 90, 0, -140)

stage(20, 'Side frames')
place(64179, grey, -140, 0, -140)
place(64179, grey, 140, 0, -140)

stage(22, 'Caster yoke')
place(6536, grey, 0, -10, -200, 'yZX')
place(6558, blue, 0, -10, -220)
place(44809, red, -20, 10, -220, 'Xzy')
place(44809, red, 20, 10, -220, 'xZy')

stage(22, 'Caster cup')
place(2780, black, -20, 10, -210, 'zYx')
place(2780, black, 20, 10, -210, 'zYx')
place(92911, dark, 0, 50, -200, 'xzY')
place(32062, red, 0, 0, -200, 'yxZ')

stage(21, 'Upper blocks')
place(43093, blue, -40, 0, -220, 'Yxz')
place(43093, blue, 40, 0, -220, 'Yxz')
place(32291, black, -40, -10, -220, 'yXz')
place(32291, black, 40, -10, -220, 'yxZ')

stage(21, 'Rear pegs')
place(43093, blue, -60, 0, -210, 'zyX')
place(2780, black, -60, -20, -210, 'zYx')
place(43093, blue, 60, 0, -210, 'zyX')
place(2780, black, 60, -20, -210, 'zYx')

stage(23, 'Install caster')
place(99948, chrome, 0, 50, -200)

stage(25, 'Rear bridge')
place(32073, grey, 0, -100, -220)
place(32014, black, -60, -100, -220, 'zyX')
place(32014, black, 60, -100, -220, 'Zyx')
place(6562, tan, -60, -130, -220, 'yxZ')
place(6562, tan, 60, -130, -220, 'yxZ')

stage(25, 'Bridge pins')
place(6558, blue, -60, -100, -220, 'Zyx')
place(6558, blue, 60, -100, -220, 'Zyx')

stage(25, 'Rear sleeves')
place(62462, grey, -60, -100, -250, 'zYx')
place(62462, grey, 60, -100, -250, 'zYx')
place(2780, black, -60, -100, -270, 'zYx')
place(2780, black, 60, -100, -270, 'zYx')

stage(26, 'Install back frame')
place(64179, grey, 0, -60, -280, 'yzx')

stage(24, 'Bar pins')
place(2780, black, 0, -10, -280, 'yxZ')
place(6558, blue, -40, 0, -280, 'yxZ')
place(6558, blue, 40, 0, -280, 'yxZ')

stage(24, 'Rear bar')
place(41239, grey, 0, 0, -280, 'Zyx')

stage(23, 'Lower corners')
place(43093, blue, -180, 10, -200, 'yxZ')
place(2780, black, -100, 10, -280, 'yxZ')
place(43093, blue, 180, 10, -200, 'yxZ')
place(2780, black, 100, 10, -280, 'yxZ')
place(32009, white, -180, 20, -280, 'zyX')
place(32009, white, 180, 20, -280, 'zYx')

stage(31, 'Button side axle')
place(3707, black, -110, 0, 0)
place(3713, grey, -100, 0, 0, 'Zyx')

stage(31, 'First tyre')
place(56908, grey, -130, 0, 0, 'zyX')
place(41897, black, -130, 0, 0, 'zyX')

stage(31, 'First outer bush')
place(3713, grey, -160, 0, 0, 'zyX')

stage(31, 'Colour side axle')
place(3707, black, 110, 0, 0)
place(3713, grey, 100, 0, 0, 'Zyx')

stage(31, 'Second tyre')
place(56908, grey, 130, 0, 0, 'Zyx')
place(41897, black, 130, 0, 0, 'Zyx')

stage(31, 'Second outer bush')
place(3713, grey, 160, 0, 0, 'Zyx')

stage(27, 'Rail pins')
place(2780, black, -180, 10, -160, 'yxZ')
place(2780, black, -180, 10, -120, 'yxZ')
place(2780, black, 180, 10, -160, 'yxZ')
place(2780, black, 180, 10, -120, 'yxZ')

stage(27, 'Side rails')
place(32524, grey, -180, 20, -120)
place(32524, grey, 180, 20, -120)

stage(27, 'Rail tips')
place(2780, black, -180, 10, -60, 'yxZ')
place(2780, black, 180, 10, -60, 'yxZ')
place(60483, black, -180, 0, -40, 'XyZ')
place(60483, black, 180, 0, -40, 'XyZ')

stage(28, 'Upper post axles')
place(32062, red, -100, -50, 120, 'yxZ')
place(32062, red, 100, -50, 120, 'yxZ')

stage(28, 'Front pillars')
place(32034, black, -100, -20, 120, 'xZy')
place(32034, black, 100, -20, 120, 'xZy')
place(32062, red, -180, 10, -40, 'yxZ')
place(32062, red, -100, 10, 120, 'yxZ')
place(32062, red, 180, 10, -40, 'yxZ')
place(32062, red, 100, 10, 120, 'yxZ')

stage(28, 'Button side bearing')
place(32184, black, -180, 0, 0, 'yzx')
place(43093, blue, -180, 10, -20, 'Yxz')
place(43093, blue, -180, 10, 20, 'Yxz')

stage(28, 'Button side guard')
place(32009, white, -180, 20, 120)

stage(30, 'Colour side bearing')
place(32184, black, 180, 0, 0, 'yzx')
place(43093, blue, 180, 10, -20, 'Yxz')
place(43093, blue, 180, 10, 20, 'Yxz')

stage(30, 'Colour side guard')
place(32009, white, 180, 20, 120, 'XYz')

stage(32, 'Controller')
place(95646, white, 0, -220, -100)

stage(33, 'First upright')
place(2780, black, -90, -100, 0)
place(2780, black, -90, -80, 0)
place(40490, grey, -100, -160, 0, 'zxy')

stage(34, 'First brick clamp')
place(2780, black, -90, -220, -20)
place(2780, black, -90, -180, -20)
place(6558, blue, -100, -200, -20, 'XyZ')
place(32523, black, -100, -200, -20, 'zxy')

stage(34, 'First tie')
place(2780, black, -110, -200, 0)
place(32316, grey, -120, -200, 0, 'yXz')

stage(35, 'Second upright')
place(2780, black, 90, -100, 0)
place(2780, black, 90, -80, 0)
place(40490, grey, 100, -160, 0, 'zxy')

stage(36, 'Second brick clamp')
place(2780, black, 90, -220, -20)
place(2780, black, 90, -180, -20)
place(6558, blue, 100, -200, -20)
place(32523, black, 100, -200, -20, 'zxy')

stage(36, 'Second tie')
place(2780, black, 110, -200, 0)
place(32316, grey, 120, -200, 0, 'yXz')

assert sum(line.startswith('1 ') for line in rows) == 179
Path(__file__).with_name('model.ldr').write_text('\n'.join(rows)+'\n', encoding='utf8', newline='\n')
