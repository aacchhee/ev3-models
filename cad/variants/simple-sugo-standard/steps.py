"""All steps: name, placed parts, groups with shifts, camera, options."""

from design import *

C = CORE


def f(*pid, test=lambda x, y, z: True):
    return [q for q in C if q[0] in pid and test(*q[2][:3, 3])]


sg = lambda s: lambda x, y, z: x * s > 0
brick = f("95646")


def side(s):
    a = lambda x, y, z: x * s > 0
    return dict(
        motor=f("95658", test=a),
        L=f("32526", test=a),
        pins=f("6558", "43093", test=lambda x, y, z: x * s > 0 and z == 80),
    )


S = {s: side(s) for s in (1, -1)}
top = f("32278")
tpin = f("2780", test=lambda x, y, z: y == -130)
wheel = lambda s: [q for q in C if q[2][0, 3] * s >= 150]
W = {
    s: {
        "rim": [q for q in wheel(s) if q[0] == "56908"],
        "tyre": [q for q in wheel(s) if q[0] == "41897"],
        "axle": [q for q in wheel(s) if q[0] == "3706"],
        "pin": [q for q in wheel(s) if q[0] == "2780"],
        "disc": [q for q in wheel(s) if q[0] == "4185b"],
        "long": [q for q in wheel(s) if q[0] == "6558"],
    }
    for s in (1, -1)
}
gred = f("32523")
gpin = f("6558", test=lambda x, y, z: z == -80)
gtop = f("6558", test=lambda x, y, z: y == -60)
used = (
    ids(brick + top + tpin + gred + gpin + gtop)
    | ids(sum((sum(S[s].values(), []) for s in S), []))
    | ids(sum((sum(W[s].values(), []) for s in W), []))
)
assert not [q for q in C if id(q) not in used], [(q[0], P(q)) for q in C if id(q) not in used]
A = BALL
arm = A[0:2]
bp = A[2:6] + A[6:8] + A[8:10]
yel = A[10:12]
bar = [A[12]]
cp = [A[13]]
hold = [A[14]]
ball = [A[15]]
c = lambda p, t=lambda x, y, z: True: [q for q in CATCH if q[0] == p and t(*q[2][:3, 3])]
fpin = c("2780", lambda x, y, z: y == 90)
wl = [q for q in c("32526") if q[1] == 15]
gl = [q for q in c("32526") if q[1] == 71]
cpin = c("2780", lambda x, y, z: y == 110)
bar15 = c("32278")
sk = [q for q in SKID if q[0] == "32523"]
skp = [q for q in SKID if q[0] == "2780"]
l = lambda p, t=lambda x, y, z: True: [q for q in LEFT if q[0] == p and t(*q[2][:3, 3])]
us = [US[0]]
uax = [US[1]]
ubl = [q for q in US if q[0] == "42003"]
upin = [q for q in US if q[0] == "2780"]
mot = lambda s: S[s]["motor"] + S[s]["pins"] + S[s]["L"]
FRONT = [-0.62, -0.55, 0.8]
REAR = [-0.75, -0.8, -0.75]
LOWR = [-0.6, 0.75, -0.7]
LOWF = [-0.6, 0.72, 0.75]
wh = lambda s: sum(W[s].values(), [])
O = (0, 0, 0)


def x(s, d):
    return (s * d, 0, 0)


base1 = brick + mot(1) + mot(-1)
base2 = base1 + tpin + top
ballu = arm + bp + yel + bar + cp + hold + ball
STEPS = []


def add(*a, **k):
    STEPS.append((a, k))


# old, groups, camera
far = lambda ps, s: [(p, c, g.shift(s * 75, 0, 0) @ m) for p, c, m in ps]
add(
    [],
    [(far(S[1]["motor"], 1) + far(S[-1]["motor"], -1), O)]
    + sum([[(far(S[s]["pins"], s), x(-s, 60)), (far(S[s]["L"], s), x(-s, 135))] for s in (1, -1)], []),
    [-0.25, -0.75, 0.8],
    halves=True,
)
add([], [(brick, O), (mot(1), x(1, 90)), (mot(-1), x(-1, 90))], FRONT, halves=True, tray=brick)
add(base1, [(tpin, (0, -60, 0)), (top, (0, -130, 0))], FRONT)
R = W[1]
add(
    [],
    [(R["rim"], O), (R["tyre"], x(1, 90)), (R["pin"], x(-1, 60)), (R["axle"], x(-1, 110))],
    [-0.9, -0.45, 0.5],
    double=2,
    labels={"3706": "6"},
)
add(
    R["rim"] + R["tyre"] + R["pin"] + R["axle"],
    [(R["disc"], x(-1, 85)), (R["long"], x(-1, 150))],
    [-0.9, -0.45, 0.5],
    double=2,
)
add(base2, [(wh(1), x(1, 140)), (wh(-1), x(-1, 140))], FRONT, tray=[], halves=True)
base3 = base2 + wh(1) + wh(-1)
add([], [(arm, O), (bp, (0, -75, 0))], REAR)
add(arm + bp, [(yel, (0, -80, 0))], REAR)
add(arm + bp + yel, [(bar, (0, -65, 0))], REAR)
add(
    arm + bp + yel + bar,
    [(cp, (0, 60, 0)), (hold, (0, 130, 0)), (ball, (0, 215, 0))],
    LOWR,
    hand=[((0, 300, -160), (0, 262, -160))],
)
add(base3, [(ballu, (0, 110, 0))], LOWR, tray=[])
base4 = base3 + ballu
add(base4, [(fpin, (0, 45, 0)), (wl, (0, 105, 0))], LOWF)
add([], [(gl, O), (cpin, (0, -55, 0)), (bar15, (0, -115, 0))], [-0.6, -0.7, 0.8])
add(gl + cpin + bar15, [(skp, (0, 45, 0)), (sk, (0, 100, 0))], LOWF)
cu = gl + cpin + bar15 + sk + skp
add(
    base4 + fpin + wl, [(cu, (0, 80, 0))], [-0.67, -0.57, 0.47], tray=[]
)  # from above: only there the free pins on the grey beams can be seen well
base5 = base4 + fpin + wl + cu
lp = l("6558") + l("2780", lambda x, y, z: z == 120)
lr = l("32140")
lq = l("2780", lambda x, y, z: z == 140) + l("32062")
cs = l("95650")
add(base5, [(lp, x(-1, 65)), (lr, x(-1, 140))], [-0.8, -0.4, 0.8], focus="new", up=(0, -1, 0))
base6 = base5 + lp + lr
add(base6, [(lq, x(-1, 60)), (cs, x(-1, 130))], [-0.8, -0.4, 0.8], focus="new", up=(0, -1, 0))
base7 = base6 + lq + cs
add(
    [],
    [
        (us, O),
        (uax, x(1, 125)),
        ([ubl[0]], x(1, 45)),
        ([ubl[1]], x(-1, 60)),
        ([upin[0]], (45, -50, 0)),
        ([upin[1]], (-60, -50, 0)),
    ],
    [-0.6, -0.6, 0.8],
    hand=[((65, -160, 120), (65, -134, 120)), ((-80, -160, 120), (-80, -134, 120))],
)
add(base7, [(US, (0, 95, 0))], [-0.6, -0.1, 0.9], tray=[])
base8 = base7 + US
g1 = [q for q in gred + gpin + gtop if q[2][0, 3] > 0]
g2 = [q for q in gred + gpin + gtop if q[2][0, 3] < 0]
sp = lambda L, s: [q for q in L if q[2][0, 3] * s > 0]
add(base8, [(sp(gpin, 1), x(1, 75)), (sp(gpin, -1), x(-1, 75))], [-0.6, -0.5, -0.85], halves=True)
base9 = base8 + gpin
add(base9, [(CW[:2], x(1, 55)), ([CW[2]], x(1, 125))], [0.8, -0.6, -0.75])
base9 = base9 + CW[:3]
CABLE = len(STEPS)
add(None, [], None)
add(base9, [(sp(gred, 1), x(1, 60)), (sp(gred, -1), x(-1, 60))], [-0.5, -0.75, -0.8], halves=True)
base10 = base9 + gred
add(base10, [(CW[3:5], x(-1, 55)), ([CW[5]], x(-1, 110))], [-0.5, -0.6, -0.85])
base10 = base10 + CW[3:] + SUP
add(None, [], None)
s6 = [q for q in SECOND if q[0] == "6558" or P(q) == (110, 0, 120)]
sr = [q for q in SECOND if q[0] == "32140"]
sq = [q for q in SECOND if P(q) == (130, 40, 140) or q[0] == "32062"]
ss = [q for q in SECOND if q[0] == "95650"]
add(
    base10,
    [(s6, x(1, 60)), (sr, x(1, 125)), (sq, x(1, 185)), (ss, x(1, 255))],
    [0.75, -0.4, 0.8],
    focus="new",
    halves=True,
)
assert len(base10) == len(FULL)
