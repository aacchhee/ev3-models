"""Straight-line sweep helpers for insert2.py."""
from vox import *
from joints import joints
import itertools
TOL=350.
class World:
    def __init__(s,R):
        s.T={n:(p,t) for n,st,p,c,t in R}; s.B={n:aabb(p,t) for n,st,p,c,t in R}; s.step={n:st for n,st,p,c,t in R}
        s.base={}
    def ov(s,a,b,v=None):
        (p,t),(q,u)=s.T[a],s.T[b]
        A=s.B[a] if v is None else (s.B[a][0]+v,s.B[a][1]+v)
        if not near(A,s.B[b],.5): return 0
        return count(p,t if v is None else shiftm(t,v),q,u)[0]
    def rest(s,a,b):
        k=(min(a,b),max(a,b))
        if k not in s.base: s.base[k]=s.ov(*k)
        return s.base[k]
    def path(s,grp,others,d,reach=700,tol=TOL):
        """max extra overlap on the way out along d, and with whom. stops at the first hit over tol"""
        d=np.array(d,float); worst=(0,None,None,0)
        lo=np.min([s.B[a][0] for a in grp],0); hi=np.max([s.B[a][1] for a in grp],0)
        cand=[b for b in others if near((np.minimum(lo,lo+d*reach),np.maximum(hi,hi+d*reach)),s.B[b],.5)]
        if not cand: return worst
        # distance until boxes clear
        k=np.argmax(abs(d)); far=max((s.B[b][1][k]-lo[k]) if d[k]>0 else (hi[k]-s.B[b][0][k]) for b in cand)/abs(d[k])+2
        far=min(far,reach)
        ds=[2,4,7,10,14,18,22]+list(np.arange(27,far+6,6))
        for x in ds:
            if x>far+6: break
            v=d*x
            for a in grp:
                for b in cand:
                    o=s.ov(a,b,v)
                    if o:
                        e=o-s.rest(a,b)
                        if e>worst[0]: worst=(e,a,b,x)
            if worst[0]>tol: return worst
        return worst
DIRS={'+x':(1,0,0),'-x':(-1,0,0),'+y down':(0,1,0),'-y up':(0,-1,0),'+z':(0,0,1),'-z':(0,0,-1)}
def comps(ids,edges):
    ids=set(ids);out=[]
    while ids:
        st=[ids.pop()];c=set(st)
        while st:
            x=st.pop()
            for y in edges[x]&ids: ids.discard(y);c.add(y);st.append(y)
        out.append(frozenset(c))
    return out
