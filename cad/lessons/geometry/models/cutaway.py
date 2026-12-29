"""Framed side sections of Technic connections, using the final LDraw transforms."""
import numpy as np
from PIL import Image, ImageFilter

from sight import scene, unit


COLOURS = {
    0: (48, 60, 73), 1: (22, 98, 200), 2: (0, 160, 108), 4: (211, 34, 34),
    14: (255, 201, 41), 15: (237, 241, 244), 19: (202, 182, 128),
    28: (137, 125, 98), 71: (171, 179, 189), 72: (105, 115, 126),
}


def cutaway(library, parts, detail):
    """Cut away the near halves of the listed supports. Keep the shaft whole.

    'axis' names the inserted part, 'show' the surrounding parts, from back
    to front. The arm of the section plane runs along local X of the shaft.
    'width' is the transverse span, 'overhang' the space past either end, in LDU.
    'window' frames only a stretch along the shaft, measured from its centre.
    """
    import open3d as o3d

    shaft = detail["axis"]
    name, _, centre, turn = parts[shaft - 1]
    if not library.male(name + ".dat"):
        raise ValueError("The cutaway axis must be a pin or axle")
    axis = unit(np.reshape(turn, (3, 3))[:, 0])
    eye = unit(detail["eye"])
    if abs(eye @ axis) > .01:
        raise ValueError("View the cutaway perpendicular to the shaft")
    down = unit(np.cross(axis, eye))
    eye = np.cross(down, axis)
    low, high = detail.get("window") or library.pin_axis(name + ".dat")[:, 0]
    span = high - low + detail.get("overhang", 20) * 2
    height = detail.get("width", 64)
    scale = min(540 / span, 330 / height)
    w, h = round(span * scale), round(height * scale)
    ss = 2
    y, x = np.mgrid[:h * ss, :w * ss]
    origins = (centre + ((x[..., None] + .5 - ss*w/2) / (ss*scale) + (low+high)/2) * axis
               + (y[..., None] + .5 - ss*h/2) / (ss*scale) * down)
    rays = np.empty((*x.shape, 6), np.float32)
    rays[:, :, 3:] = -eye
    image = np.full((*x.shape, 3), 255, np.uint8)
    light = unit(-.4 * axis - .55 * down + eye)
    for index in [*detail["show"], shaft]:
        part, colour, at, matrix = parts[index - 1]
        triangles = library.triangles(part + ".dat") @ np.reshape(matrix, (3, 3)).T + at
        # See the socket in section and the entire inserted shaft in elevation.
        rays[:, :, :3] = origins + (20 if index == shaft else .02) * eye
        result = scene(triangles).cast_rays(o3d.core.Tensor(rays), nthreads=1)
        depth = result["t_hit"].numpy()
        mask = np.isfinite(depth)
        if index == detail.get("hub"):
            # Section the central hub only. A full-depth projection of the
            # wheel barrel would cover the spacers on both sides of the hub.
            radius = np.hypot(depth - .02, (y + .5 - ss*h/2) / (ss*scale))
            mask &= radius <= 10  # half a stud in LDU
        if not mask.any():
            raise ValueError(f"No cutaway surface for part {index}")
        normals = result["primitive_normals"].numpy()[mask]
        normals[(normals @ eye) < 0] *= -1
        intensity = .78 + .32 * np.maximum(normals @ light, 0)
        rgb = np.array(COLOURS[colour]) * intensity[:, None]
        if index != shaft:
            rgb = .50 * rgb + .50 * np.array([238, 242, 248])
        image[mask] = np.clip(rgb, 0, 252)
        # Preserve the seam between adjacent bearings or spacers.
        mask_image = Image.fromarray(mask.astype(np.uint8) * 255)
        edge = mask & ~np.asarray(mask_image.filter(ImageFilter.MinFilter(7)), bool)
        image[edge] = [62, 75, 86]
    pixels = Image.fromarray(image).resize((w, h), Image.Resampling.LANCZOS)
    if detail.get("reverse"):
        pixels = pixels.transpose(Image.Transpose.ROTATE_180)
    return np.asarray(pixels)
