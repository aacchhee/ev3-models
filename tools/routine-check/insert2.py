"""Can each part be put in at its step in a straight way?

Strict replay: a pin leaves a hole only on the side of its collar
(a collar never passes a hole), and a group may first shift along the pins until they are out and then
leave in another direction. Changed here: takes a model file, returns its findings, and only parts that
the new ones are joined to (by the end of the step) are in the way, so units built on the table are free.
"""
from insert import *
from geometry import motor_bearings, welds


def run2(path, aa_to=None, only=None, tol=350., table=()):
    """One record per step: {step, stuck: [part numbers], table, loose, apart, best: [...], tight: [...]}.

    table: steps whose text starts a unit on the table. A stuck step whose parts go in when only that
    unit is there, with nothing from before it, gets table = that step. loose: the parts go in only while
    the parts of this many earlier steps are still loose. apart: as table, but for a unit no text announces.

    aa_to replaces the EV3 part (95646 = AA cover, 95646c01 = rechargeable battery).
    """
    R=[(n,s,aa_to if (aa_to and p in('95646','95646c01')) else p,c,t) for n,s,p,c,t in rows(path)]
    W=World(R); E=collections.defaultdict(set); PIN=collections.defaultdict(list); WELD={}
    for j in joints(R):
        cc=[i for i,x in enumerate(j['k']) if x=='c']; mid=(cc[0]+cc[-1]+1)/2 if len(cc)>=3 else None
        for h in j['holes']:
            a,b=j['male'],h['hole']; E[a].add(b);E[b].add(a); lo,hi=float(h['lo']),float(h['hi']); L=float(j['L'])
            # allowed: list of (direction of the PIN, shift needed)
            al=[]
            if mid is None: al=[(j['u'],hi),(-j['u'],L-lo)]
            elif (lo+hi)/2<mid: al=[(j['u'],hi)]
            else: al=[(-j['u'],L-lo)]
            PIN[a,b].append(al)
    # A split EV3 motor is inserted as one unit. Preserve the real rotation axis.
    for a,b in motor_bearings(R):
        n,o=R[a][0],R[b][0]
        if W.step[n]!=W.step[o]:
            raise ValueError(f"Insert motor case #{n} and rotor #{o} in the same step")
        E[n].add(o); E[o].add(n); WELD[n]=o
    for a,b in welds(R):
        n,o=R[a][0],R[b][0]
        if 'Tyre' in title(R[a][2]) or R[a][2]=='99948':
            W.base[(min(n,o),max(n,o))]=1e9; E[n].add(o);E[o].add(n)
            if W.step[n]==W.step[o]: WELD[n]=o  # a tyre put on in a later step must still go on
    def need(grp,others,d):
        """None if d is forbidden, else the shift that frees all pins"""
        d=np.array(d,float); s=0
        for a in grp:
            for b in E[a]:
                if b not in others: continue
                if WELD.get(a)==b or WELD.get(b)==a: return None
                for key,sg in (((a,b),1),((b,a),-1)):
                    for al in PIN.get(key,[]):
                        ok=[x for u,x in al if (u*sg)@d>.999]
                        if not ok: return None
                        s=max(s,min(ok))
        return s
    def slanted(grp,others):
        """Directions along pins that are not along an axis, for parts that sit at an angle."""
        out=[]
        for a in grp:
            for b in E[a]&others:
                for al in PIN.get((a,b),[])+PIN.get((b,a),[]):
                    for u,_ in al:
                        for d in (u,-u):
                            if np.abs(d).max()<.999 and all(d@e<.999 for _,e in out):
                                out.append((f'along ({d[0]:.1f}, {d[1]:.1f}, {d[2]:.1f})',d))
        return out
    def seg(grp,others,v0,d,dist,cand=None):
        worst=(0,None,None,0); d=np.array(d,float)
        lo=np.min([W.B[a][0] for a in grp],0)+v0; hi=np.max([W.B[a][1] for a in grp],0)+v0
        cand=[b for b in others if near((np.minimum(lo,lo+d*dist),np.maximum(hi,hi+d*dist)),W.B[b],.5)]
        if not cand: return worst
        k=np.argmax(abs(d)); far=max((W.B[b][1][k]-lo[k]) if d[k]>0 else (hi[k]-W.B[b][0][k]) for b in cand)/abs(d[k])+2
        far=min(far,dist); xs=[x for x in list(range(2,30,3))+list(range(32,int(dist)+8,6)) if x<far]+[far]
        for x in xs:
            v=v0+d*x
            for a in grp:
                for b in cand:
                    o=W.ov(a,b,v)
                    if o:
                        e=o-W.rest(a,b)
                        if e>worst[0]: worst=(e,a,b,x)
            if worst[0]>tol: return worst
        return worst
    dirs=dict(DIRS); last=max(W.step.values()); out=[]
    def around(first,k):
        """(parts of steps first..k, earlier parts that hang together with them by the end of step k)"""
        new=[n for n in W.T if first<=W.step[n]<=k]
        # only what hangs together with a new part by the end of this step can be in its way
        table={n for n in W.T if W.step[n]<=k}
        here=set(new); todo=list(new)
        while todo:
            for y in E[todo.pop()]&table-here: here.add(y); todo.append(y)
        return new,[n for n in W.T if W.step[n]<first and n in here]
    def solve(new,old):
        rem=set(new); log=[]
        while rem:
            cands=[frozenset([n]) for n in sorted(rem,reverse=True)]
            cands+=sorted(comps(rem,E),key=len)
            for a,b in WELD.items():
                if a in rem and b in rem: cands.insert(0,frozenset([a,b]))
            cands=[c for c in cands if not any((a in c)!=(b in c) and a in rem and b in rem for a,b in WELD.items())]
            for n in sorted(rem):
                g1=frozenset([n]+[x for x in E[n] if x in rem])
                if g1 not in cands: cands.append(g1)
            done=False; best=[]
            for grp in cands:
                others=set(list(old)+list(rem))-grp
                if not others: log.append((sorted(grp),'free','')); rem-=grp; done=True; break
                for nm,d in list(dirs.items())+slanted(grp,others):
                    s=need(grp,others,d)
                    if s is None: continue
                    w=seg(grp,others,np.zeros(3),d,700)
                    if w[0]<=tol: log.append((sorted(grp),nm,f'tight {w[0]:.0f} #{w[1]}x#{w[2]}@{w[3]:.0f}' if w[0]>=250 else '')); rem-=grp; done=True; break
                    best.append((w[0],sorted(grp),nm,(w[1],w[2],round(float(w[3])))))
                    if s and s<200:
                        for extra in (1,12):
                            w1=seg(grp,others,np.zeros(3),d,s+extra)
                            if w1[0]>tol: break
                            for nm2,d2 in dirs.items():
                                if abs(np.dot(d,d2))>.9: continue
                                w2=seg(grp,others,np.array(d,float)*(s+extra),d2,700)
                                if w2[0]<=tol: log.append((sorted(grp),f'{nm} {s+extra:.0f} then {nm2}','')); rem-=grp; done=True; break
                            if done: break
                    if done: break
                if done: break
            if not done:
                log.append((sorted(rem),'STUCK',[(b[1],b[2],b[3]) for b in sorted(best,key=lambda b:b[0])[:3]])); break
        return log
    # steps whose new parts hang on nothing earlier: a unit may start there even if no text says so
    starts={t for t in range(2,last+1) if (a:=around(t,t))[0] and not a[1]}
    for k in range(1,last+1):
        if only is not None and k not in only: continue
        new,old=around(k,k)
        log=solve(new,old)
        def fails(parts, others):
            return any(d=='STUCK' for _,d,_ in solve(parts, others))
        loose=0; unit=0; apart=0
        if any(d=='STUCK' for _,d,_ in log):
            stuck_now=next(g_ for g_,d,_ in log if d=='STUCK')
            # a stuck part belongs to a unit only if it hangs on an earlier part of that unit
            def of_unit(t): return t==k or any(t<=W.step[y]<k for n in stuck_now for y in E[n])
            for t in sorted((t for t in table if k-15<=t<=k and of_unit(t)), reverse=True)[:4]:
                if not fails(new, [n for n in old if W.step[n]>=t]): unit=t; break
            if not unit:
                for m in range(1,min(3,k-1)+1):
                    if not fails(*around(k-m,k)): loose=m; break
            if not unit and not loose:
                for t in sorted((t for t in starts if k-8<=t<=k and of_unit(t)), reverse=True)[:3]:
                    if not fails(new, [n for n in old if W.step[n]>=t]): apart=t; break
        stuck=[list(g_) for g_,d,t in log if d=='STUCK']
        out.append(dict(step=k, stuck=stuck[0] if stuck else [], loose=loose, table=unit, apart=apart,
            best=[{'parts':g_,'way':nm,'hits':[w[0],w[1]],'at':w[2]} for g_,d,t in log if d=='STUCK' for g_,nm,w in t],
            tight=[{'parts':g_,'way':d,'note':t} for g_,d,t in log if t and d!='STUCK'],
            turns=[{'parts':g_,'way':d} for g_,d,t in log if 'then' in d]))
    return out
