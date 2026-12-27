"""Can the builder see every hole that takes a new part? Finds a view where they can.

rings: (mouth centre, outward normal, hole id). A hole counts as seen when one of its mouths faces the viewer
and three quarters of a ring round it are free. A new part counts as seen when half of what it would show alone is free."""
import numpy as np, open3d as o3d
FREE,FACE,PART=.75,.3,.5
def unit(v): v=np.array(v,float); return v/np.linalg.norm(v)
class Sight:
    def __init__(self,tris,new,rings,seed=0,tips=()):
        """tris: one (n,3,3) array per part, shifted. new: indices of the new parts. tips: from tips(), counted as parts after the new ones."""
        T=np.concatenate(tris).astype(np.float32); self.sc=o3d.t.geometry.RaycastingScene()
        self.sc.add_triangles(o3d.core.Tensor(T.reshape(-1,3)),o3d.core.Tensor(np.arange(len(T)*3,dtype=np.uint32).reshape(-1,3)))
        self.rings=rings; R=[]
        for c,n,_ in rings:
            n=unit(n); e1=unit(np.cross(n,[1,0,0] if abs(n[0])<.9 else [0,1,0])); e2=np.cross(n,e1); a=np.linspace(0,2*np.pi,24,endpoint=False)
            R.append(np.array(c)+n*.8+9*(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2))
        self.R=np.array(R).reshape(-1,24,3); self.N=np.array([unit(n) for _,n,_ in rings]).reshape(-1,3); rg=np.random.default_rng(seed); self.P=[]; self.own=[]
        for i in new:
            t=tris[i]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); k=rg.choice(len(t),120,p=ar/ar.sum()); u,v=rg.random((2,120)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]
            o=o3d.t.geometry.RaycastingScene(); o.add_triangles(o3d.core.Tensor(t.reshape(-1,3).astype(np.float32)),o3d.core.Tensor(np.arange(len(t)*3,dtype=np.uint32).reshape(-1,3))); self.own.append(o)
            self.P.append(t[k,0]+u[:,None]*(t[k,1]-t[k,0])+v[:,None]*(t[k,2]-t[k,0]))
        for i,a,b in tips:
            t=tris[i]; u=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); k=rg.choice(len(t),6000,p=ar/ar.sum()); x,y=rg.random((2,6000)); f=x+y>1; x[f],y[f]=1-x[f],1-y[f]
            q=t[k,0]+x[:,None]*(t[k,1]-t[k,0])+y[:,None]*(t[k,2]-t[k,0]); d=(q-a)@u; q=q[(d>-1)&(d<L+1)]
            if len(q)<120: continue
            o=o3d.t.geometry.RaycastingScene(); o.add_triangles(o3d.core.Tensor(t.reshape(-1,3).astype(np.float32)),o3d.core.Tensor(np.arange(len(t)*3,dtype=np.uint32).reshape(-1,3))); self.own.append(o); self.P.append(q[:120])
        self.P=np.array(self.P).reshape(-1,120,3)
    def free(self,p,e,sc=None):
        s=p.shape; q=np.concatenate([p.reshape(-1,3)+e*.6,np.broadcast_to(e,(p.size//3,3))],1).astype(np.float32)
        return ~(sc or self.sc).test_occlusions(o3d.core.Tensor(q)).numpy().reshape(s[:-1])
    def look(self,eye):
        """(holes not seen, new parts not seen)"""
        e=unit(eye); best={h:0 for *_,h in self.rings}
        if self.rings:
            f=self.free(self.R,e).mean(1)*((self.N@e)>FACE)
            for (_,_,h),v in zip(self.rings,f): best[h]=max(best[h],v)
        pf=[self.free(q[None],e).sum()/max(1,self.free(q[None],e,o).sum()) for q,o in zip(self.P,self.own)]
        return {h for h,v in best.items() if v<FREE},{i for i,v in enumerate(pf) if v<PART}
def tips(joints,shift,picked):
    """(pin row, end, end) for the piece of each connecting pin or axle that goes into a hole in this step, in the pulled-apart drawing.
    picked: row numbers of the pins to check, such as those already on a finished unit or on the robot."""
    out=[]
    for i,h,_,_,so in joints:
        if i in picked and np.linalg.norm(shift[i]-shift[h])>=.1: out.append((i,*(np.array(x,float)+shift[i] for x in so)))
    return out
def views(): return [unit([np.sin(a)*np.cos(t),-np.sin(t),np.cos(a)*np.cos(t)]) for t in np.radians([10,22,35,48,62]+[-22,-38,-55]) for a in np.radians(np.arange(5,360,10))]
def plan(s,eye,turn=False):
    """(main view, second view or None, holes seen in neither). Keeps the wished view when it works. turn: the robot may be turned over."""
    e0=unit(eye); h0,p0=s.look(e0)
    if not h0 and not p0: return eye,None,set()
    C,D=[],[]  # D: from the other side, up instead of down; only for the second view
    for v in views():
        over=v[1]*e0[1]<0
        h,p=s.look(v); (D if over and not turn else C).append((len(h),len(p),np.degrees(np.arccos(np.clip(v@e0,-1,1))),tuple(v),h,p))
    ok=[c for c in C if c[0]==0 and c[1]==0]
    if ok: return min(ok,key=lambda c:c[2])[3],None,set()
    # two views: the main one stays as close to the wished one as it can, the second shows the rest
    allh={h for *_,h in s.rings}; best=None
    for c in [(len(h0),len(p0),0,tuple(e0),h0,p0)]+C:
        for d in C+D:
            left=len(c[4]&d[4]); lp=len(c[5]&d[5]); key=(left,lp,c[0]+3*c[1]+c[2]+.15*d[2])
            if best is None or key<best[0]: best=(key,c,d)
    _,c,d=best; return c[3],(d[3] if c[4]-d[4] or c[5]-d[5] else None),c[4]&d[4]

# --- from rows and moves, as in pull.py ---
def _place(L,a,u):
    """number of the hole line (a,u) in L, added when new. Holes on one line are one place for a pin."""
    for k,(c,v) in enumerate(L):
        if abs(u@v)>.999 and np.linalg.norm(np.cross(a-c,v))<1: return k
    L.append((a,u)); return len(L)-1
def marks(library,rows,shift):
    """(mouth centre, outward normal, hole id) for every hole that takes a part in this step, in the pulled-apart drawing.
    None on a part where every hole is used: nothing can go wrong there."""
    from pull import joints
    J=[]; used={}
    for i,h,_,_,so in joints(library,rows):
        if np.linalg.norm(shift[i]-shift[h])<.1: continue
        a,b=(np.array(x)+shift[h] for x in so); u=(b-a)/np.linalg.norm(b-a); _place(used.setdefault(h,[]),a,u); J.append((h,a,b,u))
    out=[]
    for h,a,b,u in J:
        L=[]
        for x,y in library.holes(rows[h][0]+'.dat'): x,y=np.array(x,float),np.array(y,float); _place(L,x,(y-x)/np.linalg.norm(y-x))
        if len(used[h])<len(L): at=(h,rows[h][0],tuple(((a+b)/2).round().tolist())); out+=[(a,-u,at),(b,u,at)]
    return out
def check(library,rows,moves,old,eye,whole=False):
    """rows: [part id, colour, position, matrix], the first `old` are in place. moves: [(row numbers, vector)], as for pull.pull.
    whole: the new parts are units built before, so their inner parts may be hidden, but not the pins that connect them.
    Returns a dict: rings for the renderer (rings2 for the second view), hidden (holes, parts) in the wished view, eye, second, left (holes seen in neither)."""
    sh=np.zeros((len(rows),3))
    for ii,v in moves: sh[list(ii)]=v
    rg=marks(library,rows,sh)
    T=[np.asarray(library.triangles(r[0]+'.dat'),float).reshape(-1,3,3)@np.reshape(r[3],(3,3)).T+np.array(r[2])+s for r,s in zip(rows,sh)]
    
    from pull import joints
    S=Sight(T,[] if whole else range(old,len(rows)),rg,tips=tips(joints(library,rows),sh,range(len(rows)) if whole else range(old))); h,p=S.look(eye); a,b,left=plan(S,eye)
    def shown(v):  # Only mouths that can be seen, so that no slivers of a ring show from behind a part.
        if v is None or not rg: return []
        e=unit(v); f=S.free(S.R,e).mean(1)*((S.N@e)>.05); return [(np.array(c).tolist(),np.array(n).tolist()) for (c,n,_),x in zip(rg,f) if x>=.35]
    return dict(rings=shown(a),rings2=shown(b),hidden=(sorted(h),sorted(p)),eye=[float(x) for x in a],second=b and [float(x) for x in b],left=sorted(left))
