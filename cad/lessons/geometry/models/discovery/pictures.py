"""Discovery views. The shared drawing rules and LDraw library live with the variants."""
from dataclasses import replace
from functools import cache
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p/'cad/step_plan.py').is_file())
VARIANTS = ROOT/'cad/variants'
sys.path[:0] = [str(VARIANTS), str(VARIANTS/'simple-sugo-standard'), str(ROOT/'cad')]
import assembly as g
import draw
import keyed_leads as leads
import pull
import sight
import socket_marks
import step_plan
from native import raster

plan, lines, frames = step_plan.load(HERE)
# A shaft already counted at the first bearing moves again when the two
# inner bushes are in position. Draw this second insertion using the
# same part. The common plan keeps the final transform and the tray.
for i, frame in enumerate(frames):
    stage_spec = plan['shaftStages'].get(frame.step['id'], {})
    if 'push' in stage_spec:
        before = frame.before.copy()
        before.remove(51)
        frames[i] = replace(frame, before=before, pull=[([51], stage_spec['push'])])
draw.raster = raster
rows, parts = {}, {}
for k, line in lines.items():
    item = line.split()
    typ, pos = g.reference(item)
    parts[k] = (typ[:-4], int(item[1]), pos)
    rows[k] = [*parts[k][:2], pos[:3, 3], pos[:3, :3].flatten()]


@cache
def joints():
    # pull.joints covers loose pins and axles. The caster corners have
    # another eight pins moulded into their bodies.
    ids = list(rows)
    matches = [(ids[a], ids[b], u, np.array(ab), np.array(ends))
               for a, b, u, ab, ends in pull.joints(g.lib, list(rows.values()))]
    for key in (107, 108):
        typ, _, m = parts[key]
        for peg, transform in g.lib.refs(typ + '.dat'):
            if not peg.startswith('connect'):
                continue
            frame = m @ transform
            start = frame[:3, 3]
            u = frame[:3, 1]
            ends = np.array([start - 20*u, start])
            for host in (106, 109, 110):
                name, _, n = parts[host]
                for hole in g.lib.holes(name + '.dat'):
                    h = g.placed(np.array(hole), n)
                    if np.linalg.norm(ends.mean(0) - h.mean(0)) < 1 and abs((h[1] - h[0]) @ u) > 18:
                        matches.append((key, host, u, ends, h))
    if sum(a in (107, 108) for a, *_ in matches) != 8:
        raise ValueError('Incomplete moulded peg geometry')
    return matches


@cache
def triangles(k):
    p, _, m = parts[k]
    return g.placed(draw.coloured(p+'.dat')[0], m)


def stage(frame):
    ids = frame.before + [i for group, _ in frame.pull for i in group]
    order = {k: j for j, k in enumerate(ids)}
    sh = np.zeros((len(ids), 3))
    for group, v in frame.pull:
        for k in group:
            sh[order[k]] = v
    local = [(order[a], order[b], u, x, y) for a, b, u, x, y in joints() if a in order and b in order]
    advance = plan['shaftStages'].get(frame.step['id'])
    if advance:
        local = [joint for joint in local if ids[joint[0]] != 51 or ids[joint[1]] in advance['supports']]
        if 'held' in advance:
            sh[order[51]] = advance['held']
    rings = socket_marks.marks(g.lib, [rows[i] for i in ids], sh, local)
    arrows = frame.step.get('arrows', []).copy()
    # Point along each occupied axis to the nearest open mouth. Ignore the
    # inner mouths of a stack of beams, while retaining their socket marks.
    candidates = {}
    for i, j, u, shaft, hole in local:
        delta = sh[i]-sh[j]
        if np.linalg.norm(delta) < .1:
            continue
        if np.linalg.norm(np.cross(delta, u)) > .1:
            raise ValueError(f'Cannot seat {ids[i]} in {ids[j]} along {delta}')
        # The part further from its final placement is moving towards the support.
        ends = [shaft + sh[i], hole + sh[j]]
        if np.linalg.norm(sh[i]) < np.linalg.norm(sh[j]):
            ends.reverse()
            delta = -delta
        n = delta/np.linalg.norm(delta)
        a = ends[0][np.argmin(ends[0]@n)]
        b = ends[1][np.argmax(ends[1]@n)]
        dist = (a-b)@n
        if advance and 'push' in advance:
            # The advancing end is inside the stack. Push at the exposed end.
            continue
        if dist < 10:
            raise ValueError(f'Short arrow {ids[i]} {ids[j]} ({dist:.1f} LDU)')
        key = tuple(np.round(np.r_[np.cross(a, n), n], 0))
        if key not in candidates or dist < candidates[key][0]:
            candidates[key] = (dist, (a, b + 5*n))
    arrows.extend(pair for _, pair in candidates.values())
    return ids, sh, local, rings, arrows


def visibility(frame, ids, sh, joints, rings):
    step = frame.step
    moving = [i for i, v in enumerate(sh) if np.any(v) and i>=len(frame.before)]
    old = range(len(frame.before))
    joint_tips = sight.tips(joints, sh, range(len(ids)) if step.get('whole') else old)
    seen = sight.Sight([triangles(i)+v for i, v in zip(ids,sh)],
                       [] if step.get('whole') else moving, rings, tips=joint_tips)
    keys = ([] if step.get('whole') else moving) + [i for i, *_ in joint_tips]
    eye, two = step['eye'], plan['otherEyes'].get(step['id'])
    hidden, covered = seen.look(eye)
    if two is not None:
        missing, pieces = seen.look(two)
        hidden &= missing
        covered &= pieces
    detail = plan['details'].get(step['id'], {})
    # Some pins enter two aligned bores. The outer opening and shaft are
    # visible, while the second bore can only be shown in the section.
    for h in hidden:
        if detail.get('kind') != 'section' or ids[h.row] not in detail.get('internal', []):
            raise ValueError(f"Missing socket on {ids[h.row]}")
        if parts[ids[h.row]][0] not in {parts[key][0] for key in detail['through']}:
            raise ValueError(f"Section misses {h.part}")
        shafts = [a for a,b,*_ in joints if b==h.row and np.linalg.norm(sh[a]-sh[b])>.1]
        receivers = {b for a,b,*_ in joints if a in shafts and np.linalg.norm(sh[a]-sh[b])>.1}
        if not any(mark not in hidden and mark.row in receivers for _,_,mark in rings):
            raise ValueError(f"No outer opening shown for {h.part}")
    if covered:
        raise ValueError(f"Hidden pieces {sorted(ids[keys[i]] for i in covered)}")
    return len(hidden), len(joint_tips)


def check():
    sockets = internal = tips = 0
    for n, f in enumerate(frames, 1):
        if not f.pull:
            continue
        ids, shifts, local, rings, arrows = stage(f)
        if not arrows:
            raise ValueError(f"Step {n} is missing insertion arrows")
        try:
            inner, ends = visibility(f, ids, shifts, local, rings)
        except ValueError as err:
            raise ValueError(f"Step {n} ({f.step['id']}): {err}") from err
        sockets += len(rings)//2
        internal += inner
        tips += ends
    print(f"{sockets-internal} visible sockets, {internal} internal bores covered by a section, "
          f"{tips} connecting pin or shaft ends checked")


if __name__ == '__main__':
    check()
