"""Orthographic CPU backend for draw.step. Compiled only for image builds."""
from ctypes import CDLL, c_double, c_int, c_void_p
from functools import cache
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import assembly as g
import draw
import numpy as np


@cache
def renderer():
    with TemporaryDirectory() as tmp:
        library = Path(tmp) / 'renderer.so'
        subprocess.run(['c++', '-std=c++17', '-O3', '-shared', '-fPIC',
                        str(Path(__file__).with_name('raster.cpp')), '-o', str(library)], check=True)
        render = CDLL(str(library)).render
    render.argtypes = [c_int]*3 + [c_double]*3 + [c_int] + [c_void_p]*7
    render.restype = None
    return render


@cache
def palette():
    return np.stack([draw.rgb(i) for i in range(max(draw.PAL)+1)])


def raster(items, eye, w, h, box, ss, up=(0, -1, 0)):
    cam = draw.camera(eye, up)
    faces, props = [], []
    for i, (name, colour, m, fresh) in enumerate(items):
        t, c = draw.coloured(name+'.dat')
        faces.append(g.placed(t, m) @ cam.T)
        props.append(np.column_stack((np.full(len(t), i), np.full(len(t), fresh),
                                      np.where((c == 16) | (c == 24), colour, c))))
    vertices = np.ascontiguousarray(np.concatenate(faces), dtype=np.float64)
    data = np.ascontiguousarray(np.concatenate(props), dtype=np.int32)
    if data[:, 2].min() < 0 or data[:, 2].max() >= len(palette()):
        raise ValueError('Colour outside palette')
    image = np.empty((h, w, 3), dtype=np.uint8)
    raster.z = np.empty((h, w), dtype=np.float32)
    raster.new = np.empty((h, w), dtype=bool)
    mask = np.empty((h*ss, w*ss), dtype=bool)
    buffers = vertices, data, palette(), image, raster.z, raster.new, mask
    renderer()(w, h, ss, *box, len(vertices), *(v.ctypes.data for v in buffers))
    return image, mask
