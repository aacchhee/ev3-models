import draw
from draw import *
from steps import *

Z = np.zeros(3)
all_ = [q + (Z,) for q in FULL]
run = lambda s, end: (
    [
        (s * 120, -150, 80),
        (s * 120, -178, 79),
        (s * 120, -184, 55),
        (s * 120, -165, 25),
        (s * 120, -110, 12),
        (s * 120, -45, 2),
        (s * (123 if s > 0 else 106), 8, -45),
        (s * 103, 22, -80),
        (s * 96, 22, -125),
    ]
    + end
)
MOTOR = [
    (run(-1, [(-60, 45, -185), (10, 50, -190), (33, 18, -165), (33, 18, -125)]), 901),
    (run(1, [(80, 26, -150), (45, 6, -182), (6, 18, -165), (6, 18, -125)]), 902),
]
SENS = [
    (
        [
            (-140, 40, 180),
            (-140, 5, 180),
            (-125, -25, 195),
            (-60, -15, 205),
            (-20, 15, 175),
            (-20, 15, 135),
        ],
        903,
    ),
    (
        [
            (0, -80, 140),
            (0, -80, 100),
            (-20, -58, 86),
            (-42, -40, 112),
            (-60, -34, 170),
            (-64, -8, 198),
            (-58, 15, 180),
            (-58, 15, 135),
        ],
        904,
    ),
]
SEC = [
    ([(140, 40, 180), (140, 5, 180), (125, -25, 195), (75, -15, 205), (58, 15, 175), (58, 15, 135)], 905)
]
DS = (-91, 8, -260)
CABD = [
    (
        [
            (-75, 8, -260),
            (-120, 8, -260),
            (-140, 2, -235),
            (-125, 2, -205),
            (-80, 0, -190),
            (-35, 8, -180),
            (-21, 16, -165),
            (-21, 18, -125),
        ],
        906,
    )
]


def motor_depth(width=508, height=196):
    """Side view parallel to the floor, cut through the axle centre."""
    from PIL import ImageFilter
    motor, beam = CW[-1], CW[2]
    eye, up = (0, 0, -1), (0, -1, 0)
    scale = 2.34
    centre = FAX[0][2][:3, 3]
    box = (-32, centre[1] + 11 - height / (2 * scale), scale)
    items = [(*motor, True), (*beam, False)] + [(*part, True) for part in CW[3:5]]
    k = 3
    def view(parts):
        pixels, mask = raster(parts, eye, width, height, box, k, up)
        return Image.fromarray(pixels.astype(np.uint8)), mask
    image, _ = view(items)
    # Suppress the raster outline that wraps from the motor at the opposite edge.
    image.paste("white", (width - 3, 0, width, height))
    # Axle section shown in the final position through the beam and into the drive hub.
    def section(parts, ink):
        surface, mask = view(parts)
        silhouette = Image.fromarray(mask.astype(np.uint8) * 255)
        image.paste(surface, mask=silhouette.resize(image.size, Image.LANCZOS))
        edge = mask & ~np.asarray(silhouette.filter(ImageFilter.MinFilter(13)), dtype=bool)
        stroke = Image.fromarray(edge.astype(np.uint8) * 255).resize(image.size, Image.LANCZOS)
        image.paste(ink, (0, 0, width, height), stroke)
    section([(*beam, False)], (64, 75, 84))
    # The red drive hub is a nested LDraw part, already seated inside the motor.
    hub = next(m for name, m in g.lib.refs(motor[0] + ".dat") if name == "99543.dat")
    section([("99543", 4, motor[2] @ hub, True)], (147, 37, 38))
    section([(*part, True) for part in FAX], (64, 75, 84))
    return image


def build(directory, numbers):
    # The special steps below share intermediate assemblies, but only selected
    # steps need the expensive visibility calculation and rasterisation.
    def selected(render):
        def render_selected(path, number, *args, **kwargs):
            if number in numbers:
                render(path, number, *args, **kwargs)
        return render_selected

    step, auto = selected(draw.step), selected(draw.auto)
    out = str(directory) + "/"
    step(
        out + "24.png",
        24,
        base9,
        [],
        [-0.3, -0.75, -0.85],
        boxparts=[],
        cables=MOTOR,
        tags=[
            ("B", (-120, -170, 80), -75, 0, 901),
            ("C", (120, -170, 80), 75, 0, 902),
            ("B", (33, 18, -130), 9, 62, 901),
            ("C", (6, 18, -130), -9, 68, 902),
        ],
    )
    step(
        out + "30.png",
        30,
        FULL,
        [],
        [-0.5, -0.16, 0.95],
        boxparts=[],
        cables=MOTOR + SENS,
        tags=[
            ("3", (-140, 31, 180), 72, -20, 903),
            ("3", (-20, 15, 140), 0, 62, 903),
            ("4", (0, -80, 100), 105, 0, 904),
            ("4", (-58, 15, 140), 0, 62, 904),
        ],
    )
    (old, gr, eye), k = STEPS[22]
    auto(out + "25.png", 25, old, gr, eye, cables=MOTOR, **k)
    (old, gr, eye), k = STEPS[23]
    auto(out + "26.png", 26, old, gr, eye, cables=MOTOR, **k)
    (old, gr, eye), k = STEPS[17]
    auto(out + "19.png", 19, [], gr[:4], eye, labels={"4519": "3"})
    auto(out + "20.png", 20, us + uax + ubl, [(upin, (0, -55, 0))], eye)
    (old, gr, eye), k = STEPS[25]
    auto(out + "31.png", 31, old, gr[:2], eye, cables=MOTOR + SENS, **k)
    auto(
        out + "32.png",
        32,
        old + s6 + sr,
        [(sq, x(1, 60)), (ss, x(1, 130))],
        eye,
        cables=MOTOR + SENS,
        **k,
    )
    step(
        out + "33.png",
        33,
        FULL + SECOND,
        [],
        [0.5, -0.16, 0.95],
        boxparts=[],
        cables=MOTOR + SENS + SEC,
        tags=[("1", (140, 31, 180), -72, -20, 905), ("1", (58, 15, 140), 0, 62, 905)],
    )
    fl = FPOLE + FCAR + FCP
    ev = [0.75, -0.45, -0.6]
    ob = [-0.9, -0.2, -0.6]
    auto(
        out + "34.png",
        34,
        FPOLE,
        [(FCP, x(-1, 50)), (FCAR, x(-1, 105))],
        ob,
        boxparts=[q[:2] for q in fl],
    )
    auto(out + "35.png", 35, fl, [(FSP, x(1, 50)), (FSTR, x(1, 105))], ev)
    auto(
        out + "36.png",
        36,
        FULL,
        [(FAX, x(1, 90)), (FARM, x(1, 185)), (FPIN, x(1, 235))],
        ev,
        cables=MOTOR + SENS,
    )
    if 36 in numbers:
        with Image.open(out + "36.png") as source:
            page = source.copy()
        # Show only the seated axle here. The main view identifies the hole.
        detail = motor_depth()
        left = page.width - detail.width - 24
        border = (left - 4, 20, left + detail.width + 4, 24 + detail.height + 4)
        if page.crop(border).getextrema() != ((255, 255),) * 3:
            raise ValueError("Step 36 needs room for the axle depth view")
        page.paste(detail, (left, 24))
        ImageDraw.Draw(page).rounded_rectangle(border, 12, outline=(120, 200, 165), width=4)
        page.save(out + "36.png")
        REPORT[36] = (*REPORT[36], "in main view. Check the seated axle in the side cutaway.")
    auto(
        out + "37.png",
        37,
        FULL + FAX + FARM + FPIN,
        [(fl + FSP + FSTR, x(1, 90)), (FBU, x(1, 170))],
        ev,
        cables=MOTOR + SENS,
        boxparts=[q[:2] for q in FBU],
        whole=True,
    )
    step(
        out + "38.png",
        38,
        FULL + FLAG,
        [],
        [-0.55, -0.6, -0.75],
        boxparts=[],
        cables=MOTOR + SENS + CABD,
        tags=[("D", DS, -80, -20, 906), ("D", (-21, 18, -130), -20, 75, 906)],
    )
    es = [-0.55, -0.65, -0.55]
    auto(out + "27.png", 27, UPTO26, [(SPIN, (0, -45, 0)), (SARM, (0, -95, 0))], es, cables=MOTOR)
    cut = BALL + CW + SPIN + SARM
    auto(out + "28.png", 28, cut, [(SPIN2, (0, 0, 45)), (SBLK, (0, 0, 95))], [-0.5, -0.55, 0.75])
    auto(out + "29.png", 29, UPTO26 + SPIN + SARM + SPIN2 + SBLK, [(SAX, (0, -75, 0))], es, cables=MOTOR)
    if not {4, 5, 7}.intersection(numbers):
        return
    rim = W[1]["rim"][0]
    ty = W[1]["tyre"][0]
    it = [rim + (True,)]
    e = [-1, 0, 0.0001]
    holes = [g.placed(np.array([(a + b) / 2]), rim[2])[0] for a, b in g.lib.holes("56908.dat")[:6]]
    use = [h for h in holes if abs(h[2] - 20) >= 1]
    N = lambda v: (-150, v[1], v[2])
    mid = (-150, 80, 20)

    def side(f, panels):
        im = Image.open(f)
        c = Image.new("RGB", (1500, 1200), "white")
        c.paste(im, (0, 0))
        d = ImageDraw.Draw(c)
        y = 60 if len(panels) > 1 else 330
        for q in panels:
            c.paste(q, (1500 - q.width - 24, y))
            d.rounded_rectangle(
                (1500 - q.width - 28, y - 4, 1500 - 20, y + q.height + 4),
                14,
                outline=(120, 200, 165),
                width=4,
            )
            y += q.height + 30
        c.save(f)

    (old, gr, eye), k = STEPS[3]
    auto(
        out + "4.png",
        4,
        [],
        gr[:2],
        eye,
        boxparts=[q[:2] for ps, _ in gr[:2] for q in ps] * 2,
        hand=[((275, 2, 20), (205, 2, 20))],
    )
    old = R["rim"] + R["tyre"]
    gr = gr[2:]
    auto(
        out + "5.png",
        5,
        old,
        gr,
        eye,
        boxparts=[q[:2] for ps, _ in gr for q in ps] * 2,
        labels={"3706": "6"},
        hand=[],
        W=930,
        H=1200,
        view=False,
    )
    if 5 in numbers:
        side(
            out + "5.png",
            [straight(it, e, 520, 520, [(N(h), "ring") for h in use] + [(mid, "line"), (mid, "cross")])],
        )
    back = [q + (True,) for q in wh(1)]

    def turned(a):
        return [
            (p, c, g.rotation(a, "x", (0, 80, 20)) @ m if p in ("2780", "6558") else m, True)
            for p, c, m, _ in back
        ]

    (old, gr, eye), k = STEPS[5]
    auto(
        out + "7.png",
        7,
        old,
        gr,
        eye,
        boxparts=[],
        halves=True,
        W=1040,
        H=1200,
        view=False,
        whole=True,
    )
    if 7 in numbers:
        side(
            out + "7.png",
            [
                tick(straight(turned(0), e, 430, 430, zoom=4.2), True),
                tick(straight(turned(60), e, 430, 430, zoom=4.2), False),
            ],
        )


def cover(file):
    step(file, None, [], all_, [-0.62, -0.45, 0.85], boxparts=[])


def regular(file, index, number):
    (old, groups, eye), options = STEPS[index - 1]
    options = dict(options)
    options.setdefault("labels", {"4519": "3"})
    multiplier = options.pop("double", 1)
    tray = options.pop("tray", None)
    box = (
        [q[:2] for q in tray]
        if tray is not None
        else [(q[0], q[1]) for pieces, _ in groups for q in pieces] * multiplier
    )
    auto(file, number, old, groups, eye, boxparts=box, whole=tray is not None, **options)


def frames(directory, numbers):
    REPORT.clear()
    for index in [1, 2, 3, 5, *range(7, 18), 19, 20, 21]:
        number = index + (index >= 4) + (index >= 19)
        if number in numbers:
            regular(directory / f"{number}.png", index, number)
    build(directory, numbers)
