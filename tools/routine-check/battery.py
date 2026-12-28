#!/usr/bin/env python3
"""Can the batteries of a finished EV3 robot be changed? battery.py MODEL.ldr [...]

For every model: does each battery fit (AA cells under the lid, rechargeable pack), can it leave
straight away from the EV3, and does the charging plug reach the pack while everything stays built.
Row numbers count the type-1 lines from 1, like routine.py.

Charging socket: in LDraw 95656 at x 0, y 80, z -111 of the EV3 (the end with ports 1 to 4), opening
towards -z. The space kept for the plug is the 20 LDU wide groove LEGO left for it in the EV3, 75 LDU
(30 mm) long. The lid and the pack must be free over 120 LDU (48 mm).
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np, vox
from lib import g, rows, title
g.setup(Path(__file__).resolve().parents[2]/'ldraw/used-parts.zip')
BRICKS={'95646','95646c01','99141c01'}; LID,PACK='99143','95656'
H=2.; r=np.arange(-9,10,H); X,Y,Z=np.meshgrid(r,r,-111-np.arange(1,75,H),indexing='ij'); k=X**2+Y**2<=100
PLUG=np.stack([X[k],Y[k]+80,Z[k]],-1)
def moved(t,x,y,z): m=t.copy(); m[:3,3]+=t[:3,:3]@np.array([x,y,z],float); return m
def inside(points,q,tq):
    l=(points-tq[:3,3])@tq[:3,:3]; o,G,_=vox.vox(q); i=np.floor((l-o)/H+.5).astype(int)
    ok=((i>=0)&(i<np.array(G.shape))).all(1); i=i[ok]; return int(G[i[:,0],i[:,1],i[:,2]].sum()*H**3)
def check(path):
    R=rows(path); e=[r for r in R if r[2] in BRICKS]
    if len(e)!=1: return print(path,': no EV3, or more than one'),1
    t=e[0][4]; other=[]
    for r in R:
        if r is e[0] or r[2] in (LID,PACK): continue
        try: vox.vox(r[2]); vox.aabb(r[2],r[4]); other.append(r)
        except Exception: print('part not in the archive, left out:',r[2])
    show=lambda d:'; '.join(f'#{n} step {s} {title(p)} ({v})' for (n,s,p),v in d.items()) or 'free'
    print('==',path)
    for name,part in (('AA lid',LID),('rechargeable',PACK)):
        fit={};out={}
        for n,s,p,_,m in other:
            a=vox.count(part,moved(t,0,90,0),p,m)[0]
            if a>=150: fit[n,s,p]=a
            for d in range(4,121,4):
                b=vox.count(part,moved(t,0,90+d,0),p,m)[0]
                if b>a+100: out[n,s,p]=f'at {d}'; break
        print(f' {name} fits: {show(fit)}\n {name} out: {show(out)}')
    w=PLUG@t[:3,:3].T+t[:3,3]; hit={}
    for n,s,p,_,m in other:
        v=inside(w,p,m)
        if v>=60:
            hit[n,s,p]=v
    print(f' charging plug: {show(hit)}',flush=True)
for f in sys.argv[1:]:
    try: check(f)
    except Exception as x: print('==',f,'NOT CHECKED',repr(x)[:200],flush=True)
