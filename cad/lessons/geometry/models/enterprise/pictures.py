"""Enterprise views. The shared drawing rules and LDraw library live with the variants."""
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
draw.PAL[28] = "958a73"  # Dark tan axles with studs.
import pull
import sight
import socket_marks
import step_plan

plan, lines, frames = step_plan.load(HERE)
sys.path.append(str(HERE.parent/"discovery"))
from native import raster
draw.raster = raster
rows, parts = {}, {}
for k, line in lines.items():
    item = line.split()
    typ, pos = g.reference(item)
    # Keep the kit number and LXF placement in the tray and LDraw reference.
    # The normal guide illustrates the rechargeable pack on this same EV3.
    model = plan['power']['default'] if k == plan['power']['brick'] else typ[:-4]
    parts[k] = (model, int(item[1]), pos)
    rows[k] = [*parts[k][:2], pos[:3, 3], pos[:3, :3].flatten()]


@cache
def joints():
    ids = list(rows)
    matches = [(ids[a], ids[b], u, np.array(ab), np.array(ends))
               for a, b, u, ab, ends in pull.joints(g.lib, list(rows.values()))]
    return matches


@cache
def triangles(k, model=None):
    p, _, m = parts[k]
    p = model or p
    return g.placed(draw.coloured(p+'.dat')[0], m)


def service_frame(frame):
    """Separate the same intact units for removal and refitting, without
    taking a second set of parts from the tray. Show the shared drive base."""
    key = frame.step['id']
    if key not in plan['service']:
        return frame
    power = plan['power']
    base = next(f.assembled for f in frames if f.step['id'] == 'base')
    loose = set()
    for step in plan['steps']:
        name = step['id']
        if name not in plan['service']:
            continue
        spec = plan['service'][name]
        group = power['groups'].get(spec.get('group'), [])
        if spec['kind'] == 'detach':
            loose.update(group)
        if name == key:
            pull = [(group, spec['offset'])] if group else []
            return replace(frame, before=[i for i in base if i not in loose], pull=pull)
        if spec['kind'] == 'refit':
            loose.difference_update(group)
    raise ValueError(f'Unknown service step {key}')


def shown_part(frame, key):
    spec = plan['service'].get(frame.step['id'])
    if key == plan['power']['brick'] and spec and spec['kind'] != 'charge':
        return plan['power']['alternative'], *parts[key][1:]
    return parts[key]


def stage(frame):
    ids = frame.before + [i for group, _ in frame.pull for i in group]
    order = {k: j for j, k in enumerate(ids)}
    sh = np.zeros((len(ids), 3))
    for group, v in frame.pull:
        for k in group:
            sh[order[k]] = v
    local = [(order[a], order[b], u, x, y) for a, b, u, x, y in joints() if a in order and b in order]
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
        if dist < 10:
            raise ValueError(f'Short arrow {ids[i]} {ids[j]} ({dist:.1f} LDU)')
        key = tuple(np.round(np.r_[np.cross(a, n), n], 0))
        if key not in candidates or dist < candidates[key][0]:
            candidates[key] = (dist, (a, b + 5*n))
    arrows.extend(pair for _, pair in candidates.values())
    if plan['service'].get(frame.step['id'], {}).get('kind') == 'detach':
        arrows = [(end,start) for start,end in arrows]
    if frame.step['id'] == 'gyro':
        # The capped axles are part way through the frame until the gyro arrives.
        delta = plan['details']['gyro-pins']['offset']
        arrows = [(a, b+delta) for a, b in arrows]
        # The shafts already fill the spacer and frame from the previous step.
        # The only new joints are at the two cross sockets on the loose gyro.
        local = [j for j in local if ids[j[1]] in frame.step['join']]
        for ref in (111, 115):
            sh[order[ref]] = delta
            end = parts[ref][2][:3, 3] + delta
            arrows.append((end+[81, 0, 0], end+[38, 0, 0]))
    return ids, sh, local, rings, arrows


def exposed(ids, rings, detail):
    """Keep each buried socket at its actual position when hiding the motor."""
    return [r for r in rings if ids[r[2].row] in detail['internal']]


def visibility(frame, ids, sh, joints, rings):
    step = frame.step
    moving = [i for i, v in enumerate(sh) if np.any(v) and i>=len(frame.before)]
    old = range(len(frame.before))
    joint_tips = sight.tips(joints, sh, range(len(ids)) if step.get('whole') else old)
    seen = sight.Sight([triangles(i, shown_part(frame, i)[0])+v for i, v in zip(ids,sh)],
                       [] if step.get('whole') else moving, rings, tips=joint_tips)
    keys = ([] if step.get('whole') else moving) + [i for i, *_ in joint_tips]
    eye, two = step['eye'], plan['otherEyes'].get(step['id'])
    if step['id'] == 'gyro':
        two = plan['local']['gyro']['rear']
    hidden, covered = seen.look(eye)
    if two is not None:
        missing, pieces = seen.look(two)
        hidden &= missing
        covered &= pieces
    detail = plan['details'].get(step['id'], {})
    # Show the buried bores of the H-frame beside the fitted section.
    if detail.get('internal'):
        targets = exposed(ids, rings, detail)
        alone = sight.Sight([triangles(key) for key in detail['internal']], [], targets)
        missing, _ = alone.look(detail['frameEye'])
        if missing or not targets:
            raise ValueError('Missing green receiver in the frame detail')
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
        f = service_frame(f)
        if not f.pull:
            continue
        ids, shifts, local, rings, arrows = stage(f)
        if not arrows:
            raise ValueError(f"Step {n} is missing insertion arrows")
        try:
            if f.step['id'] in ('gyro-pins', 'gyro'):
                # The two-sided insertion is visible in the separate frame detail.
                # Check the same socket centres, placements and tips in that picture.
                view = plan['local'][f.step['id']]
                close = replace(f, before=view['keep'], step={**f.step, 'eye': view['eye']})
                sub, move, mates, targets, _ = stage(close)
                if { (ids[h.row], h.centre) for _,_,h in rings } != {
                        (sub[h.row], h.centre) for _,_,h in targets }:
                    raise ValueError('Frame detail omitted a socket')
                inner, ends = visibility(close, sub, move, mates, targets)
            else:
                inner, ends = visibility(f, ids, shifts, local, rings)
        except ValueError as err:
            raise ValueError(f"Step {n} ({f.step['id']}): {err}") from err
        sockets += len(rings)//2
        internal += inner
        tips += ends
    print(f"{sockets} visible sockets including {internal} in frame details, "
          f"{tips} connecting pin or shaft ends checked")


if __name__ == '__main__':
    check()
