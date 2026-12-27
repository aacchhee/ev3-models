"""Apply the set-specific part substitutions to each base model."""

from pathlib import Path
from assembly import basis, black, blue, red, yellow, white, grey, dark

ROOT = Path(__file__).resolve().parent.parent
SRC = {
    "compact-maze-rover": "compact-maze-rover-home",
    "upright-rover": "upright-rover-core",
    "twin-track-sled": "twin-track-sled-core",
    "frame-clock": "frame-clock-home",
}


def P(pid, c, x, y, z, m="xyz"):
    m = basis(m) if isinstance(m, str) else m
    return (str(pid), c, (x, y, z), tuple(m))


def load(name):
    steps = [[]]
    for l in (ROOT / SRC[name] / "base.ldr").read_text().splitlines():
        f = l.split()
        if l.strip() == "0 STEP":
            steps.append([])
        elif f and f[0] == "1":
            steps[-1].append(
                (f[14][:-4], int(f[1]), tuple(map(float, f[2:5])), tuple(map(float, f[5:14])))
            )
    return steps


side = (-1, 1)


def upright_rover():
    s = load("upright-rover")
    # The rechargeable battery is 18 deeper and touches the motor hubs: EV3 and its eight pins one stud forward.
    s[0] = [("95646c01", white, (0, 0, -20), s[0][0][3])]
    s[1] = [(a, c, (x, y, z - 20), m) for a, c, (x, y, z), m in s[1]]
    # ports 1-4 moved with the EV3: the cable axle goes two holes forward to keep room for the plug
    s[19] = [(a, c, (x, y, z - 40), m) for a, c, (x, y, z), m in s[19]]
    # 11: frame, long pins, two 3L and two 5L beams
    s[10] = [P(64179, grey, 0, 100, -200, "yzx")] + [
        P(6558, blue, k * 80, y, -200, "xyz" if k == 1 else "XyZ") for k in side for y in (80, 120)
    ]
    s[11] = [P(32523, black, k * 80, 100, -200, "zxy") for k in side] + [
        P(32316, grey, k * 100, 100, -200, "zxy") for k in side
    ]
    s[12] = [
        P(2780, black, x, y, -190, "zxy")
        for y in (60, 140)
        for x in ((-60, -20, 20, 60) if y == 60 else (-60, 60))
    ] + [P(40490, grey, 0, y, -180, "yzx") for y in (60, 140)]
    s[14] = [
        p
        for x in (0, 40)
        for p in [P(6558, blue, x, 60, -160, "zxy")] + [P(6536, grey, x, 40, z) for z in (-160, -140)]
    ]
    s[15] = [P(95652, white, 20, 40, -160)] + [P(4519, grey, 20, 40, z) for z in (-160, -140)]
    s[16] = [
        P(2780, black, k * 110, y, z) for k in side for y, z in ((100, -200), (140, -200), (80, -160))
    ]
    return s


def frame_clock():
    s = load("frame-clock")
    # Four 9L beams bridge the gaps, two round pins into each white beam.
    c = [(40, -160, "yzx"), (160, 40, "xZy"), (-40, 160, "yzx"), (-160, -40, "xZy")]
    pins = [
        (x + (d if a == "yzx" else 0), y + (0 if a == "yzx" else d))
        for x, y, a in c
        for d in (-80, -60, 60, 80)
    ]
    s[6] = (
        [P(2780, black, x, y, -10, "zxy") for x, y in pins]
        + [P(40490, grey, x, y, -20, a) for x, y, a in c]
        + [P(32062, red, x, y, -10, "zxy") for x, y in ((0, -160), (160, 0), (-160, 0))]
    )
    s[7] = [p for p in s[7] if not p[0].startswith("32123")]
    return s


def compact_maze_rover():
    s = load("compact-maze-rover")
    s[12] = [
        p
        for k in side
        for p in (
            P(32073, grey, k * 80, 140, -120),
            P(3713, grey, k * 100, 140, -120, "zyX"),
            P(56145, black, k * 130, 140, -120, "zyX" if k == -1 else "Zyx"),
            P(44309, black, k * 130, 140, -120, "zyX" if k == -1 else "Zyx"),
        )
    ]
    # deep side out: the axle hole of the rim faces the motor
    s[12] = [
        (a, c, q, (0, 0, -1, 0, 1, 0, 1, 0, 0) if q[0] < 0 else (0, 0, 1, 0, 1, 0, -1, 0, 0))
        if a in ("56145", "44309")
        else (a, c, q, m)
        for a, c, q, m in s[12]
    ]
    return s


def twin_track_sled():
    s = load("twin-track-sled")
    s[8] = [P(2780, black, x, 0, 130, "zxy") for x in (-60, -20, 20, 60)] + [
        P(40490, grey, 0, 0, 120, "yzx")
    ]
    s[9] = [
        p
        for k in side
        for p in [P(2780, black, k * x, 0, 110, "zxy") for x in (40, 80)]
        + [P(32523, red, k * 60, 0, 100, "yzx")]
    ]
    s = [[p for p in q if p[0] != "14149"] for q in s]

    # One Core set has ten full and ten half bushes. Half bushes at the axle ends, two side by side at the rear spacers.
    def bush(p):
        x, y, z = p[2]
        k = 1 if x > 0 else -1
        h = lambda d: P("32123b", yellow, k * d, y, z, "Zyx")
        if p[0] != "3713":
            return [p]
        return {80: [h(85)], 240: [h(235)]}.get(abs(x)) or (
            [h(115), h(125)] if abs(x) == 120 and z == 360 else [p]
        )

    return [[b for p in q for b in bush(p)] for q in s]


def packed(f):
    # show every EV3 with the rechargeable battery that comes in the core set (18 deeper than the plain cover)
    return lambda: [[("95646c01", *p[1:]) if p[0] == "95646" else p for p in s] for s in f()]


ALL = {
    "upright-rover": upright_rover,
    "frame-clock": frame_clock,
    "compact-maze-rover": compact_maze_rover,
    "twin-track-sled": twin_track_sled,
}
ALL = {k: packed(f) for k, f in ALL.items()}


def line(p):
    a = lambda v: f"{v:.6f}".rstrip("0").rstrip(".") if abs(v) > 1e-6 else "0"
    return f"1 {p[1]} " + " ".join(map(a, p[2] + p[3])) + f" {p[0]}.dat"
