"""Mark the holes that take a part in one picture, and find what the viewer can't see.

Uses the shared rules in tools/hole-marks. A round hole gets a ring, an axle socket gets a cross.
"""
from pathlib import Path
import sys

import numpy as np
import open3d as o3d

TOOLS = Path(__file__).resolve().parents[4] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "hole-marks")]
import sight  # noqa: E402 - needs the path above
import socket_marks  # noqa: E402
from pull import joints  # noqa: E402

SHOWN = .35  # A mouth less free than this gets no mark, so that no slivers show from behind a part.


def lifted(mark, solid):
    """Raise a mark that a rim around the hole buries, as on the red motor hubs and the grey wheels."""
    centre, normal, hole = mark
    normal = np.asarray(normal, float)
    samples = sight.Sight([solid], [], [mark]).R[0] + 4*normal
    rays = np.concatenate([samples, np.broadcast_to(-normal, samples.shape)], 1).astype(np.float32)
    scene = o3d.t.geometry.RaycastingScene()
    scene.add_triangles(o3d.core.Tensor(solid.reshape(-1, 3).astype(np.float32)),
                        o3d.core.Tensor(np.arange(len(solid)*3, dtype=np.uint32).reshape(-1, 3)))
    height = 4.8 - scene.cast_rays(o3d.core.Tensor(rays))["t_hit"].numpy()
    buried = height[(height > .8) & (height < 3)]
    if len(buried) * 4 < len(samples):  # The checker wants three quarters of a ring.
        return mark
    return centre + normal*float(np.max(buried)), normal, hole


def look(library, rows, drawn, new, moved, eye, suggest=False, home=(), others=()):
    """Marks for the renderer and the holes, pins and new parts that this picture hides.

    rows hold the parts at their seats and drawn the same parts as the picture shows them.
    new are the indices of the parts added in this step, moved those of the units built before
    that go in now. Of these only the connecting pins have to show. The pins in home are pushed on
    now and sit in their hole already, so their tips can't show. others are triangles of more things in the picture.
    """
    shift = np.array([np.subtract(b[2], a[2]) for a, b in zip(rows, drawn)], float).reshape(-1, 3)
    found = list(joints(library, rows))
    marks = socket_marks.marks(library, rows, shift, found)
    solids = [np.asarray(library.triangles(row[0] + ".dat"), float).reshape(-1, 3, 3)
              @ np.reshape(row[3], (3, 3)).T + np.array(row[2], float) for row in drawn]
    marks = [lifted(mark, solids[mark[2].row]) for mark in marks]
    pins = sight.tips(found, shift, set(range(len(rows))) - set(new) - set(home))
    scene = sight.Sight([*solids, *others], new, marks, tips=pins)
    names = [("part", i) for i in new] + [("pin", i) for i, *_ in pins[:len(scene.P) - len(new)]]

    def seat(hole):
        """The same name for a hole in every picture of the step."""
        return hole.row, tuple(np.round(np.array(hole.centre) - shift[hole.row], 1).tolist())

    everything = {("hole", *seat(hole)) for *_, hole in marks} | set(names)
    # A pin or axle that goes through a marked hole can only end up in the hole right behind it.
    lines = {}
    for male, hole, _, _, ends in found:
        if np.linalg.norm(shift[male] - shift[hole]) >= .1:
            lines.setdefault(male, set()).add(("hole", hole, tuple(np.round(np.mean(ends, 0), 1).tolist())))

    def missed(direction):
        holes, parts = scene.look(direction)
        hidden = {("hole", *seat(hole)) for hole in holes} | {names[i] for i in parts}
        for line in lines.values():
            if line - hidden:
                hidden -= line
        return hidden

    direction = sight.unit(eye[:3])
    hidden = missed(direction)
    shown = []
    if marks:
        free = scene.free(scene.R, direction).mean(1) * ((scene.N @ direction) > .05)
        shown = [socket_marks.renderer_mark(centre, normal, hole.arm)
                 for (centre, normal, hole), share in zip(marks, free) if share >= SHOWN]
    # Other camera sides, best first: (what they hide, angle from the wished side, side).
    better = []
    if suggest and any(what[0] != "part" for what in hidden):
        for view in sight.views():
            rest = missed(view)
            better.append((sum(what[0] != "part" for what in rest),
                           round(float(np.degrees(np.arccos(np.clip(view @ direction, -1, 1))))),
                           view.round(2).tolist(), rest))
        better.sort(key=lambda b: b[:2])
    return shown, everything, hidden, better
