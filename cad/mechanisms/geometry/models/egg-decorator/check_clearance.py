"""Check the Egg model's named static joints and optionally sample the worm drive."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from connections import Library, model, placed

# Part, LDraw colour, LEGO element, Education survey PDF page, stock.
STOCK = """2780 0 4121715 1 60
3705 0 370526 1 4
3706 0 370626 1 4
3707 0 370726 1 2
3713 71 4211622 1 10
3749 19 4666579 1 8
4519 71 4211815 1 14
6558 1 4514553 1 30
32073 71 4211639 1 6
32123b 14 4239601 1 10
43093 1 4206482 1 20
44294 71 4211805 1 5
60484 0 4552347 1 4
48989 71 4225033 3 6
55615 71 4296059 3 4
32009 15 4495412 2 4
32140 4 4141270 2 6
32278 15 4542578 2 6
32316 71 4211651 2 4
32523 4 4153718 2 4
32523 14 4153707 2 4
32524 71 4495930 2 4
32526 15 4585040 2 4
32526 71 4211713 2 2
40490 71 4211866 2 6
60483 0 6006140 2 4
64179 71 4539880 2 3
6536 71 4211775 3 8
6589 19 4565452 3 2
32184 0 4121667 3 8
3648b 72 4514558 3 4
42003 72 4210857 3 8
45590 0 4198367 3 4
59443 4 4513174 3 6
62462 71 4526985 3 4
87082 71 4560175 3 4
18575 0 4177430 4 2
32270 0 4177431 4 2
32498 0 4255563 4 2
32072 0 4248204 4 4
3649 71 4285634 4 2
4716 71 4211510 4 2
95646c01 15 6009996+6012820 5 1
95658 15 6009430 5 2
99455 71 6008577 5 1"""

# Type-1 line number, followed by the seats for that fastener in the final pose.
# Includes exposed stems and half-depth pad seats. The 24T mesh has no primitive
# for its cross hole, so check that hub against its keyed axle separately.
SEATS = """2 1 4
3 1 4
6 1 8
7 1 8
9 8 13
12 10 13 17
15 13 14 17
16 13 14 17
18 14 55
19 14 55
21 20 22
23 20 24
26 22 24 25 36
27 22 36
28 24 39
29 8 13 17 20 25 30 31
34 11 31 32 33
37 35 36
38 35 36
40 35 39
41 35 39
42 35 44
43 35 44
46 36 45
48 39 47
49 35 44 50
51 45 47 52 53 54
56 55 59
57 55 61
58 55 61
60 59 63
62 61 63
64 63 66
65 63 66
67 63 69
68 63 69
75 70 74
76 73 74
77 73 74
79 73 78
80 70 78
81 70 78
83 73 82
84 73 82
85 10 82
86 10 82
88 73 87
90 73 89
91 87 89 92 93 94 95 96
98 73 99 100
101 99 100
103 99 102
104 99 102
106 55 105
107 105 115 123
108 105 116 125
109 105 117 123
110 105 118 125
111 105 119 124
112 105 120 126
113 105 121 124
114 105 122 126
128 127
129 127
130 127
131 127
132 127 133
134 133 135
136 70 73 135
140 137 138 139
141 137 138 139
143 137 138 142
144 137 138 142
146 137 145
147 137 145
149 137 148
151 45 47 137 138 148 150"""


def inventory(write):
    lines = (HERE / "model.ldr").read_text(encoding="utf8").splitlines()
    counts = Counter((l.split()[14][:-4], l.split()[1]) for l in lines if l.startswith("1 "))
    assert counts.pop(("99550c01", "15")) == counts.pop(("99617c01", "4")) == 1
    counts["95658", "15"] += 1
    total = sum(counts.values())
    table = ["# Education 45544 · physical pick list", "",
             f"Sort {total} units. The [drawing inventory](INVENTORY.md) counts {total+1} LDraw references.",
             "Use one complete large motor for the 99550c01 case and 99617c01 rotor together.",
             "Count the EV3 with battery as one unit. Leave the motors intact. Cables, elastic, marker and egg are outside this count.",
             "The page numbers refer to the [LEGO element survey](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltaf75c010020dcf87/5ec7f38823113b7a82b6e834/ev3-design-engineering-element-survey.pdf?locale=en-us).", "",
             "| LDraw | Colour ID | Element | PDF | Used | Stock | Left |",
             "| --- | ---: | --- | ---: | ---: | ---: | ---: |"]
    for row in STOCK.splitlines():
        pid, colour, element, page, stock = row.split()
        n = counts.pop((pid, colour))
        assert 0 < n <= int(stock), (pid, colour, n, stock)
        table.append(f"| {pid} | {colour} | {element} | {page} | {n} | {stock} | {int(stock)-n} |")
    assert not counts, counts
    out = HERE / "CORE-45544.md"
    data = "\n".join(table) + "\n"
    if write:
        out.write_bytes(data.encode())
    assert data == out.read_text(encoding="utf8")
    print(f"45544: {total} units, {len(STOCK.splitlines())} part/colour rows, no overages")


def check_seats(lib, rows):
    inspected = set()
    for row in SEATS.splitlines():
        pin, *expected = map(int, row.split())
        _, pid, t = rows[pin-1]
        a, b = placed(lib.pin_axis(pid), t)
        length = np.linalg.norm(b-a)
        direction = (b-a)/length
        seats = set()
        for j, (_, host, r) in enumerate(rows, 1):
            if j == pin:
                continue
            for h in lib.holes(host):
                ends = placed(np.array(h), r) - a
                if np.max(np.linalg.norm(np.cross(ends, direction), axis=1)) > .1:
                    continue
                lo, hi = sorted(ends @ direction)
                if min(length, hi) - max(lo, 0) > 4:
                    seats.add(j)
        assert seats == set(expected), (pin, pid, sorted(seats), expected)
        inspected.add(pin)
    ids = {"2780", "6558", "32073", "4519", "43093", "44294", "3705", "3707", "3706", "87082", "3749"}
    assert inspected == {i for i, (_, pid, _) in enumerate(rows, 1) if pid[:-4] in ids}
    print(f"{len(inspected)} pin and axle alignments checked. This does not establish insertion order.")


def cropped(tris,lo,hi):
    return tris[((tris.max(1)>=lo)&(tris.min(1)<=hi)).all(1)]

def one_way(a,b):
    # Strictly interior edge/face intersections. Exclude coplanar/tangent contacts.
    u,v,w=b.transpose(1,0,2)
    e,f=v-u,w-u
    low,high=b.min(1),b.max(1)
    edges=np.unique(np.round(np.concatenate([a[:,[i,(i+1)%3]] for i in range(3)]),7),axis=0)
    hits=[]
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    for k in range(0,len(edges),96):
        block=edges[k:k+96]
        i,j=np.where(((block.min(1)[:,None]<=high)&(block.max(1)[:,None]>=low)).all(2))
        o=block[i,0]
        d=block[i,1]-o
        h=np.cross(d,f[j])
        q=np.cross(o-u[j],e[j])
        det=dot(e[j],h)
        keep=np.abs(det)>1e-6
        det[~keep]=1
        t=dot(f[j],q)/det
        x,y=dot(o-u[j],h)/det,dot(d,q)/det
        r=1e-5
        take=keep&(t>r)&(t<1-r)&(x>r)&(y>r)&(x+y<1-r)
        hits.extend(o[take]+d[take]*t[take,None])
    return hits

def contacts(a,b):
    a,b=cropped(a,b.min((0,1)),b.max((0,1))),cropped(b,a.min((0,1)),a.max((0,1)))
    return np.unique(np.round(one_way(a,b)+one_way(b,a),4),axis=0)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path, help="Official LDraw library ZIP")
    parser.add_argument("--write-kit", action="store_true", help="Rebuild CORE-45544.md")
    parser.add_argument("--motion", action="store_true", help="Check one tooth pitch against both supports")
    args = parser.parse_args()
    lib = Library(args.library)
    rows = model(lib, HERE / "model.ldr")
    inventory(args.write_kit)
    check_seats(lib, rows)

    def mesh(n):
        _, pid, t = rows[n-1]
        return placed(lib.triangles(pid), t)

    def at(n, pid, centre):
        _, name, t = rows[n-1]
        assert name == str(pid)+".dat" and np.allclose(t[:3, 3], np.array(centre)*20), (n, name)
        return t[:3, :3]

    def peg(connector, seat, local, axis):
        # Use local centres of the moulded pins from 48989 / 55615, in studs.
        _, _, connector_t = rows[connector-1]
        _, part, seat_t = rows[seat-1]
        ends = placed(20*np.array(local) + np.outer([-10, 10], axis), connector_t)
        for hole in lib.holes(part):
            target = placed(np.array(hole), seat_t)
            if np.allclose(target, ends) or np.allclose(target, ends[::-1]):
                return
        raise AssertionError((connector, seat, ends))

    for side in (-1, 1):
        peg(5, 4, (0, side, 1), (0, 0, 1))
        peg(5, 10, (0, side, -1), (0, 0, 1))
    for block, rail in [(71, 66), (72, 69)]:
        for offset in (0, 2):
            peg(block, 70, (0, -offset, -1), (0, 0, 1))
            peg(block, rail, (0, 1, offset), (0, 1, 0))
    print("12 moulded pegs aligned with the T, motor, frame and rails")

    # Use the whole triangle mesh. Rotating either assembly about X preserves X.
    pads = [mesh(i)[..., 0] for i in range(123, 127)]
    fork = mesh(145)[..., 0]
    for x in pads:
        assert np.allclose([x.min(), x.max()], [-140, -120])
    assert np.allclose([fork.min(), fork.max()], [-90, -70])
    gap = fork.min() - max(p.max() for p in pads)
    assert gap >= 30 - 1e-5
    print(f"Pads #123-126 to fork #145: {gap:g} LDU along X")

    # B drive and keyed rotor. Six medium motor pins are covered by SEATS.
    at(20, 32498, (-2, -3, 9))
    at(22, 32184, (-3, -3, 8))
    at(24, 32184, (-1, -3, 8))
    at(25, 6536, (-2, -4, 8))
    angle = np.deg2rad(15)
    tooth = [np.cos(angle), np.sin(angle), 0]
    assert np.allclose(at(33, 32270, (-2, 0, 9))[:, 0], tooth)
    assert np.allclose(at(34, 3706, (-2, 0, 9.5))[:, 1], tooth)
    assert np.allclose(-at(11, "99617c01", (-2, 0, 11))[:, 2], tooth)
    at(35, 99455, (-2, -7, 7.5))
    radius = np.linalg.norm(mesh(20)[..., :2] - [-40, -60], axis=2).max()
    space = -60 - radius - mesh(35)[..., 1].max()
    assert space > 3.9, space
    print(f"36T radial envelope to medium motor: at least {space:.3f} LDU")
    at(51, 44294, (-2, -7, 5))
    at(53, 32270, (0, -7, 5))
    at(150, 18575, (0, -7, 3))
    at(105, 3649, (-8, -1, 0))
    at(127, 3649, (1.05, -1, 0))
    at(136, 44294, (8.05, -1, 0))
    at(92, 4716, (8, 0, -1))
    gear = at(97, "3648b", (10, 0, -1))
    shaft = at(98, 3705, (10, 0, .5))
    assert np.allclose(gear[:, [2, 0, 1]], shaft)
    for i, j in [(92, 97), (96, 70), (97, 87), (97, 89)]:
        assert not len(contacts(mesh(i), mesh(j))), (i, j)
    print("Named static drive and jaw datums pass. Motion is OPEN. Run --motion for the interference test.")
    if args.motion:
        centre = rows[96][2][:3, 3]
        wheel = mesh(97) - centre
        supports = [mesh(87), mesh(89)]
        blocked = False
        for degrees in np.linspace(0, 15, 7):
            t = np.deg2rad(degrees)
            c, s = np.cos(t), np.sin(t)
            moved = wheel @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + centre
            hits = [len(contacts(moved, block)) for block in supports]
            print(f"24T at {degrees:g} degrees against #87 and #89: {hits} distinct interior crossings")
            blocked |= any(hits)
        if blocked:
            raise SystemExit("BLOCKED: 24T tooth path intersects a worm support.")


if __name__ == "__main__":
    main()
