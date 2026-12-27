"""Voxel occupancy per part type, cached in ./vox. Overlap counts in LDU³ by lookup."""
from lib import *
import os, tempfile
H=2.0
# Occupancy cache, one folder per library file. Set EV3_CHECK_CACHE to move it.
def cache_dir():
    st=os.stat(g.lib.zip.filename)
    base=os.environ.get('EV3_CHECK_CACHE') or os.path.join(tempfile.gettempdir(),f'ev3-routine-check-{os.getuid() if hasattr(os,"getuid") else 0}')
    return os.path.join(base,f'vox-{st.st_size}')
@cache
def vox(p):
    D=cache_dir(); os.makedirs(D,exist_ok=True)
    f=f'{D}/{p}.npz'
    if os.path.exists(f):
        z=np.load(f); return z['o'],z['g'],z['p']
    B=g._mesh(p)[2]; lo,hi=B.min(0),B.max(0)
    n=np.maximum(1,np.ceil((hi-lo)/H-1e-6)).astype(int); o=lo+H/2+((hi-lo)-n*H)/2
    ax=[o[i]+H*np.arange(n[i]) for i in range(3)]
    P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)+np.array([.013,.017,.011])
    I=np.eye(4); q=np.zeros(len(P),bool)
    for i in range(0,len(P),200000): q[i:i+200000]=g.inside(p,I,P[i:i+200000])
    G=q.reshape(tuple(n)); pts=P[q].astype(np.float32)
    tmp=f'{f}.{os.getpid()}.npz'
    np.savez_compressed(tmp,o=o,g=G,p=pts); os.replace(tmp,f); return o,G,pts
def aabb(p,t): return g.bounds(p,t)
def count(p,tp,q,tq):
    """voxels of p that lie in q, as LDU³ (uses the part with fewer points as the moving cloud)"""
    if len(vox(p)[2])>len(vox(q)[2]): p,tp,q,tq=q,tq,p,tp
    pts=vox(p)[2]
    if not len(pts): return 0,None
    w=pts@tp[:3,:3].T+tp[:3,3]
    lo,hi=aabb(q,tq); k=((w>lo-1)&(w<hi+1)).all(1)
    if not k.any(): return 0,None
    w=w[k]; o,G,_=vox(q); R=tq[:3,:3]
    l=(w-tq[:3,3])@R   # inverse of rotation
    i=np.floor((l-o)/H+.5).astype(int); ok=((i>=0)&(i<np.array(G.shape))).all(1)
    i=i[ok]; h=G[i[:,0],i[:,1],i[:,2]]; hit=w[ok][h]
    return len(hit)*H**3,(hit.min(0).round().tolist(),hit.max(0).round().tolist()) if len(hit) else None
def near(a,b,pad=0): return (np.minimum(a[1],b[1])-np.maximum(a[0],b[0])>pad).all()
def shiftm(t,v):
    m=t.copy(); m[:3,3]+=v; return m
