"""Place parts in guide order and draw the chosen assembly step."""

from collections import Counter
import numpy as np
from plan import ALL, PLAN, HALF, S, N, eyes
from selection import GUIDES


def mat(p):
    m = np.eye(4)
    m[:3, :3] = np.array(p[3], float).reshape(3, 3)
    m[:3, 3] = p[2]
    return (p[0], p[1], m)


def take(w, p):
    if w is None:
        return True
    return w(p) if callable(w) else p[0] in w.split()


def resolve(n):
    """For every step: parts placed before (with source step), new parts, parts that move in."""
    st = ALL[n]()
    used = {k: set() for k in range(1, len(st) + 1)}
    out = []
    placed = []
    for x in GUIDES[n]:
        k = x["k"]
        new = (
            []
            if x["w"] == "-" or x["all"]
            else [i for i, p in enumerate(st[k - 1]) if i not in used[k] and take(x["w"], p)]
        )
        assert new or x["w"] == "-" or x["all"], (n, k)
        used[k] |= set(new)
        out.append((list(placed), [(k, st[k - 1][i]) for i in new]))
        placed += [(k, st[k - 1][i]) for i in new]
    assert Counter(p for _, p in placed) == Counter(p for s in st for p in s), n
    return out


def off(o, q):
    if isinstance(o, str) and o[0] == "S":
        o = S(float(o[1:]))
    while callable(o):
        o = o(*q[2])
    return tuple(float(v) for v in o)


def picture(n, i, file):
    from draw import auto
    from cables import make

    x = GUIDES[n][i - 1]
    old, new = resolve(n)[i - 1]
    sp = x.get("spread", 0)
    mv = lambda L: [
        (
            k,
            (
                p[0],
                p[1],
                (p[2][0] + (float(np.sign(p[2][0])) * sp if k == x["k"] else 0), *p[2][1:]),
                p[3],
            ),
        )
        for k, p in L
    ]
    old, new = mv(old), mv(new)
    eye, first = eyes(n)[x["k"]]
    eye = x["eye"] or eye
    f = x["f"] or first
    f = x["k"] if f == "new" else f
    pl = x["shift"] or PLAN[n].get(x["k"], {})
    G = {}
    keep = []
    loose = []
    if x["all"]:
        G = {(0, 0, 0): old}
    else:
        for k, p in old:
            if k < f or x["hide"] and x["hide"](k, p):
                continue
            for s, o in x["m"] or []:
                a, b = s if isinstance(s, tuple) else (s, None)
                if a == k and b == p[0]:
                    loose.append((k, p, off(o, p)))
                    break
                if a == k and b is None:
                    G.setdefault(off(o, p), []).append((k, p))
                    break
            else:
                keep.append((k, p))
        for k, p in new:
            G.setdefault(off(pl.get(p[0], pl.get("*", N)), p), []).append((k, p))
    hand = [
        (
            (*(p[2] + np.array(o))[:1], p[2][1] + o[1] - 32, p[2][2] + o[2]),
            (p[2][0] + o[0], p[2][1] + min(o[1], 18) + 4, p[2][2] + o[2]),
        )
        for o, ps in G.items()
        for _, p in ps
        if p[0] == "99948" and o[1] > 30
    ]
    hand += [
        ((p[2][0], p[2][1] + o[1] - 38, z), (p[2][0], p[2][1] - 14, z))
        for o, ps in G.items()
        for _, p in ps
        if p[0] == "48989" and o[1] > 30
        for z in (p[2][2] - 20, p[2][2] + 20)
    ]
    hand += x.get("hand", [])

    kw = dict(
        longest=x.get("longest", 1e9),
        hand=hand,
        loose=[(*mat(p), np.array(o, float)) for _, p, o in loose],
        boxparts=[p[:2] for _, p in new],
    )
    kw.update(
        {
            w: [make(n, c, ALL[n]())[0] for c in x[v]]
            for w, v in (("cables", "cable"), ("oldcables", "oldcable"))
        }
    )
    if x["up"]:
        kw["up"] = x["up"]
    half = x["k"] in HALF[n] and not x["all"]
    auto(
        file,
        i,
        [mat(p) for _, p in keep],
        [([mat(p) for _, p in ps], o) for o, ps in G.items()],
        eye,
        halves=half,
        **kw,
    )


def reader_picture(rendered, step, destination):
    """Keep the model drawing for the reader, which supplies the parts tray."""
    from io import BytesIO
    from PIL import Image

    # The first WebP pass matches the source drawings used by the guide importer.
    boxed = BytesIO()
    rendered.save(boxed, format="WEBP", quality=90, method=3)
    boxed.seek(0)
    with Image.open(boxed) as source:
        pixels = np.array(source.convert("RGB"))
    mint = np.abs(pixels.astype(int) - [224, 242, 231]).max(2) < 8
    right, bottom = 200, 100
    if step["parts"]:
        top = 40
        left = next(x for x in range(40, 400) if mint[top, x : x + 12].all())
        right = left
        while mint[top - 6 : top + 6, right + 1 : right + 4].any():
            right += 1
        bottom = top
        while mint[bottom + 1 : bottom + 4, left + 4 : left + 16].any():
            bottom += 1
        right += 6
        bottom += 6
    elif not (np.abs(np.diff(pixels[:101, 175:201].astype(int), axis=0)) < 9).all():
        raise ValueError("A model part overlaps the step number")
    pixels[: bottom + 1, : right + 1] = 255
    ys, xs = np.where((pixels < 245).any(2))
    if len(ys) <= 5000 or ys.min() <= 0:
        raise ValueError("Review the drawing margins before export")
    pad = 16
    drawing = Image.fromarray(pixels).crop(
        (
            max(0, xs.min() - pad),
            max(0, ys.min() - pad),
            min(pixels.shape[1], xs.max() + pad),
            min(pixels.shape[0], ys.max() + pad),
        )
    )
    drawing.save(destination, quality=90, method=6)
