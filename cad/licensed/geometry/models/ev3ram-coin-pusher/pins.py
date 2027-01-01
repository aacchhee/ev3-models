"""Use the seated beam origins and real bores for the four rear insertions."""
from pathlib import Path
import numpy as np
import sys
root=Path.cwd()
sys.path[:0]=[str(root/p) for p in ('cad/variants','cad','tools/hole-marks','tools')]
import step_plan,assembly as g,draw
from collections import namedtuple
from PIL import Image
key='ev3ram-coin-pusher'
(root/'build').mkdir(exist_ok=True)
cad=root/'cad/licensed/geometry/models'/key
p,ls,fs=step_plan.load(cad)
def pose(i):
    s=ls[i].split()
    a,m=g.reference(s)
    return a[:-4],int(s[1]),m
hole=namedtuple('Hole','arm radius')
for n,beam,positions in [(2,1,[2,4,8,10]),(7,9,[3,5,7,9]),(9,12,[2,4,8,10])]:
    f=fs[n-1]
    old=[pose(i) for i in f.before]
    new=[(*pose(i),np.array([0,0,96])) for i in f.step['refs']]
    holes=[pose(beam)[2][:3,3]+[20*(i-6),0,10] for i in positions]
    rings=[(v,[0,0,1],hole(None,8)) for v in holes]
    arrows=[(v+[0,0,69],v+[0,0,14])for v in holes]
    out=root/'robots'/key/'guide'/f'{n}.webp'
    meta=Image.open(out).getexif()
    picture=draw.step(root/'build'/'pins.png', n, old, new, f.step['eye'], arrows=arrows,
                      W=1100,H=820,rings=rings,boxparts=[a[:2] for a in new])
    picture.save(out,quality=92,exif=meta)
