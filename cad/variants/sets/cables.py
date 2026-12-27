"""Cable routes per robot. End: port of the EV3 (1-4, A-D) or ('part',index) for a motor or sensor. Way points in model coordinates."""

import numpy as np
from draw import cable

PORT = {
    **{str(i + 1): ((x, 18, -139), (0, 0, -1)) for i, x in enumerate((-57, -19, 19, 57))},
    **{k: ((x, 18, 139), (0, 0, 1)) for k, x in zip("ABCD", (-57, -29, 0, 27))},
}
SOCK = {
    "95658": ((0, -60, -239), (0, 0, -1)),
    "95652": ((0, -43, 29), (0, 0, 1)),
    "99380": ((0, -43, 29), (0, 0, 1)),
}
ROUTE = {
    "upright-rover": {
        "4a": ("4", [(57, 178, -15), (52, 147, -80)], (45, 152, -165)),
        "4b": ("4", [(57, 178, -15), (50, 147, -80), (35, 100, -95)], ("95652", 0)),
        "B": ("B", [(-10, -200, 60)], ("95658", 1)),
        "C": ("C", [(-20, -215, 70)], ("95658", 0)),
    },
    "compact-maze-rover": {
        "B": ("B", [(45, -200, -90)], ("95658", 1)),
        "C": ("C", [(-25, -200, -90)], ("95658", 0)),
        "2": ("2", [(75, 192, -5), (128, 130, 52), (132, 0, 50), (125, -85, -30)], ("99380", 0)),
        "4": (
            "4",
            [(-90, 185, 10), (-128, 130, 52), (-132, 0, 40), (-120, -110, -40), (-60, -165, -170)],
            ("95652", 0),
        ),
    },
    "frame-clock": {
        "35": (("95658", 0), [(-60, 292, 0), (-60, 290, 130)], (-60, 285, 200)),
        "B": (("95658", 0), [(-60, 292, 0), (-60, 290, 130), (0, 262, 225)], "B"),
        "C": (("95658", 1), [(-60, 292, 130), (0, 285, 235)], "C"),
    },
    "twin-track-sled": {
        "B": (("95658", 1), [(30, -60, 75), (10, -258, 240), (-60, -262, 275), (-160, -240, 310)], "B"),
        "C": (("95658", 0), [(-105, -50, 85), (-180, -110, 220)], "C"),
    },
}


def end(st, e):
    if isinstance(e, str):
        p = next(p for s in st for p in s if p[0].startswith("95646"))
        q, d = PORT[e]
    elif isinstance(e[0], str):
        p = [p for s in st for p in s if p[0] == e[0]][e[1]]
        q, d = SOCK[e[0]]
    else:
        return [np.array(e, float)]
    m = np.array(p[3], float).reshape(3, 3)
    a = m @ np.array(q, float) + p[2]
    return [a, a + m @ np.array(d, float) * 46]


def make(n, k, st):
    a, w, b = ROUTE[n][k]
    A, B = end(st, a), end(st, b)
    L = cable("cable-" + k, [*A, *w, *B[::-1]], (True, len(B) > 1))
    return "cable-" + k, L
