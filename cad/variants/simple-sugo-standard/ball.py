"""Coordinates for the original assembly and its ball caster."""

from pathlib import Path
import numpy as np
import assembly as g
from assembly import basis

BLACK, BLUE, RED, YELLOW, WHITE, GREY, DARKG = 0, 1, 4, 14, 15, 71, 72


def M(o, x, y, z):
    m = np.eye(4)
    m[:3, :3] = np.array(basis(o) if isinstance(o, str) else o, float).reshape(3, 3)
    m[:3, 3] = x, y, z
    return m


Path_ = Path(__file__).with_name("base.ldr")
OLD = [
    (int(l.split()[1]), Path(l.split()[14]).stem, np.array(list(map(float, l.split()[2:14]))))
    for l in Path_.read_text().splitlines()
    if l.startswith("1 ")
]


def mat(v):
    m = np.eye(4)
    m[:3, 3] = v[:3]
    m[:3, :3] = v[3:].reshape(3, 3)
    return m


OLD = [(p, c, mat(v)) for c, p, v in OLD if p != "sugoeyes"]
BALL = []


def b(p, c, o, x, y, z):
    BALL.append((p, c, M(o, x, y, z)))


for s in (1, -1):
    b("32140", RED, "XYz" if s == 1 else "xyz", s * 40, 100, -180)
for s in (1, -1):
    for x in (20, 40):
        b("2780", BLACK, "yXz", s * x, 90, -120)
for s in (1, -1):
    b("6558", BLUE, "Yxz", s * 40, 80, -160)
for s in (1, -1):
    b("43093", BLUE, "yXz", s * 40, 90, -180)
for s in (1, -1):
    b("32523", YELLOW, "xyz", s * 40, 80, -180)
b("32316", GREY, "zyX", 0, 60, -160)
b("2780", BLACK, "yXz", 0, 70, -160)
b("92911", DARKG, "xzY", 0, 120, -160)
b("99948", 494, "xyz", 0, 120, -160)
