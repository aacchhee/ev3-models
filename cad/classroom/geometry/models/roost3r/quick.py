"""Optional orthographic triangle rasterizer for full runs."""
import ctypes as ct
from pathlib import Path
import numpy as np
import draw

def install(library):
    paint = ct.CDLL(str(library.resolve())).paint
    paint.restype = None
    draw.PAL[28] = "897d62"
    palette = np.array([draw.rgb(k) for k in range(1024)], np.float32)

    def raster(items, eye, W, H, box, ss, up=(0,-1,0)):
        cam = draw.camera(eye,up)
        triangles, owners, colours = [], [], []
        for i,(name, colour, pose, _) in enumerate(items):
            vertices, codes = draw.coloured(name+'.dat')
            triangles.append(vertices @ (cam @ pose[:3,:3]).T + cam @ pose[:3,3])
            owners.append(np.full(len(codes),i,np.int32))
            colours.append(np.where((codes==16)|(codes==24),colour,codes))
        tri = np.ascontiguousarray(np.concatenate(triangles),np.float32)
        owners = np.concatenate(owners)
        colours = np.concatenate(colours).astype(np.int32)
        if colours.min()<0 or colours.max()>=len(palette):
            raise ValueError('Unknown palette index')
        flags = np.array([i[3] for i in items],np.int32)
        z = np.empty((H*ss,W*ss),np.float32)
        ok = np.empty(z.shape,bool)
        fresh = np.empty_like(ok)
        rgb = np.zeros((H,W,3),np.float32)
        def pointers(*arrays):
            return [ct.c_void_p(a.ctypes.data) for a in arrays]
        x,y,scale = box
        paint(W*ss,H*ss,len(tri),*pointers(tri,owners,colours,flags,palette),
              ct.c_float(x),ct.c_float(y),ct.c_float(scale*ss),ss,*pointers(z,ok,fresh,rgb))
        raster.z,raster.new = z[::ss,::ss],fresh[::ss,::ss]
        return rgb,ok
    draw.raster = raster
