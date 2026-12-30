"""Draw orthographic views with the same materials and edge pass as variants/draw.py."""
from ctypes import CDLL, c_double, c_int, c_void_p
from functools import cache
from pathlib import Path
import subprocess

import numpy as np
import draw
import assembly
from native_pixels import pixels


@cache
def projector():
    source = Path(__file__).with_suffix('.cpp')
    library = source.parents[5] / 'build' / 'droidbot-model-c' / '_project.so'
    library.parent.mkdir(exist_ok=True, parents=True)
    if not library.exists() or source.stat().st_mtime > library.stat().st_mtime:
        subprocess.run(['c++', '-std=c++17', '-O3', '-shared', '-fPIC',
                        str(source), '-o', str(library)], check=True)
    project = CDLL(str(library)).project
    project.argtypes = [c_int]*4 + [c_double]*3 + [c_void_p]*3
    project.restype = None
    return project


@cache
def colours(name, colour):
    k = draw.coloured(name)[1]
    ids, index = np.unique(np.where(np.isin(k, (16, 24)), colour, k), return_inverse=True)
    return (np.array([draw.rgb(c) for c in ids])[index],
            np.isin(ids, (15, 71, 7, 151, 135, 179, 383, 494))[index])


def raster(items, eye, W, H, box, ss, up=(0, -1, 0)):
    cam = draw.camera(eye, up)
    x0, y0, s = box
    w, h = W*ss, H*ss
    depth = np.full((h, w), 1e5, dtype='f4')
    ids = np.zeros((h, w), dtype='i8')
    normal, shade, own, new, light = [], [], [], [], []
    lamp = np.array([-.45, -.82, .65])
    lamp /= np.linalg.norm(lamp)
    first = 0
    for index, (p, c, m, fresh) in enumerate(items):
        pose = m.copy()
        pose[:3] = cam @ m[:3]
        name = p + '.dat'
        tri = np.ascontiguousarray(assembly.placed(draw.coloured(name)[0], pose), float)
        projector()(w, h, first, len(tri), x0, y0, ss*s,
                    tri.ctypes.data, depth.ctypes.data, ids.ctypes.data)
        first += len(tri)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        n *= np.where(n[:, 2] < 0, -1, 1)[:, None]
        lum = .74 + .30*np.clip(n @ lamp, 0, None) + .11*n[:, 2] - .085*n[:, 1] - .055*n[:, 0]
        ink, pale = colours(name, c)
        colour = np.clip(ink*lum[:, None], 0, 250)
        if not fresh:
            colour = .33 * colour.mean(1)[:, None] + [156, 163, 171]
        normal.append(n)
        shade.append(colour)
        own.append(np.full(len(tri), index))
        new.append(np.full(len(tri), fresh))
        light.append(pale & fresh)
    valid = depth < 1e5
    new = np.concatenate(new)
    img = pixels(depth, ids, valid, np.concatenate(normal), np.concatenate(shade),
                 np.concatenate(own), new, np.concatenate(light), ss)
    raster.z = np.where(valid, -depth, -1e9)[::ss, ::ss]
    raster.new = valid[::ss, ::ss] & new[ids[::ss, ::ss]]
    return img, valid
