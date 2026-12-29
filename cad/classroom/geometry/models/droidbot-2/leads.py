"""Rear wiring views, using just the span of each lead needed at this step."""
import numpy as np
from PIL import ImageDraw

import draw
import keyed_leads
import pull


def cut(rings):
    """Close both ends of a stretch of cable."""
    caps = rings[[0, -1]].mean(axis=1, keepdims=True).repeat(rings.shape[1], axis=1)
    return np.concatenate([caps[:1], rings, caps[1:]])


def span(key, route, parts, start, stop, move=(0, 0, 0)):
    """The cable from start to stop, in cm from its first plug. The far plug, which goes into the EV3 later, is hidden.

    move is the offset of the first plug, for a route whose points already leave from there.
    """
    centres, rings, plugs = keyed_leads.lead(route, parts, (move, (0, 0, 0)))
    arc = np.r_[0, np.linalg.norm(np.diff(centres, axis=0), axis=1).cumsum()] / 25
    stretch = cut(rings[(arc >= start) & (arc <= stop)])
    name = keyed_leads.solid(draw, f'lead-{key}-{len(draw.TUBE)}', None, stretch, [] if start else plugs[:1])
    return name, route['colour'], np.eye(4), np.zeros(3)


def pulled(route, move):
    """A plug that is pulled out takes the first 7 cm of its cable along, less and less."""
    points = np.array(route['points'], float)
    along = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()] / 25
    return {**route, 'points': points + np.clip(1 - along / 7, 0, 1)[:, None] * move}


def mark_ports(image, eye, old, new, ports):
    """Trace the keyed mouths of the rear-facing 54732b cable sockets."""
    items = [(*p, False) for p in old] + [(p, c, m, True) for p, c, m, _ in new]
    lo, hi = draw.frame(items, eye)
    cam = draw.camera(eye)
    # draw.step centres its raster below the step number.
    h, w = draw.raster.z.shape
    origin = np.array([image.width / 2, image.height - 10 - h / 2])
    scale = draw.step.scale
    pen = ImageDraw.Draw(image)
    # In the socket frame the cable axis is 15 LDU up from the bottom.
    rim = [(-13, 0), (-13, -25), (-2, -25), (-2, -29), (1, -29), (1, -36),
           (10, -36), (10, -29), (13, -29), (13, 0), (-13, 0)]
    for port in ports:
        world = port + np.array([[0, 15 + y, -x] for x, y in rim])
        view = world @ cam.T
        pixels = (view[:, :2] - (lo + hi) / 2) * scale + origin
        # Reject an angle that hides the socket behind another part.
        x, y = np.rint(pixels - (origin - [w / 2, h / 2])).astype(int).T
        if np.any(draw.raster.z[y, x] > view[:, 2] + 3):
            raise ValueError(f'Obscured cable socket at {port}')
        pen.line(list(map(tuple, pixels)), fill=draw.GREEN, width=5, joint='curve')


def render(path, n, frame, parts, routes, info):
    step = frame.step
    old = [parts[k] for k in frame.before]
    new = [(*parts[k], np.array(shift)) for keys, shift in frame.pull for k in keys]
    rings, arrows, extra, ports = [], [], [], []
    if new:
        rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()]
                for p, c, m in old + [item[:3] for item in new]]
        shift = np.zeros((len(rows), 3))
        shift[len(old):] = [item[3] for item in new]
        rings = draw.marks(rows, shift)
        arrows = pull.pull(draw.g.lib, rows, [(list(range(len(old), len(rows))), new[0][3])])[1]
        if len({socket for _, _, socket in rings}) != 2 or len(arrows) != 2:
            raise ValueError(f'Step {n} needs both latch contacts')
    for key, start, stop, gap in info['spans']:
        route = routes[key]
        cable = span(key, pulled(route, (-gap, 0, 0)), parts, start, stop, (-gap, 0, 0))
        if key in step.get('fixedRoutes', []):
            # Plugged in before and not touched in this step, so faded like the earlier parts.
            old.append(cable[:3])
        else:
            new.append(cable)
        if gap:
            # The plug slides in along +X, into the mouth of the socket.
            end = (keyed_leads.ends(route, parts)[0] @ [0, -2, 9, 1])[:3]
            ports.append(end)
            tip = end - [gap, 0, 0]
            arrows.append((tip, end))
            dx, dy = info['offsets'][key]
            extra.append((str(route['cm']) + ' cm', tip - [14, 0, 0], dx, dy))
    image = draw.step(path, n, old, new, step['eye'], arrows=arrows, rings=rings,
                      extra=extra, boxparts=[], tags=step.get('tags', []))
    if draw.step.hidden:
        raise ValueError(f'Hidden latch contacts at step {n}')
    if ports:
        mark_ports(image, step['eye'], old, new, ports)
    return image
