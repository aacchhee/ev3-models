"""Building-step drawings: pale placed parts, pulled-out new parts, green arrows, counted parts box."""

from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[3] / 'tools'))
import socket_marks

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
    901: "1662c8",
    902: "d35400",
    903: "00628c",
    904: "00875f",
    905: "b0306a",
    906: "27323b",
}
rgb = lambda c: np.array([int(PAL.get(c, "b4bbc7")[i : i + 2], 16) for i in (0, 2, 4)], float)
PAD = 30
SMALL = 56
MODE = "rings"
INK = np.array([38, 50, 60.0])
GREEN = (0, 179, 107)
DARK = (24, 48, 43)
F = lambda s, b=True: ImageFont.truetype("DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)


@cache
def coloured(part):
    """Triangles and LDraw colours (16 = the part's own colour)."""
    if part in TUBE:
        return TUBE[part]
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


TUBE = {}


def tube(name, pts, r=3.6, plug=24):
    """cable as a smooth tube through pts, thicker at both ends (the plugs)"""
    q = np.array(pts, float)
    e = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    c = []
    for i in range(len(q) - 1):
        a, b, c_, d = e[i : i + 4]
        for t in np.linspace(0, 1, 24, endpoint=False):
            c.append(
                0.5
                * (
                    2 * b
                    + (c_ - a) * t
                    + (2 * a - 5 * b + 4 * c_ - d) * t * t
                    + (-a + 3 * b - 3 * c_ + d) * t**3
                )
            )
    c = np.array(c + [q[-1]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    rr = np.where((L < plug) | (L > L[-1] - plug), 8.0, r)
    R = []
    n = np.array([1, 0, 0.0])
    for i in range(len(c)):
        t = c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        n = n - t * (n @ t)
        if np.linalg.norm(n) < 0.05:
            n = np.cross(t, [0, 1, 0.0])
        n /= np.linalg.norm(n)
        b = np.cross(t, n)
        R.append(
            [
                c[i] + rr[i] * (np.cos(a) * n + np.sin(a) * b)
                for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)
            ]
        )
    R = np.array(R)
    T = []
    for i in range(len(R) - 1):
        for j in range(14):
            k = (j + 1) % 14
            T += [[R[i, j], R[i, k], R[i + 1, j]], [R[i, k], R[i + 1, k], R[i + 1, j]]]
    for ring, m in ((R[0], c[0]), (R[-1], c[-1])):
        T += [[m, ring[j], ring[(j + 1) % 14]] for j in range(14)]
    TUBE[name + ".dat"] = (np.array(T), np.full(len(T), 16))
    return name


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
                # A cropped beam at one edge must not cast an outline on the opposite edge.
                if dx > 0:
                    q[:, :dx] = -1
                elif dx < 0:
                    q[:, dx:] = -1
                if dy > 0:
                    q[:dy] = -1
                elif dy < 0:
                    q[dy:] = -1
                out |= (q >= 0) & (q != O) & (np.roll(d, (dy, dx), (0, 1)) < d + 1)
    img[out] = INK
    img = img.reshape(H, ss, W, ss, 3).mean((1, 3))
    raster.z = np.where(ok, near - d, -1e9)[::ss, ::ss]
    raster.new = isnew[::ss, ::ss]
    return img, ok


def frame(items, eye, pad=0, up=(0, -1, 0)):
    cam = camera(eye, up)
    p = np.concatenate(
        [g.placed(coloured(q + ".dat")[0].reshape(-1, 3), m) @ cam.T for q, _, m, _ in items]
    )
    return p.min(0)[:2] - pad, p.max(0)[:2] + pad


import lengths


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
    cables=(),
    tags=(),
    rings=(),
    fixed_count=0,
):
    """placed_: (part,colour,matrix). new: (part,colour,matrix,offset). arrows: (from,to) world points. extra: (text, world point, dx, dy)."""
    items = [(p, c, m, i >= len(placed_) - fixed_count) for i, (p, c, m) in enumerate(placed_)]
    for p, c, m, o in new:
        m = m.copy()
        m[:3, 3] += o
        items.append((p, c, m, True))
    # coloured keeps the first mesh of a name, so every lead gets its own. A second view has no num.
    items += [(tube(f"cable{len(TUBE)}", pts), c, np.eye(4), bool(length)) for pts, c, length in cables]
    tray = {}
    for p, c in boxparts if boxparts is not None else [(p, c) for p, c, _, _ in new]:
        tray[(p, c)] = tray.get((p, c), 0) + 1
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    th = [
        (thumb(p, c), n, lengths.length(g.lib.text(p + ".dat").splitlines()[0]))
        for (p, c), n in tray.items()
    ]
    x = 36
    if num is not None:
        d.text((36, 22), str(num), font=F(84), fill=DARK)
        x += int(d.textlength(str(num), font=F(84))) + 30
    bh = 0
    leads = {}
    for _, colour, length in cables:
        if length and num is not None:
            leads.setdefault(length, []).append(colour)
    if leads and th:
        raise ValueError("Give cables their own wiring step")
    for length, colours in leads.items():
        # Use the matching route colour to distinguish the two sensor leads.
        ink = "#" + PAL[colours[0]] if len(leads) > 1 else DARK
        d.rounded_rectangle((x, 26, x + 340, 112), 14, fill=(223, 242, 232),
                            outline=(120, 200, 165), width=2)
        # A short lead with both plugs, separate from the counted construction pieces.
        d.line([(x+40, 64), (x+65, 64), (x+87, 81), (x+119, 81)], fill=ink, width=9)
        for a,b in ((x+18, 51), (x+116, 68)):
            d.rectangle((a,b,a+30,b+25), fill="white", outline=DARK, width=3)
            d.line((a+6,b+6,a+24,b+6), fill=DARK, width=3)
        d.text((x+240, 69), f"{len(colours)}× {length} cm", font=F(32), fill=DARK, anchor="mm")
        x += 360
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
                lengths.badge(d, cx + w / 2, 99 + mh, l, F(26))
            cx += w + gap
    top = max(26 + bh + 24, 130) if num is not None or th else 10
    lo, hi = (
        frame(
            [i for i in items[len(placed_):] if i[3] and not i[0].startswith("cable")]
            if focus == "new" else items,
            eye,
            0,
            up,
        )
        if focus is None or focus == "new"
        else (np.array(focus[0]), np.array(focus[1]))
    )
    if focus == "new":
        q = [
            camera(eye, up) @ np.array(v, float)
            for v in [r[0] for r in rings] + [p for ab in arrows for p in ab]
        ]
        if q:
            q = np.array(q)[:, :2]
            lo = np.minimum(lo, q.min(0))
            hi = np.maximum(hi, q.max(0))
        lo = lo - PAD
        hi = hi + PAD
    s = min((W - 80) / (hi[0] - lo[0]), (H - top - 40) / (hi[1] - lo[1]))
    aw, ah = W - 20, H - top - 10
    x0 = (lo[0] + hi[0]) / 2 - aw / 2 / s
    y0 = (lo[1] + hi[1]) / 2 - ah / 2 / s
    im, ok = raster(items, eye, aw, ah, (x0, y0, s), 2, up)
    img.paste(Image.fromarray(im.astype(np.uint8)), (10, top))
    cam = camera(eye, up)
    P = lambda v: ((cam @ np.array(v, float))[:2] - [x0, y0]) * s + [10, top]
    Z = np.full((H, W), -1e9)
    Z[top : top + ah, 10 : 10 + aw] = raster.z
    NW = np.zeros((H, W), bool)
    NW[top : top + ah, 10 : 10 + aw] = raster.new
    k = 3

    def layer(draw, zfun, hide, least=0):
        """one mark on its own layer; pixels behind a part (hide mask) are left out. Returns the visible share, nothing is drawn below `least`"""
        big = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
        draw(ImageDraw.Draw(big))
        box = big.getbbox()
        if not box:
            return 0
        x0_, y0_, x1_, y1_ = box[0] // k, box[1] // k, min(W, box[2] // k + 1), min(H, box[3] // k + 1)
        im_ = big.crop((x0_ * k, y0_ * k, x1_ * k, y1_ * k)).resize(
            (x1_ - x0_, y1_ - y0_), Image.LANCZOS
        )
        Y, X = np.mgrid[y0_:y1_, x0_:x1_]
        al = np.array(im_)
        full = al[..., 3].sum()
        al[..., 3] = np.where(hide(Y, X) & (Z[Y, X] > zfun(X, Y)), 0, al[..., 3])
        share = al[..., 3].sum() / max(1, full)
        if share >= least:
            im_ = Image.fromarray(al)
            img.paste(im_, (x0_, y0_), im_)
        return share

    # rings mark the holes that take a new pin, axle or part; hidden mouths stay hidden
    seen = {}
    for c0, ax, hole in rings:
        seen.setdefault(hole, 0)
        n = np.array(ax) / np.linalg.norm(ax)
        e1 = np.cross(n, [1, 0, 0] if abs(n[0]) < 0.9 else [0, 1, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        if (cam @ n)[2] < 0.05:
            continue
        q = [
            tuple(P(np.array(c0) + n * 0.8 + 9 * (np.cos(t) * e1 + np.sin(t) * e2)) * k)
            for t in np.linspace(0, 2 * np.pi, 49)
        ]
        zc = cam @ (np.array(c0) + n * 0.8)
        N = cam @ n
        zf = lambda X, Y, zc=zc, N=N: (
            zc[2]
            - (N[0] * ((X - 10) / s + x0 - zc[0]) + N[1] * ((Y - top) / s + y0 - zc[1])) / N[2]
            + 1.5
        )
        mark = (
            (
                lambda D: (
                    D.polygon(q, fill=GREEN + (255,)),
                    D.line(q, fill=(255, 255, 255, 255), width=int(max(3, 1.2 * s) * k), joint="curve"),
                )
            )
            if MODE == "dots"
            else (
                lambda D: (
                    D.line(q, fill=(255, 255, 255, 255), width=int(max(8, 3.6 * s) * k), joint="curve"),
                    D.line(q, fill=GREEN + (255,), width=int(max(5, 2.2 * s) * k), joint="curve"),
                )
            )
        )
        if hole.arm is not None:
            points = [tuple(P(point) * k) for point in socket_marks.cross_outline(c0, n, hole.arm)]
            def mark(pen):
                socket_marks.draw_cross(pen, points, GREEN, int(max(3, 1.1 * s) * k))
        seen[hole] = max(seen[hole], layer(mark, zf, lambda Y, X: np.ones(Y.shape, bool), 0.35))
    step.scale = s
    step.busy = NW.copy()
    for c0, ax, _ in rings:
        q = P(c0)
        step.busy[
            max(0, int(q[1] - 14 * s)) : int(q[1] + 14 * s),
            max(0, int(q[0] - 14 * s)) : int(q[0] + 14 * s),
        ] = True
    for a, b in arrows:
        p1, p2 = np.minimum(P(a), P(b)), np.maximum(P(a), P(b))
        step.busy[
            max(0, int(p1[1] - 14)) : int(p2[1] + 14), max(0, int(p1[0] - 14)) : int(p2[0] + 14)
        ] = True
    step.hidden = [h for h, v in seen.items() if v < 0.35]
    if step.hidden:
        print("step", num, "target holes not visible:", step.hidden)
    # arrows come out from behind the new part they belong to, and stay readable over placed parts
    for a, b in arrows:
        za, zb = (cam @ np.array(a, float))[2], (cam @ np.array(b, float))[2]
        a, b = P(a), P(b)
        v = b - a
        l2 = v @ v + 1e-9
        u = v / np.sqrt(l2)
        n = np.array([-u[1], u[0]])
        L = 30
        w = 13
        zf = lambda X, Y, a=a, v=v, l2=l2, za=za, zb=zb: (
            za + np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / l2, 0, 1) * (zb - za) + 2
        )
        if MODE == "dots":
            layer(
                lambda D: D.line([tuple(a * k), tuple(b * k)], fill=GREEN + (255,), width=4 * k),
                zf,
                lambda Y, X: np.zeros(Y.shape, bool),
            )
            continue
        layer(
            lambda D: (
                D.line([tuple(a * k), tuple((b - u * L * 0.8) * k)], fill=GREEN + (255,), width=8 * k),
                D.polygon(
                    [tuple(b * k), tuple((b - u * L + n * w) * k), tuple((b - u * L - n * w) * k)],
                    fill=GREEN + (255,),
                ),
            ),
            zf,
            lambda Y, X: NW[Y, X],
        )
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
    for t, v, dx, dy, c in tags:
        q = P(v) + [dx, dy]
        d.rounded_rectangle((q[0] - 29, q[1] - 29, q[0] + 29, q[1] + 29), 13, fill="#" + PAL[c])
        d.text(tuple(q), t, font=F(38), fill="white", anchor="mm")
    img.save(file)
    return img


import pull as _p
from sight import Sight, plan
from sight import tips


def marks(rows, sh):
    openings = socket_marks.marks(g.lib, rows, sh, _p.joints(g.lib, rows))
    result = []
    for point, normal, socket in openings:
        # In 54725.dat the cylindrical pin bore runs from 12 to 28 LDU along
        # the hub axis. The counterbore opens at 30, level with the axle socket.
        if socket.part == "95658" and socket.arm is None:
            local = np.reshape(rows[socket.row][3], (3, 3)).T @ (
                socket.centre - sh[socket.row] - rows[socket.row][2])
            if np.allclose(np.abs(local), (20, 0, 20)):
                point = point + 2 * normal
        # The near face of rim 56908 is a recessed axle entry. Place the
        # cross at its outer lip, aligned with the cross bore further in.
        if socket.part == "56908" and socket.arm is not None:
            origin = np.asarray(rows[socket.row][2]) + sh[socket.row]
            depth = (point - origin) @ normal
            if depth < 2:
                point = point + (20 - depth) * normal
        result.append((point, normal, socket))
    return result


REPORT = {}


def inset(im, pic, busy, size=None):
    """paste pic in a free corner"""
    W, H = im.size
    for f in (1, 0.82, 0.66):
        w, h = int(pic.width * f) + 8, int(pic.height * f) + 8
        for x, y in ((W - w - 20, H - h - 20), (W - w - 20, 20), (20, H - h - 20)):
            if not busy[y : y + h, x : x + w].any():
                im.paste(pic.resize((w - 8, h - 8), Image.LANCZOS), (x + 4, y + 4))
                ImageDraw.Draw(im).rounded_rectangle(
                    (x, y, x + w, y + h), 14, outline=(120, 200, 165), width=4
                )
                return True
    return False


def auto(file, num, old, groups, eye, hand=(), halves=False, view=True, whole=False, reverse=None,
         reserved=None, arrow_gap=0, near_side_only=False, seated=None, **kw):
    """groups: list of (list of (part,colour,matrix), offset). Arrows and direction check come from pull.py.
    view: check that all holes and new parts can be seen, change the camera or add a second view if not. view=False: only report. whole: the groups are units built before, their inner parts may be hidden."""
    rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in old]
    mv = []
    new = []
    for ps, o in groups:
        i0 = len(rows)
        rows += [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()] for p, c, m in ps]
        if np.any(o):
            mv.append((list(range(i0, len(rows))), o))
        new += [(p, c, m, np.array(o, float)) for p, c, m in ps]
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
    if arrow_gap:
        # Stop just before the socket mark, measured along the insertion axis.
        ar = [(a, b - arrow_gap * (b - a) / np.linalg.norm(b - a)) for a, b in
              ((np.asarray(x), np.asarray(y)) for x, y in ar)]
    sh = np.zeros((len(rows), 3))
    for ii, o in mv:
        sh[ii] = o
    # Show the axles as they start, but mark the sockets they engage at the end.
    socket_rows = rows
    if seated is not None:
        socket_rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()]
                       for p, c, m in seated] + rows[len(old):]
    rg = marks(socket_rows, sh)
    moved = [(p, c, g.shift(*o) @ m) for p, c, m, o in new]
    two = None
    kw.pop("focus", None)
    S = Sight(
        [g.placed(coloured(p + ".dat")[0], m) for p, c, m in list(old) + moved],
        range(len(old), len(rows)) if not whole else [],
        rg,
        tips=tips(_p.joints(g.lib, rows), sh, range(len(rows)) if whole else range(len(old))),
    )
    h, q = S.look(eye)
    if view:
        e0 = eye
        if reverse is not None:
            two = reverse
            other_holes, other_parts = S.look(two)
            if other_parts & q:
                raise ValueError(f"Step {num}: hidden connection tips in both views")
            left = other_holes & h
        else:
            eye, two, left = plan(S, eye)
        hid = S.look(eye)
        REPORT[num] = (
            len(h),
            len(q),
            "same view"
            if eye is e0 or np.allclose(eye, np.array(e0) / np.linalg.norm(e0))
            else "new view",
            "+ second view" if two is not None else "",
            f"{len(left)} STILL HIDDEN" if left else "",
        )
    else:
        REPORT[num] = (len(h), len(q), "fixed view")
    def arrows_for(direction):
        # Opposing wheels have their own views. Only point into sockets
        # facing this camera, never through the body to the far hub.
        if near_side_only:
            return [(a, b) for a, b in ar if np.dot(np.subtract(a, b), direction) > 0]
        return ar

    call = lambda f=file, n=num, e=eye, **more: step(
        f, n, old, new, e, **{"arrows": [*arrows_for(e), *hand], "rings": rg, **kw, **more}
    )
    W0, H0 = kw.pop("W", 1500), kw.pop("H", 1200)
    W = W0 - 580 if two is not None else W0
    im = call(W=W, H=H0)
    near = False
    if rg and old and 18 * step.scale < SMALL:
        s0 = step.scale
        b = call(W=W, H=H0, focus="new")
        near = step.scale >= 1.3 * s0
        im = b if near else call(W=W, H=H0)
    busy = step.busy
    if two is not None:
        c = Image.new("RGB", (W0, H0), "white")
        c.paste(im, (0, 0))
        im = c
        bz = np.zeros((H0, W0), bool)
        bz[:, :W] = busy
        busy = bz
        cam = camera(two)
        sel = [r for r in rg if r[2] in hid[0]] or rg
        pts = [np.array(r[0]) for r in sel]
        pts += [p for i in hid[1] for p in S.P[i]]
        for a, b in ar:  # whole way of the pins that belong to these holes
            if any(
                np.linalg.norm(
                    np.cross(np.array(r[0]) - a, (np.array(b) - a) / np.linalg.norm(np.array(b) - a))
                )
                < 2
                for r in sel
            ):
                pts += [np.array(a), np.array(b)]
        q = (np.array(pts) @ cam.T)[:, :2]
        lo, hi = q.min(0) - 45, q.max(0) + 45
        f = str(file) + ".2.png"
        # The back of a through hole is a reference. An arrow from the hidden
        # axle would end on the motor housing in the underside view.
        detail_arrows = [] if reserved and len(groups) == 1 else arrows_for(two)
        b = call(f, None, two, W=552, H=560, focus=(lo, hi), boxparts=[], tags=(),
                 arrows=detail_arrows)
        y = max(190, (H0 - 560) // 2)
        im.paste(b, (W0 - 576, y))
        D = ImageDraw.Draw(im)
        D.rounded_rectangle((W0 - 580, y - 4, W0 - 20, y + 564), 14, outline=(120, 200, 165), width=4)
        D.ellipse((W0 - 572, y + 4, W0 - 508, y + 68), fill="white", outline=(120, 200, 165), width=3)
        D.text((W0 - 540, y + 35), "\u21bb", font=F(50), fill=DARK, anchor="mm")
        busy[y - 4 : y + 568, W0 - 584 :] = True
        import os

        os.remove(f)
    if near:
        if reserved:
            x, y = reserved["at"]
            w, h = reserved["size"]
            busy[y - 4:y + h + 4, x - 4:x + w + 4] = True
        pic = straight(
            [(p, c, m, False) for p, c, m in old] + [(p, c, m, True) for p, c, m in moved], eye, 400, 330
        )
        if not inset(im, pic, busy):
            print("step", num, "no room for the small view of the whole robot")
    im.save(file)
    return im


def straight(items, eye, W, H, marks=(), zoom=None, up=(0, -1, 0)):
    """plain view without step number. marks: (world point, kind) with kind ring, empty, cross"""
    lo, hi = frame(items, eye, 0, up)
    c = (lo + hi) / 2
    s = min((W - 30) / (hi[0] - lo[0]), (H - 30) / (hi[1] - lo[1])) if zoom is None else zoom
    im, _ = raster(items, eye, W, H, (c[0] - W / 2 / s, c[1] - H / 2 / s, s), 2, up)
    im = Image.fromarray(im.astype(np.uint8))
    cam = camera(eye, up)
    k = 3
    big = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    D = ImageDraw.Draw(big)
    for v, kind in marks:
        q = ((cam @ np.array(v, float))[:2] - c) * s * k + [W * k / 2, H * k / 2]
        r = 9.5 * s * k
        if kind == "ring":
            D.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), outline=GREEN + (255,), width=8 * k)
        if kind == "cross":
            for a, b in ((0, 1), (1, 0)):
                D.line(
                    (
                        q[0] - a * 7 * s * k,
                        q[1] - b * 7 * s * k,
                        q[0] + a * 7 * s * k,
                        q[1] + b * 7 * s * k,
                    ),
                    fill=GREEN + (255,),
                    width=int(3.6 * s * k),
                )
        if kind == "line":
            D.line(
                (q[0], q[1] - 33 * s * k, q[0], q[1] + 33 * s * k), fill=(230, 110, 0, 255), width=4 * k
            )
    big = big.resize((W, H), Image.LANCZOS)
    im.paste(big, (0, 0), big)
    return im


def tick(im, good, xy=(20, 14)):
    d = ImageDraw.Draw(im)
    X, Y = xy
    d.ellipse((X, Y, X + 60, Y + 60), fill=GREEN if good else (211, 34, 34))
    if good:
        d.line([(X + 15, Y + 31), (X + 26, Y + 43), (X + 46, Y + 19)], fill="white", width=8)
    else:
        d.line([(X + 18, Y + 18), (X + 42, Y + 42)], fill="white", width=8)
        d.line([(X + 42, Y + 18), (X + 18, Y + 42)], fill="white", width=8)
    return im
