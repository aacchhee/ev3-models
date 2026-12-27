"""Rear wiring views, using just the span of each lead needed at this step."""
import numpy as np
from PIL import ImageDraw

import draw
import pull


def span(key, route, first, last, gap=0):
    # Keep the spline tangents at both ends. Cut at the named control points
    # so the far plug, which connects to the EV3 later, is never drawn here.
    points = route['points']
    name = draw.tube(f'lead-{key}-{first}-{last}-{gap}', points)
    mesh, colours = draw.TUBE[name + '.dat']
    # Each of the 14 sides has two triangles per interval, plus two end caps.
    sides = mesh[:-28].reshape(-1, 28, 3, 3)
    axis = sides[:, ::2, 0].mean(axis=1)
    i, j = [np.argmin(np.linalg.norm(axis - points[k], axis=1)) for k in (first, last)]
    strip = sides[i:j].reshape(-1, 3, 3).copy()
    if gap:
        # Slide the sleeve back along the plug axis, tapering this displacement
        # to zero by the next bend, before the lead reaches the rear bar.
        stop = max(-170, points[last][0]) if points[0][0] > -170 else points[last][0]
        travel = points[0][0] - 24 - stop
        if travel <= gap:
            raise ValueError(f'Insufficient room to pull out the {key} plug')
        strip[..., 0] -= gap * np.clip((strip[..., 0] - stop) / travel, 0, 1)
    draw.TUBE[name + '.dat'] = strip, colours[:len(strip)]
    return name, route['colour'], np.eye(4), np.zeros(3)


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
        new.append(span(key, route, start, stop, gap))
        if gap:
            end = np.array(route['points'][0])
            ports.append(end)
            tip = end - [gap, 0, 0]
            arrows.append((tip, end))
            dx, dy = info['offsets'][key]
            extra.append((str(route['lengthCm']) + ' cm', tip - [14, 0, 0], dx, dy))
    image = draw.step(path, n, old, new, step['eye'], arrows=arrows, rings=rings,
                      extra=extra, boxparts=[], tags=step.get('tags', []))
    if draw.step.hidden:
        raise ValueError(f'Hidden latch contacts at step {n}')
    if ports:
        mark_ports(image, step['eye'], old, new, ports)
    return image
