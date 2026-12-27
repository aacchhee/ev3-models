"""Can the builder see every hole that takes a new part? If not, find a view in which they can, or a second one.

look() casts rays from a ring round each hole mouth to the viewer. A hole counts as seen when three quarters of the ring round the mouth
where the pin goes in are free. In a beam or another thin part the far mouth will do as well. Of several holes behind one another the first one
must be seen. A new part counts as seen when half of what it shows alone is free, and a cable end when its socket is seen.
Needs open3d. The idea and the first version come from the guide of Simple SuGO.
"""
import numpy as np

from pull import joints

FREE, FACE, PART = .75, .3, .5
THIN = 25  # LDU. In a longer hole the far mouth does not tell where the pin goes in.
NEAR = 60  # Degrees that the robot may turn away from the wished view before a second view is the better answer.


def unit(v):
    v = np.array(v, float)
    return v/np.linalg.norm(v)


def rays(points, eye):
    import open3d as o3d  # noqa: PLC0415 - only for drawing
    return o3d.core.Tensor(np.concatenate([points.reshape(-1, 3)+eye*.6, np.broadcast_to(eye, (points.size//3, 3))], 1).astype(np.float32))


def scene(triangles):
    import open3d as o3d  # noqa: PLC0415
    made = o3d.t.geometry.RaycastingScene()
    made.add_triangles(o3d.core.Tensor(triangles.reshape(-1, 3).astype(np.float32)),
                       o3d.core.Tensor(np.arange(len(triangles)*3, dtype=np.uint32).reshape(-1, 3)))
    return made


class Sight:
    def __init__(self, solids, solo, spots):
        """solids: (n, 3, 3) triangles per part as drawn. solo: the new parts that must show. spots: (centre, outward normal, name, radius, least slope to the
        viewer). A name of None is only drawn, not checked."""
        self.scene, self.spots = scene(np.concatenate(solids)), spots
        rims = []
        for centre, normal, _, radius, _ in spots:
            n = unit(normal)
            u = unit(np.cross(n, [1, 0, 0] if abs(n[0]) < .9 else [0, 1, 0]))
            v, a = np.cross(n, u), np.linspace(0, 2*np.pi, 24, endpoint=False)[:, None]
            rims.append(np.array(centre)+n*.8+radius*(np.cos(a)*u+np.sin(a)*v))
        self.rims = np.array(rims).reshape(-1, 24, 3)
        self.normals = np.array([unit(n) for _, n, *_ in spots]).reshape(-1, 3)
        luck, self.solo = np.random.default_rng(0), []
        for i in solo:
            t = solids[i]
            area = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1)
            k = luck.choice(len(t), 160, p=area/area.sum())
            u, v = luck.random((2, 160))
            over = u+v > 1
            u[over], v[over] = 1-u[over], 1-v[over]
            points = t[k, 0]+u[:, None]*(t[k, 1]-t[k, 0])+v[:, None]*(t[k, 2]-t[k, 0])
            self.solo.append((i, points, scene(t)))

    def free(self, points, eye, where=None):
        return ~(where or self.scene).test_occlusions(rays(points, eye)).numpy().reshape(points.shape[:-1])

    def mouths(self, eye):
        """The free share of each rim, 0 when it faces away."""
        eye = unit(eye)
        return self.free(self.rims, eye).mean(1)*((self.normals @ eye) > .05) if self.spots else np.zeros(0)

    def hidden(self, eye):
        """(names of holes, new parts) that this view does not show."""
        eye, best = unit(eye), {name: 0 for _, _, name, *_ in self.spots if name}
        for (_, _, name, _, least), share, facing in zip(self.spots, self.mouths(eye), self.normals @ eye):
            if name and facing > least:
                best[name] = max(best[name], share)
        parts = {i for i, points, alone in self.solo if self.free(points, eye).sum() < PART*max(1, self.free(points, eye, alone).sum())}
        return {name for name, share in best.items() if share < FREE}, parts


def views():
    return [unit([np.sin(a)*np.cos(t), -np.sin(t), np.cos(a)*np.cos(t)])
            for t in np.radians([10, 22, 35, 48, 62, -22, -38, -55]) for a in np.radians(np.arange(5, 360, 10))]


def plan(sight, wish):
    """(main view, second view or None, holes and parts seen in neither). Keeps the wished view when it works."""
    first = unit(wish)
    holes, parts = sight.hidden(first)
    if not holes and not parts:
        return list(wish), None, set()
    mains, others = [(len(holes), len(parts), 0, first, holes, parts)], []
    for eye in views():
        h, p = sight.hidden(eye)
        turned = np.degrees(np.arccos(np.clip(eye @ first, -1, 1)))
        # The robot is never turned over for the main view. A view from below is only for the second one.
        (others if eye[1]*first[1] < 0 or turned > 100 else mains).append((len(h), len(p), turned, eye, h, p))
    whole = min((m for m in mains if not m[0] and not m[1]), key=lambda m: m[2], default=None)
    if whole and whole[2] <= NEAR:
        return whole[3].tolist(), None, set()
    # Two views: the main one stays close to the wish, the second shows the rest.
    _, one, two = min(((len(a[4] & b[4]), len(a[5] & b[5]), a[0]+3*a[1]+a[2]+.15*b[2]), i, j)
                      for i, a in enumerate(mains) for j, b in enumerate(mains+others))
    one, two = mains[one], (mains+others)[two]
    left = (one[4] & two[4]) | (one[5] & two[5])
    if left and whole:
        return whole[3].tolist(), None, set()
    helps = one[4]-two[4] or one[5]-two[5]
    return one[3].tolist() if one[2] else list(wish), two[3].tolist() if helps else None, left


def line(lines, a, u):
    """The number of the hole line (a, u) in lines, added when new. Holes on one line are one place for a pin."""
    for k, (c, v) in enumerate(lines):
        if abs(u @ v) > .999 and np.linalg.norm(np.cross(a-c, v)) < 1:
            return k
    lines.append((a, u))
    return len(lines)-1


def marks(library, rows, shift):
    """(mouth, outward normal, name or None) of every hole that takes a part in this step, in the pulled-apart drawing.

    Mouths without a name need not be seen. None on a part where every hole is used, nothing can go wrong there."""
    found, used = [], {}
    for male, hole, _, _, ends in joints(library, rows):
        way = shift[hole]-shift[male]  # The pin goes this way into the hole.
        if np.linalg.norm(way) < .1:
            continue
        a, b = sorted((np.array(end)+shift[hole] for end in ends), key=lambda end: end @ way)
        line(used.setdefault(hole, []), a, unit(b-a))
        found.append((male, hole, a, b, tuple(way.round(1))))
    out, seen, places = [], set(), []
    for male, hole, a, b, way in sorted(found, key=lambda f: f[2] @ np.array(f[4])):
        every, u, middle = [], unit(b-a), (a+b)/2
        for x, y in library.holes(rows[hole][0]+".dat"):
            line(every, np.array(x, float), unit(np.array(y, float)-np.array(x, float)))
        first = (male, way) not in seen  # The holes behind it follow by themselves.
        seen.add((male, way))
        if len(used[hole]) == len(every) or any(h == hole and np.linalg.norm(m-middle) < 1 for h, m, *_ in places):
            continue
        # Two parts that meet in one hole from both sides share its name: one of its ends is enough.
        same = [name for h, m, v, name in places if h == hole and abs(u @ v) > .999 and np.linalg.norm(m-middle) < 45 and np.linalg.norm(np.cross(m-middle, u)) < 1]
        name = same[0] if same else (hole, tuple(middle.round().astype(int).tolist()))
        places.append((hole, middle, u, name))
        out += [(a, -u, name if first else None), (b, u, name if first and np.linalg.norm(b-a) < THIN else None)]
    return out


def look(library, rows, shift, solo, arrows, eyes, search=True):
    """rows: [part, colour, place, matrix] where they belong, shift: how far each one is pulled out. solo: rows of new parts that must show.
    A cable end among them must show the tip of its arrow too. eyes: the wished view and, when not searching, a second one or None.

    Returns the two views, the rings that each shows as [centre, normal], and what stays hidden."""
    solids = [library.triangles(part+".dat") @ np.reshape(m, (3, 3)).T+np.array(at)+s for (part, _, at, m), s in zip(rows, shift)]
    rings = marks(library, rows, shift)
    spots = [(*r, 9, FACE) for r in rings]
    plugs = [np.array(rows[i][2], float)+shift[i] for i in solo if rows[i][0] == "933c01"]
    for k, (start, tip) in enumerate(np.array(arrows, float).reshape(-1, 2, 3)):
        if any(np.linalg.norm(start-p) < 30 for p in plugs):
            spots.append((tip+unit(start-tip)*6, unit(start-tip), ("arrow", k), 2, .05))
    sight = Sight(solids, solo, spots)
    first, second, left = plan(sight, eyes[0]) if search else (*eyes, set())
    def shown(eye):
        return [] if eye is None else [[c.tolist(), n.tolist()] for (c, n, _, r, _), share in zip(spots, sight.mouths(eye)) if r == 9 and share >= .35]
    need = []
    if second is not None:  # What the second view is for: the middle of its small picture.
        holes, parts = sight.hidden(first)
        need = [c.tolist() for c, _, name, *_ in spots if name in holes]+[p.tolist() for i, points, _ in sight.solo if i in parts for p in (points.min(0), points.max(0))]
    return {"eye": first, "second": second, "rings": shown(first), "rings2": shown(second), "left": sorted(map(str, left)), "need": need}
