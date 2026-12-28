"""CPU orthographic projection. Reuse the shared palette, marks, visibility and page layout."""
import ctypes as ct
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import draw
from assembly import placed


def install():
    with tempfile.TemporaryDirectory() as tmp:
        library = Path(tmp) / 'raster.so'
        subprocess.run(['c++', '-std=c++17', '-O3', '-shared', '-fPIC',
                        str(Path(__file__).with_name('raster.cpp')), '-o', str(library)], check=True)
        render = ct.CDLL(str(library)).render
    render.argtypes = [ct.c_int]*4 + [ct.c_double]*3 + [ct.c_void_p]*9
    render.restype = None

    def raster(items, eye, W, H, box, ss, up=(0, -1, 0)):
        cam = draw.camera(eye, up)
        tri, colours, owner = [], [], []
        for i, (name, c, matrix, _) in enumerate(items):
            t, k = draw.coloured(name+'.dat')
            tri.append(placed(t, matrix) @ cam.T)
            colours.append(np.where((k==16) | (k==24), c, k))
            owner.append(np.full(len(t), i, np.int32))
        triangles = np.ascontiguousarray(np.concatenate(tri), np.float64)
        ids = np.concatenate(owner)
        previous = np.asarray([not it[3] for it in items], np.uint8)
        palette, index = np.unique(np.concatenate(colours), return_inverse=True)
        rgb = np.array([draw.rgb(int(c)) for c in palette], np.uint8)[index]
        light = np.isin(palette, [15, 71, 7, 151, 135, 179, 383, 494])[index]
        image = np.empty((H, W, 3), np.uint8)
        mask = np.zeros((H*ss, W*ss), bool)
        raster.z = np.empty((H, W), np.float32)
        raster.new = np.empty((H, W), bool)
        arrays = [triangles, ids, previous, rgb, light, image, mask, raster.z, raster.new]
        render(W, H, ss, len(ids), *box, *[a.ctypes.data for a in arrays])
        if raster.tint:
            # Retain the same depth test and keep all old parts below arrows.
            # Only the colour of the slide and red receivers is brought back.
            accent = previous.copy()
            for i, (_,_,m,_) in enumerate(items):
                if m.tobytes() in raster.tint:
                    accent[i] = 0
            if not np.array_equal(accent,previous):
                tinted = np.empty_like(image)
                layers=[triangles,ids,accent,rgb,light,tinted,mask,raster.z,raster.new.copy()]
                render(W,H,ss,len(ids),*box,*[a.ctypes.data for a in layers])
                image = ((image.astype(np.uint16)*3 + tinted.astype(np.uint16)*2)//5).astype(np.uint8)
        return image, mask

    raster.tint = set()
    draw.raster = raster
