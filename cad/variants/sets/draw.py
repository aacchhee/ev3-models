"""Building-step drawings: pale placed parts, pulled-out new parts, green arrows, counted parts box."""

import numpy as np
import assembly as g
import open3d as o3d
from functools import cache
from PIL import Image, ImageDraw, ImageFont

PAL = {
    0: "2b3540",
    1: "1662c8",
    4: "d32222",
    2: "00a06c",
    7: "a2a6af",
    14: "ffc929",
    15: "f1f4f6",
    19: "cab680",
    47: "dee8ee",
    71: "abb3bd",
    72: "69737e",
    80: "999fa5",
    135: "a5acb6",
    179: "adb4bc",
    256: "252c34",
    32: "19272d",
    324: "d95930",
    383: "c9ced4",
    494: "c9ced4",
    8: "535866",
    151: "d8dce2",
}
rgb = lambda c: np.array([int(PAL.get(c, "b4bbc7")[i : i + 2], 16) for i in (0, 2, 4)], float)
INK = np.array([38, 50, 60.0])
GREEN = (0, 179, 107)
DARK = (24, 48, 43)
F = lambda s, b=True: ImageFont.truetype("DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)

CUSTOM = {}


def cable(name, pts, ends=(True, True), r=5):
    """Registers a cable as a drawable part. pts: socket mouth, way points, socket mouth. The first and last stretch are plugs."""
    P = np.array(pts, float)
    q = (
        [P[0]]
        + [P[0] + (P[1] - P[0]) * f for f in (0.5,)]
        + list(P[1:-1])
        + [P[-1] + (P[-2] - P[-1]) * 0.5, P[-1]]
    )
    q = np.array(q)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    C = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for u in np.linspace(0, 1, 14, endpoint=False):
            C.append(
                0.5
                * (
                    2 * b
                    + (c - a) * u
                    + (2 * a - 5 * b + 4 * c - d) * u * u
                    + (3 * b - a - 3 * c + d) * u**3
                )
            )
    C = np.array(C + [q[-2]])
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    n = np.cross(T[0], [0.3, 0.5, 0.81])
    rings = []
    for c, tt in zip(C, T):
        n = n - tt * (n @ tt)
        n /= np.linalg.norm(n)
        m = np.cross(tt, n)
        a = np.linspace(0, 2 * np.pi, 13)[:-1]
        rings.append(c + r * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * m))
    R = np.array(rings)
    A, B = R[:-1], R[1:]
    A2, B2 = np.roll(A, -1, 1), np.roll(B, -1, 1)
    tri = [np.stack([A, A2, B], 2).reshape(-1, 3, 3), np.stack([A2, B2, B], 2).reshape(-1, 3, 3)]
    for on, a, b in ((ends[0], P[0], P[1]), (ends[1], P[-1], P[-2])):
        if not on:
            a = a
        d = (b - a) / np.linalg.norm(b - a)
        u = np.array([1.0, 0, 0]) if abs(d[0]) < 0.8 else np.array([0, 1.0, 0])
        v = np.cross(d, u)
        v /= np.linalg.norm(v)
        u = np.cross(v, d)
        X = np.array(
            [a + d * z + u * x * 12 + v * y * 13 for z in (-14, 34) for x in (-1, 1) for y in (-1, 1)]
        )
        for f in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)):
            f = [X[i] for i in f]
            tri += [np.array([[f[0], f[1], f[2]], [f[0], f[2], f[3]]])]
    tri = np.concatenate(tri)
    CUSTOM[name + ".dat"] = (tri, np.full(len(tri), 16))
    coloured.cache_clear()
    return float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum()) * 0.04


@cache
def coloured(part):
    """Triangles and LDraw colours (16 = the part's own colour)."""
    if part in CUSTOM:
        return CUSTOM[part]
    T, C = [], []
    for line in g.lib.text(part).splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "1" and len(f) >= 15:
            name, m = g.reference(f)
            t, c = coloured(g.lib.resolve(name, None))
            if len(t):
                T.append(g.placed(t, m))
                C.append(np.where(c == 16, int(f[1]) if f[1].isdigit() else 16, c))
        elif f[0] in "34":
            v = np.array(f[2:], float).reshape(-1, 3)
            c = int(f[1]) if f[1].isdigit() else 16
            if part.endswith("99148p01.dat") and c == 47:
                c = 72
            T.append(v[None, :3])
            C.append([c])
            if len(v) == 4:
                T.append(v[None, [0, 2, 3]])
                C.append([c])
    return (np.concatenate(T), np.concatenate(C)) if T else (np.zeros((0, 3, 3)), np.zeros(0, int))


def camera(eye, up=(0, -1, 0)):
    f = np.array(eye, float)
    f /= np.linalg.norm(f)
    r = np.cross(up, f)
    r /= np.linalg.norm(r)
    return np.stack([r, np.cross(r, f), f])


def raster(items, eye, W, H, box, ss, up=(0, -1, 0)):
    """items: (part,colour,matrix,new). box: x0,y0,scale in camera units. RGB float + mask."""
    cam = camera(eye, up)
    tri, col, own = [], [], []
    for i, (p, c, m, _) in enumerate(items):
        t, k = coloured(p + ".dat")
        tri.append(g.placed(t, m) @ cam.T)
        col.append(np.where(np.isin(k, (16, 24)), c, k))
        own.append(np.full(len(t), i))
    tri, col, own = np.concatenate(tri), np.concatenate(col), np.concatenate(own)
    sc = o3d.t.geometry.RaycastingScene()
    sc.add_triangles(
        o3d.core.Tensor(tri.reshape(-1, 3).astype(np.float32)),
        o3d.core.Tensor(np.arange(len(tri) * 3, dtype=np.uint32).reshape(-1, 3)),
    )
    x0, y0, s = box
    w, h = W * ss, H * ss
    near = tri[..., 2].max() + 10
    X, Y = np.meshgrid((np.arange(w) + 0.5) / ss / s + x0, (np.arange(h) + 0.5) / ss / s + y0)
    r = np.stack(
        [X, Y, np.full_like(X, near), np.zeros_like(X), np.zeros_like(X), np.full_like(X, -1)], -1
    ).astype(np.float32)
    hit = sc.cast_rays(o3d.core.Tensor(r))
    d = hit["t_hit"].numpy()
    id = hit["primitive_ids"].numpy().astype(np.int64)
    ok = np.isfinite(d)
    d = np.where(ok, d, 1e5)
    id = np.where(ok, id, 0)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    n *= np.where(n[:, 2] < 0, -1, 1)[:, None]
    lamp = np.array([-0.45, -0.82, 0.65])
    lamp /= np.linalg.norm(lamp)
    li = 0.74 + 0.30 * np.clip(n @ lamp, 0, None) + 0.11 * n[:, 2] - 0.085 * n[:, 1] - 0.055 * n[:, 0]
    C = np.stack([rgb(int(c)) for c in np.unique(col)])[np.searchsorted(np.unique(col), col)]
    shade = np.clip(C * li[:, None], 0, 250)
    newp = np.array([x[3] for x in items])[own]
    pale = ~newp
    grey = shade.mean(1)
    shade[pale] = np.stack([0.33 * grey + 156, 0.33 * grey + 163, 0.33 * grey + 171], 1)[pale]
    img = np.where(ok[..., None], shade[id], 255.0)
    N = n[id]
    O = np.where(ok, own[id], -1)
    isnew = ok & newp[id]
    light = np.isin(col, (15, 71, 7, 151, 135, 179, 383, 494))[id] & isnew
    e = np.zeros((h, w))
    for ax in (0, 1):
        for st in (1, -1):
            dn = np.roll(d, st, ax) - d
            a = np.where(ok & (dn > 3), 0.8, 0)
            a = np.maximum(a, np.where(ok & (np.roll(O, st, ax) != O), 0.55, 0))
            a = np.maximum(
                a, np.where(ok & (np.abs(dn) < 3) & ((np.roll(N, st, ax) * N).sum(-1) < 0.72), 0.42, 0)
            )
            e = np.maximum(e, a)
    ink = np.where(isnew[..., None], INK, [112, 124, 136.0])
    dk = isnew & (img.mean(-1) < 75)
    ink = np.where(dk[..., None], [125, 138, 150.0], ink)
    img = img * (1 - e[..., None]) + ink * e[..., None]
    # thin dark line round new white and light grey parts
    k = max(2, round(1.6 * ss))
    out = np.zeros((h, w), bool)
    lo = np.where(light, O, -1)
    for dx in range(-k, k + 1):
        for dy in range(-k, k + 1):
            if dx * dx + dy * dy <= k * k:
                q = np.roll(lo, (dy, dx), (0, 1))
                out |= (q >= 0) & (q != O) & (np.roll(d, (dy, dx), (0, 1)) < d + 1)
    img[out] = INK
    global PALE
    PALE = None
    q = tri[pale]
    if len(q):
        PALE = o3d.t.geometry.RaycastingScene()
        PALE.add_triangles(
            o3d.core.Tensor(q.reshape(-1, 3).astype(np.float32)),
            o3d.core.Tensor(np.arange(len(q) * 3, dtype=np.uint32).reshape(-1, 3)),
        )
    img = img.reshape(H, ss, W, ss, 3).mean((1, 3))
    return img, ok


def frame(items, eye, pad=0, up=(0, -1, 0)):
    cam = camera(eye, up)
    p = np.concatenate(
        [g.placed(coloured(q + ".dat")[0].reshape(-1, 3), m) @ cam.T for q, _, m, _ in items]
    )
    return p.min(0)[:2] - pad, p.max(0)[:2] + pad


def thumb(p, c, eye=(-0.55, -0.6, 0.8), px=110, long=150):
    it = [(p, c, np.eye(4), True)]
    V = coloured(p + ".dat")[0].reshape(-1, 3)
    a, b = np.ptp(V, axis=0).argsort()[::-1][:2]
    lo, hi = frame(it, eye)
    w, h = hi - lo
    s = min(long / w, px / h, 2.1)
    W, H = int(w * s) + 8, int(h * s) + 8
    im, _ = raster(it, eye, W, H, (lo[0] - 4 / s, lo[1] - 4 / s, s), 3)
    return Image.fromarray(im.astype(np.uint8))


def step(
    file,
    num,
    placed_,
    new,
    eye,
    arrows=(),
    W=1500,
    H=1200,
    labels=None,
    up=(0, -1, 0),
    extra=(),
    focus=None,
    boxparts=None,
    size=None,
):
    """placed_: (part,colour,matrix). new: (part,colour,matrix,offset). arrows: (from,to) world points. extra: (text, world point, dx, dy)."""
    items = [(p, c, m, False) for p, c, m in placed_]
    for p, c, m, o in new:
        m = m.copy()
        m[:3, 3] += o
        items.append((p, c, m, True))
    tray = {}
    for p, c in boxparts if boxparts is not None else [(p, c) for p, c, _, _ in new]:
        tray[(p, c)] = tray.get((p, c), 0) + 1
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    th = [(thumb(p, c), n, (labels or {}).get(p)) for (p, c), n in tray.items()]
    x = 36
    if num is not None:
        d.text((36, 22), str(num), font=F(84), fill=DARK)
        x += int(d.textlength(str(num), font=F(84))) + 30
    bh = 0
    if th:
        gap = 30
        ws = [
            max(t.width, d.textlength(f"{n}×", font=F(30)), d.textlength(l or "", font=F(20, False)))
            for t, n, l in th
        ]
        lab = any(l for *_, l in th)
        bw = int(sum(ws) + gap * (len(ws) + 1))
        mh = max(t.height for t, *_ in th)
        bh = mh + 70 + (44 if lab else 0)
        d.rounded_rectangle(
            (x, 26, x + bw, 26 + bh), 14, fill=(223, 242, 232), outline=(120, 200, 165), width=2
        )
        cx = x + gap
        for (t, n, l), w in zip(th, ws):
            a = np.array(t)
            bg = np.array([223, 242, 232])
            mk = (a >= 254).all(-1)
            fl = Image.fromarray((mk * 255).astype(np.uint8)).copy()
            for q in ((0, 0), (t.width - 1, 0), (0, t.height - 1), (t.width - 1, t.height - 1)):
                if fl.getpixel(q) == 255:
                    ImageDraw.floodfill(fl, q, 128)
            a[np.array(fl) == 128] = bg
            img.paste(Image.fromarray(a), (int(cx + (w - t.width) / 2), int(38 + (mh - t.height) / 2)))
            d.text((cx + w / 2, 42 + mh), f"{n}×", font=F(30), fill=DARK, anchor="ma")
            if l:
                d.ellipse(
                    (cx + w / 2 - 19, 80 + mh, cx + w / 2 + 19, 118 + mh),
                    fill="white",
                    outline=DARK,
                    width=3,
                )
                d.text((cx + w / 2, 99 + mh), l, font=F(26), fill=DARK, anchor="mm")
            cx += w + gap
    top = max(26 + bh + 24, 130 if num is not None else 0)
    lo, hi = (
        frame([i for i in items if i[3]] if focus == "new" else items, eye, 0, up)
        if focus is None or focus == "new"
        else (np.array(focus[0]), np.array(focus[1]))
    )
    if focus == "new":
        lo = lo - 120
        hi = hi + 120
    s = min((W - 80) / (hi[0] - lo[0]), (H - top - 40) / (hi[1] - lo[1]))
    aw, ah = W - 20, H - top - 10
    x0 = (lo[0] + hi[0]) / 2 - aw / 2 / s
    y0 = (lo[1] + hi[1]) / 2 - ah / 2 / s
    im, ok = raster(items, eye, aw, ah, (x0, y0, s), 2, up)
    img.paste(Image.fromarray(im.astype(np.uint8)), (10, top))
    cam = camera(eye, up)
    P = lambda v: ((cam @ np.array(v, float))[:2] - [x0, y0]) * s + [10, top]
    k = 3
    big = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    D = ImageDraw.Draw(big)
    hide = PALE

    def seen(a, b):
        # rays from the arrow towards the eye: hidden when parts already built stand in front
        if hide is None:
            return True
        f = np.linspace(0, 0.7, 9)[:, None]
        v = (np.array(a, float) * (1 - f) + np.array(b, float) * f) @ cam.T
        t = hide.cast_rays(o3d.core.Tensor(np.c_[v, np.zeros((9, 2)), np.ones(9)].astype(np.float32)))[
            "t_hit"
        ].numpy()
        return (~np.isfinite(t)).sum() >= 5

    for a, b in arrows:
        if not seen(a, b):
            continue
        a, b = P(a) * k, P(b) * k
        u = (b - a) / (np.linalg.norm(b - a) + 1e-9)
        n = np.array([-u[1], u[0]])
        L = 30 * k
        w = 13 * k
        D.line([tuple(a), tuple(b - u * L * 0.8)], fill=GREEN + (255,), width=8 * k)
        D.polygon([tuple(b), tuple(b - u * L + n * w), tuple(b - u * L - n * w)], fill=GREEN + (255,))
    big = big.resize((W, H), Image.LANCZOS)
    img.paste(big, (0, 0), big)
    d = ImageDraw.Draw(img)
    for t, v, dx, dy in extra:
        q = P(v)
        e = q + [dx, dy]
        d.line([tuple(q), tuple(e)], fill=DARK, width=3)
        d.ellipse((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), fill=DARK)
        w = d.textlength(t, font=F(26))
        X = min(max(e[0], w / 2 + 20), W - w / 2 - 20)
        d.rounded_rectangle(
            (X - w / 2 - 12, e[1] - 22, X + w / 2 + 12, e[1] + 22),
            10,
            fill="white",
            outline=DARK,
            width=2,
        )
        d.text((X, e[1]), t, font=F(26), fill=DARK, anchor="mm")
    img.save(file)
    return img


import pull as _p


def auto(
    file,
    num,
    old,
    groups,
    eye,
    hand=(),
    halves=False,
    loose=(),
    longest=1e9,
    cables=(),
    oldcables=(),
    **kw,
):
    """groups: list of (list of (part,colour,matrix), offset). Arrows and direction check come from pull.py."""
    rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in old]
    mv = []
    new = []
    for ps, o in groups:
        i0 = len(rows)
        rows += [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in ps]
        if np.any(o):
            mv.append((list(range(i0, len(rows))), o))
        new += [(p, c, m, np.array(o, float)) for p, c, m in ps]
    new += list(loose) + [(c, 0, np.eye(4), np.zeros(3)) for c in cables]
    old = [*old, *[(c, 0, np.eye(4)) for c in oldcables]]
    if halves:  # left and right side separately, so arrows never run through the robot
        ar = []
        for sd in (1, -1):
            keep = [i for i, r in enumerate(rows) if abs(r[2][0]) < 1 or r[2][0] * sd > 0]
            at = {i: n for n, i in enumerate(keep)}
            ar += _p.pull(
                g.lib,
                [rows[i] for i in keep],
                [([at[i] for i in ii if i in at], o) for ii, o in mv if any(i in at for i in ii)],
            )[1]
    else:
        ar = _p.pull(g.lib, rows, mv)[1] if mv else []
    ar = [(a, b) for a, b in ar if np.linalg.norm(np.array(a, float) - np.array(b, float)) < longest]
    return step(file, num, old, new, eye, arrows=[*ar, *hand], **kw)
