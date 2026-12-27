"""Convert the published DroidJR.lxf, then correct it to the printed DroidJR.pdf.

The LXF and the PDF are two versions of the same robot. A student builds from the
PDF, so wherever they differ the PDF decides. correct() lists every change with its page.
"""
from math import cos, sin
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
AXES = [1,0,0, 0,-1,0, 0,0,-1]


def mul(a, b):
    return [sum(a[i*3+k]*b[j+3*k] for k in range(3)) for i in range(3) for j in range(3)]


def rot(a, v):
    return [sum(a[i*3+k]*v[k] for k in range(3)) for i in range(3)]


def convert(folder):
    """All 150 part references of the LXF as {refID: (part, colour, position, matrix)}."""
    sys.path.insert(0, str(HERE.parents[2]))
    import prepare
    prepare.BUILD = Path(folder).resolve()
    prepare.PINS['DroidJR.lxf'] = 'F6E3802EF2E7A2C3B3532A980F3A7B43D779FCC090669565459CE66E3BE69F3F'
    mapping = ET.parse(prepare.source('ldraw.xml'))
    aliases = {b.get('lego'): b.get('ldraw').removesuffix('.dat') for b in mapping.iter('Brick')}
    colours = {m.get('lego'): int(m.get('ldraw')) for m in mapping.iter('Material')}
    transforms = {t.get('ldraw').removesuffix('.dat'): [
        float(t.get(k)) for k in 'tx ty tz ax ay az angle'.split()
    ] for t in mapping.iter('Transformation')}

    def place(part):
        ref = int(part.get('refID'))
        design = part.get('designID')
        material = part.get('materials').split(',')[0]
        frame = list(map(float, part.find('Bone').get('transformation').split(',')))
        mapped = aliases.get(design, design)
        tx, ty, tz, x, y, z, angle = transforms[mapped]
        c, s = cos(-angle), sin(-angle)
        t = 1-c
        matrix = mul([frame[i%3*3+i//3] for i in range(9)], [
            c+x*x*t, x*y*t-z*s, x*z*t+y*s,
            x*y*t+z*s, c+y*y*t, y*z*t-x*s,
            x*z*t-y*s, y*z*t+x*s, c+z*z*t])
        offset = rot(matrix, [tx,ty,tz])
        pos = rot(AXES, [25*(a-b) for a,b in zip(frame[9:], offset)])
        matrix = mul(AXES, mul(matrix, AXES))
        if design == '54725':
            # LDD's shared NXT/EV3 hub needs the matching EV3 mesh and its own axes.
            mapped = '99617c01'
            matrix = mul(matrix, [-1,0,0, 0,-1,0, 0,0,1])
        white = {'95646','95650','95652','99380','74042','74043','74665','95654'}
        return ref, (mapped, 15 if design in white else colours[material], pos, matrix)

    with ZipFile(prepare.source('DroidJR.lxf')) as archive:
        model = ET.fromstring(archive.read('IMAGE100.LXFML'))
        return dict(place(part) for part in model.iter('Part'))


def correct(pieces):
    """Change the LXF parts to those of the PDF. Page numbers count the cover as page 1."""
    assert sorted(pieces) == list(range(150))
    new = dict(pieces)
    # Long axis of a pin along Z. IN has the short end of a 6558 (the end before the
    # collar) at smaller Z, OUT has it at larger Z. For a 43093 the short end is the pin.
    IN, OUT = [0,0,-1, 0,1,0, 1,0,0], [0,0,1, 0,1,0, -1,0,0]
    AXLE_IN, AXLE_OUT = [0,-1,0, 0,0,1, -1,0,0], [0,1,0, 0,0,1, 1,0,0]
    # The robot is symmetric about the plane Z = 60.
    for side, short, axle, refs in ((1, IN, AXLE_OUT, (51, 150, 46, 58, 54, 53)),
                                    (-1, OUT, AXLE_IN, (94, 151, 72, 65, 66, 67))):
        rear, second, outer, upper, lower, upright = refs
        z = lambda d: 60 + side*d
        # Pages 11-13: two long blue pins hold the rail, the red beam and the outer rail
        # together in holes 2 and 4. The LXF has a short black pin and an axle with stop.
        new[rear] = '6558', 1, [-150, -30, z(120)], short
        new[second] = '6558', 1, [-110, -30, z(120)], short
        # Page 14: each black connector has two blue axle pins.
        new[outer] = '43093', 1, [-90, -30, z(150)], axle
        # Page 47: two long blue pins on each side of the EV3, short end in the EV3.
        new[upper] = '6558', 1, [-30, -270, z(100)], short
        new[lower] = '6558', 1, [-30, -230, z(100)], short
        # Page 53: the lower uprights have 13 holes and reach both pins. The LXF has 11.
        _, _, _, matrix = pieces[upright]
        new[upright] = '41239', 71, [-30, -150, z(120)], matrix
    # Pages 20 and 30: these long pins sit the other way round.
    new[23] = '6558', 1, [70, -90, -20], OUT
    new[32] = '6558', 1, [-70, -70, 60], OUT
    new[34] = '6558', 1, [-70, -30, 60], OUT
    # Page 37: the LXF pushes this axle 2 LDU into the next one. Mirror its partner.
    part, colour, (x, y, _), matrix = pieces[81]
    new[81] = part, colour, [x, y, -35], matrix
    # Page 46: both axles end flush with the red beams. The LXF has one 4 LDU too high.
    part, colour, (x, _, z), matrix = pieces[145]
    new[145] = part, colour, [x, -190, z], matrix
    # Colours of the PDF, measured in its pictures.
    for colour, refs in {
        71: (42, 50, 69, 77, 79, 102, 13, 22, 31, 35, 55, 62, 60, 100, 83, 92, 84, 93, 3, 109),
        4: (45, 73, 144, 148),
        0: (44, 48, 71, 75),
        15: (7, 10),
        72: (29, 38),  # printed in the old dark grey
    }.items():
        for ref in refs:
            part, _, pos, matrix = new[ref]
            new[ref] = part, colour, pos, matrix
    return new


# The LXF has no assembly steps. These stages follow the PDF. IDs 150 and 151 are not in the LXF.
GROUPS = [
    [24, 25, 27, 26, 99, 0, 1, 41, 106],  # pages 3-7
    [50, 77, 101, 103, 80, 78, 102, 79, 51, 150, 94, 151, 45, 73, 42, 69],  # pages 8-13
    [44, 43, 46, 48, 47, 49, 71, 70, 72, 75, 74, 76, 95, 97, 104, 107, 96, 98, 105, 108],  # pages 14-16
    [114, 113, 117, 6, 23, 16, 17],  # pages 17-21
    [14, 15, 115, 116, 18, 118, 13, 19, 20, 21, 22],  # pages 22-28
    [33, 32, 34, 31, 35, 30, 40, 36, 39, 29, 38, 28, 37],  # pages 29-36
    [81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93],  # pages 37-42
    [12, 140, 9, 144, 148, 145, 149, 136, 143, 146, 147, 54, 58, 65, 66, 52, 68],  # pages 43-47. See below for 52 and 68
    [55, 62, 56, 63, 57, 64, 59, 61, 60, 100],  # pages 48-52
    # The infrared module is only in the LXF. Under the finished robot it cannot be fitted any more,
    # so it goes on before the EV3 brick: sensor bar, two supports, then the pins in the motors.
    [126, 127, 128, 129, 125, 130, 138, 139],
    [122, 121, 123, 120, 124, 134, 133, 135, 132, 131],
    [119, 137],
    [53, 67],  # pages 53-56. The red pins 52 and 68 lock here. Page 44 starts them 20 LDU further out.
    [10, 11, 142, 7, 8, 141],  # pages 57-58
    [3, 4, 2, 5, 109, 110, 111, 112],  # pages 59-62
]


def save(pieces, path):
    assert sorted(ref for group in GROUPS for ref in group) == sorted(pieces) == list(range(152))
    assert len(GROUPS) == 15 and sum(map(len, GROUPS[9:12])) == 20 and pieces[127][0] == '95654'
    lines = [
        '0 DroidBot Jr - printed version with the IR sensor of the LXF',
        '0 Name: model.ldr',
        '0 Author: Brick Studio, after Sanjay Seshan and Arvind Seshan',
        '0 PDF instructions by Anderson Harayashiki Moreira',
        '0 Original design (c) 2020 EV3Lessons.com. Adaptation CC BY-NC-SA 4.0.',
        '0 https://creativecommons.org/licenses/by-nc-sa/4.0/',
        '0 https://ev3lessons.com/RobotDesigns/instructions/DroidJR.lxf',
        '0 https://ev3lessons.com/RobotDesigns/instructions/DroidJR.pdf',
    ]
    for n, refs in enumerate(GROUPS, 1):
        if n > 1:
            lines.append('0 STEP')
        lines.append('0 // LXF part IDs in order: ' + ' '.join(map(str, refs)))
        for ref in refs:
            pid, colour, pos, matrix = pieces[ref]
            values = ' '.join(f'{v:.7f}'.rstrip('0').rstrip('.') if abs(v) > 1e-6 else '0'
                              for v in (*pos, *matrix))
            lines.append(f'1 {colour} {values} {pid}.dat')
    Path(path).write_text('\n'.join(lines)+'\n', encoding='utf8', newline='\n')


if __name__ == '__main__':
    save(correct(convert(sys.argv[1])), HERE / 'model.ldr')
