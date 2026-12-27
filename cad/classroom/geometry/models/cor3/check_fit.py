"""Check the COR3 base against the official LDraw library, offline.

Run python -B check_fit.py path/to/ldraw-library.zip from this directory.
Checks apply to this adaptation only. Dimensions in LDraw units, 20 per stud.
"""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from connections import Library, model, placed, unit
sys.path.insert(0, str(HERE.parent))
from assembly import tilt


def check(lib):
    rows = [None] + model(lib, HERE / 'model.ldr')
    assert len(rows) == 180 and rows[-1][0] == 63

    def centre(i):
        return rows[i][2][:3, 3]

    def extent(i):
        _, name, matrix = rows[i]
        points = placed(lib.triangles(name), matrix).reshape(-1, 3)
        return points.min(0), points.max(0)

    holes = []
    for i, (_, name, matrix) in enumerate(rows[1:], 1):
        if not lib.male(name):
            for h in lib.holes(name):
                a, b = placed(np.array(h), matrix)
                holes.append((i, a, b))
    links = defaultdict(set)
    for i, (_, name, matrix) in enumerate(rows[1:], 1):
        if lib.male(name):
            a, b = placed(lib.pin_axis(name), matrix)
            axis = unit(b-a)
            for j, left, right in holes:
                if any(np.linalg.norm(np.cross(u-a, axis)) > .05 for u in (left, right)):
                    continue
                lo, hi = sorted(((left-a) @ axis, (right-a) @ axis))
                if min(hi, (b-a) @ axis)-max(0, lo) > 4:
                    links[i].add(j)
                    links[j].add(i)
            assert len(links[i]) >= 2, (i, name, links[i])

    # Only the snap-in ball and the tyres have no axial fasteners.
    seen, todo = set(), [1]
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i)
            todo.extend(links[i]-seen)
    assert set(range(1, len(rows)))-seen == {102, 128, 133}
    for i, j in [(92, 102), (127, 128), (132, 133)]:
        assert np.allclose(centre(i), centre(j))
    print('176 components linked by seated shafts and pins, plus ball and two tyres')

    # 60483 has its cross at the origin and its round socket 20 along local Z.
    assert links[29] == {25, 27, 28} and links[36] == {34, 35}
    for beam, axle, pin in [(24, 22, 28), (26, 27, 25)]:
        assert rows[beam][1] == '60483.dat'
        assert np.allclose(centre(beam)[1:], centre(axle)[1:])
        tip = centre(beam) + 20*rows[beam][2][:3, 2]
        assert np.allclose(tip[1:], centre(pin)[1:])
    assert links[38] == {6, 39, 40, 41, 47}
    print('Touch bracket, colour bracket and transverse motor tie matched')

    assert [rows[i][1] for i in (19, 58, 60, 64)] == ['32270.dat']*2 + ['94925.dat']*2
    assert np.allclose(centre(58)-centre(19), [-20, 0, 20])
    assert np.allclose(centre(64)-centre(60), [0, -40, 0])
    for i, basis, angle in [(58, 'Zyx', 45), (59, 'xyz', 45), (60, 'Zyx', 45),
                            (63, 'xyz', 11.25), (64, 'Zyx', 11.25)]:
        assert np.allclose(rows[i][2][:3, :3].ravel(), tilt(basis, angle), atol=1e-6)
    assert np.isclose(centre(59)[0]+38, extent(58)[1][0])
    for face in (0, 1):
        edge = abs(extent(63)[face][0])
        assert np.isclose(abs(centre(66+face)[0])-.25-edge, .25)
    print('12:12 and 16:16 centres, timing, shaft stop and sleeve dividers matched')

    for axle, motor, wheel, bearing, guard, stay in [
            (125, 47, 127, 153, 156, 164), (130, 6, 132, 157, 160, 173)]:
        assert links[axle] == {motor, axle+1, wheel, axle+4, bearing}
        assert rows[wheel][0] < rows[139][0] < rows[bearing][0] < rows[guard][0]
        outer = max(abs(box[0]) for box in extent(wheel+1))
        inner = min(abs(box[0]) for box in extent(bearing))
        assert inner-outer >= 4.99
        assert extent(stay)[1][1] < extent(wheel+1)[0][1]
    print('Two 8L wheel stacks installed before the guards, at least 5 LDU nominal side gap')


if __name__ == '__main__':
    check(Library(Path(sys.argv[1])))
