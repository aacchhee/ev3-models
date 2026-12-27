from ball import *

drop = lambda q: q[2][2, 3] < -105 and abs(q[2][0, 3]) < 70
AUTH = [q for q in OLD if not drop(q)]


def _fix(q):
    n, c, m = q
    x, y, z = m[:3, 3].round()
    s = 1 if x > 0 else -1
    if n == "6558" and z == 80 and abs(x) == 100:
        return (n, c, M("XyZ" if s == 1 else "xyz", x, y, z))  # short end in the motor
    if n == "6558" and y == -60:
        return (n, c, M("xyz" if s == 1 else "XyZ", s * 100, y, z))  # from the middle outwards
    if n == "32523" and z == -80:
        m = m.copy()
        m[0, 3] = s * 120
        return (n, c, m)  # gap for the cable
    return q


AUTH = [_fix(q) for q in AUTH]
P = lambda q: tuple(q[2][:3, 3].round())


def pick(f):
    return [q for q in AUTH if f(q)]


SENS = pick(
    lambda q: q[2][2, 3] >= 120 and q[2][1, 3] >= -5 and not (q[0] == "32526" and q[2][1, 3] == 0)
)  # everything at the front below
RIGHT = [
    q
    for q in SENS
    if P(q) in ((120, 0, 140), (110, 0, 120), (120, 60, 140), (130, 40, 140), (140, 60, 140))
]
BOARD = [q for q in SENS if q[0] in ("87083", "3713")]
LEFT = [
    q
    for q in SENS
    if P(q) in ((-120, 0, 140), (-110, 0, 120), (-120, 60, 140), (-130, 40, 140), (-140, 60, 140))
]
LEFT.append(("32062", RED, M("xyz", -130, 60, 140)))
ids = lambda L: {id(q) for q in L}
SECOND = RIGHT + [("32062", RED, M("xyz", 130, 60, 140))]
CATCH = [q for q in SENS if id(q) not in ids(RIGHT) | ids(BOARD) | ids(LEFT)]
CORE = [q for q in AUTH if id(q) not in ids(SENS)]
US = [("95652", WHITE, M("xYZ", 0, -120, 160)), ("4519", GREY, M("xyz", 0, -120, 160))]
for s in (1, -1):
    US += [("42003", DARKG, M("xZy", s * 20, -120, 140)), ("2780", BLACK, M("yXz", s * 20, -130, 120))]

SKID = []
for s in (1, -1):
    SKID += [("32523", BLUE, M("xyz", s * 80, 140, 160))] + [
        ("2780", BLACK, M("yXz", s * 80, 130, z)) for z in (140, 180)
    ]
CORE = [
    q for q in CORE if not (q[0] == "6558" and q[2][1, 3] == -60 and abs(q[2][0, 3]) == 100)
]  # the author's two cable pins in the motors: too little room for a cable (1.9 mm)
# counterweight: the medium motor behind the robot, on a 13L beam along the right side (x=+90..110), pinned to the EV3 at z=-40, -60 and by the top cable pin at -80
_pin = lambda z: ("2780", BLACK, M("xyz", 90, 0, z))
_m = np.eye(4)
_m[:3, :3] = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]])
_m[:3, 3] = (90, 0, -260)
CW = [
    _pin(-40),
    _pin(-60),
    ("41239", GREY, M("yxz", 100, 0, -160)),
    _pin(-240),
    _pin(-280),
    ("99455", WHITE, _m),
]
FULL = CORE + BALL + LEFT + CATCH + SKID + US + CW
# victory flag on the medium motor, upright. Turned by the axle (x) through the free hole of the long beam
CR_ = ((0, 1, 0), (0, 0, -1), (-1, 0, 0))
UP = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
AC = ((0, 0, 1), (0, 1, 0), (-1, 0, 0))
AZ = -260
FPOLE = [("32278", WHITE, M(UP, 140, -140, AZ))]
FCAR = [("32316", 71, M("yxz", 120, y, AZ - 40)) for y in (-280, -240)]
FCP = [("2780", BLACK, M("xyz", 130, y, AZ)) for y in (-280, -240)]
FSP = [("3673", 71, M("xyz", 130, y, AZ - 20 * k)) for y in (-280, -240) for k in range(1, 5)]
FSTR = [("32523", c, M(UP, 140, -260, AZ - 20 * k)) for k, c in zip(range(1, 5), (4, 14, 2, 1))]
FAX = [("32073", 71, M("xyz", 120, 0, AZ))]
FARM = [("60483", BLACK, M(CR_, 120, 0, AZ))]
FPIN = [("2780", BLACK, M("xyz", 130, -20, AZ))]
FBU = [("3713", 71, M(AC, 160, 0, AZ))]
FLAG = FPOLE + FCAR + FCP + FSP + FSTR + FAX + FARM + FPIN + FBU
# second support for the medium motor, from the yellow beam of the ball holder.
_o = lambda ex, ey, p: np.block(
    [
        [np.stack([ex, ey, np.cross(ex, ey)], 1), np.array(p, float)[:, None]],
        [np.zeros((1, 3)), np.ones((1, 1))],
    ]
)
_Y = (0, 1, 0)
_X1 = (1, 0, 0)
_Z = (0, 0, 1)
SPIN = [("2780", BLACK, _o(_Y, _Z, (40, 70, -200)))]
SARM = [("60483", BLACK, M("xyz", 40, 60, -220))]
SBLK = [("6536", 71, _o(_Y, (-1, 0, 0), (40, 40, -220)))]
SPIN2 = [("2780", BLACK, _o(_Z, _Y, (20, 40, -230)))]
SAX = [("4519", 71, _o(_Y, _Z, (40, 40, -220)))]
SUP = SPIN + SARM + SPIN2 + SBLK + SAX
UPTO26 = FULL
FULL = UPTO26 + SUP  # the support is part of the main build, steps 27 to 29
