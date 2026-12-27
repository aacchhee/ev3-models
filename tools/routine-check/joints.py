"""Typed joints. A male feature = axis with a per-LDU profile. A hole = axis with per-LDU profile."""
from lib import *
def unit(v): return v/np.linalg.norm(v)
def frame(u):
    r=np.eye(3)[np.argmin(np.abs(u))]; x=unit(np.cross(u,r)); return x,np.cross(u,x)
@cache
def pts(p): return g.lib.samples(p+'.dat')
def profile(p,a,b,rmax=9.5):
    """per LDU slice along a->b: (min radius per quadrant..., flags)"""
    P=pts(p); u=unit(b-a); L=np.linalg.norm(b-a); d=P-a; t=d@u; k=(t>-.2)&(t<L+.2)
    d=d[k]; t=t[k]; r=np.linalg.norm(d-t[:,None]*u,axis=1); k=r<rmax
    return d[k],t[k],r[k],u,L
@cache
def holes(p):
    """[(a,b,kinds)] kinds per 1 LDU slice: x cross, o round, . open"""
    out=[]
    for a,b in g.lib.holes(p+'.dat'):
        d,t,r,u,L=profile(p,a,b)
        # cross direction found from ribs: test angle offsets
        x,y=frame(u); ang=np.degrees(np.arctan2(d@y,d@x))
        kinds=''
        for s in range(int(round(L))):
            k=(t>=s-.05)&(t<s+1.05)
            rr=r[k];aa=ang[k]%360
            ribs=rr<5.2
            q=set((aa[ribs]//30).astype(int))
            rd=set((aa[(rr>5.6)&(rr<6.6)]//45).astype(int))
            kinds+='x' if len(q)>=4 and rr.size and (rr[ribs].size>0) and rr.min()>1.0 else ('o' if len(rd)>=6 else '.')
        out.append((a,b,kinds))
    return out
@cache
def males(p):
    """[(a,b,kinds)] for pins and axles and built-in pins: r round, x cross, c collar"""
    out=[]
    if g.lib.male(p+'.dat'):
        a,b=g.lib.pin_axis(p+'.dat'); segs=[(a.astype(float),b.astype(float))]
    else:
        segs=[]
        def walk(q,base):
            for c,tr in g.lib.refs(q):
                w=base@tr;k=Path(c).name
                if re.match(r'(connect\d*|confric\d*|axleend20)\.dat',k):
                    tri=g.lib.triangles(c).reshape(-1,3); y0,y1=tri[:,1].min(),tri[:,1].max()
                    o=w[:3,3]; ax=w[:3,1]; segs.append((o+y0*ax,o+y1*ax))
                elif str(c).startswith('s/'): walk(c,w)
        walk(p+'.dat',np.eye(4))
    for a,b in segs:
        d,t,r,u,L=profile(p,a,b,14)
        x,y=frame(u); ang=np.degrees(np.arctan2(d@y,d@x))
        kinds=''
        for s in range(int(round(L))):
            k=(t>=s-.05)&(t<s+1.05); rr=r[k]; aa=ang[k]%360
            if not rr.size: kinds+='?';continue
            m=rr.max()
            big=set((aa[(rr>4.6)]//15).astype(int))
            kinds+='c' if (m>6.7 and g.lib.male(p+'.dat')) else ('r' if len(big)>=18 else 'x')
        out.append((a,b,kinds))
    return out
def joints(R):
    """list of dicts for each male feature i with each hole j that is coaxial with overlap"""
    H=[]
    for n,s,p,c,t in R:
        for h,(a,b,k) in enumerate(holes(p)): H.append((n,h,*placed(np.array([a,b]),t),k))
    J=[]
    for n,s,p,c,t in R:
        for mi,(a,b,k) in enumerate(males(p)):
            A,B=placed(np.array([a,b]),t); u=unit(B-A); L=np.linalg.norm(B-A)
            got=[]
            for hn,h,ha,hb,hk in H:
                if hn==n: continue
                hu=unit(hb-ha)
                if abs(hu@u)<.999: continue
                off=np.linalg.norm(np.cross(ha-A,u))
                if off>1.0: continue
                s0,s1=(ha-A)@u,(hb-A)@u; lo,hi=max(0,min(s0,s1)),min(L,max(s0,s1))
                if hi-lo<2: continue
                # kinds along overlap
                mk=''.join(k[min(len(k)-1,int(x))] for x in np.arange(lo+.5,hi))
                def hkind(x):
                    q=(x-s0) if s1>s0 else (s0-x)
                    return hk[min(len(hk)-1,max(0,int(q)))]
                fk=''.join(hkind(x) for x in np.arange(lo+.5,hi))
                got.append(dict(hole=hn,h=h,lo=lo,hi=hi,mk=mk,fk=fk,off=off))
            J.append(dict(male=n,mi=mi,part=p,step=s,A=A,B=B,u=u,L=L,k=k,holes=sorted(got,key=lambda z:z['lo'])))
    return J
