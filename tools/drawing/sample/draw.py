import json,subprocess,sys
sys.path.insert(0,''+__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
import prepare; from pathlib import Path
P={i:[pid,col,pos,m] for i,n,pid,col,pos,m in json.load(open('parts.json'))}
step={i:n for i,n,*_ in json.load(open('parts.json'))}
prepare.BUILD=Path('.').resolve(); import shutil,os
if not os.path.exists('ldraw-library.zip'): shutil.copy(Path(__file__).resolve().parents[3]/'ldraw/used-parts.zip','ldraw-library.zip')
if not os.path.exists('s-cad.json'): prepare.geometry({p[0] for p in P.values()},prefix='s-')
def mv(i,d): p=P[i]; return [p[0],p[1],[a+b for a,b in zip(p[2],d)],p[3]]
jobs=[]
def scene(name,eye,old,new,arrows,size=1150,width=9,variants='abc',up=None):
    # new: {(dx,dy,dz): [ids]}
    parts=[P[i] for i in old]+[mv(i,d) for d,ids in new.items() for i in ids]
    for v in variants:
        jobs.append(dict(file=f'out/{name}-{v}.png',eye=eye,parts=parts,previous=len(old),size=size,arrows=arrows,width=width,outline=v in 'ab',full=False))
# 1 wheel on the axle, right track on the table (after step 4)
old=list(range(18,36))
G=(-112,0,0);R=(125,0,0);B=(185,0,0)
scene('s1',[1.25,-.75,.75],old,{G:[36,37],R:[38],B:[39]},
      [[[92,0,-40],[204,0,-40]],[[364,0,-40],[312,0,-40]]])
# 2 ladder into the right track
old=[i for i in P if step[i]<=6]
L=(-120,0,0); new=[i for i in P if step[i]==7]
scene('s2',[-.8,-.5,-1.2],old,{L:new},[[[-22,0,-260],[88,0,-260]],[[-22,0,-300],[88,0,-300]]])
q=[i-min(new) for i in new]; b=min(new)
rear=[-.8,-.5,-1.2]
S=lambda *k:[b+x for x in k]
scene('s2g1',rear,[],{(0,0,0):S(0),(-45,0,0):S(1),(45,0,0):S(2),(0,0,.001):S(3),(-45,0,.001):S(4),(45,0,.001):S(5)},
  [[[-62,0,z],[-24,0,z]] for z in(-260,-300)]+[[[62,0,z],[24,0,z]] for z in(-260,-300)],520,6,'b')
scene('s2g2',rear,S(0,1,2,3,4,5),{(-60,0,0):S(6),(60,0,0):S(7)},[[[s*92,0,z],[s*66,0,z]] for z in(-260,-300) for s in(-1,1)],560,6,'c')
scene('s2g3',rear,S(0,1,2,3,4,5,6,7),{(-45,0,0):S(8,10),(45,0,0):S(9,11),(-100,0,0):S(12),(100,0,0):S(13)},
  [[[s*170,0,z],[s*145,0,z]] for z in(-260,-300) for s in(-1,1)],620,6,'c')
# 3 white panels on the EV3
old=[i for i in P if step[i]<=17]
scene('s3',[-.75,-.5,-1.2],old,{(-105,0,0):[245,246,247],(105,0,0):[248,249,250]},
  [[[s*182,y,-400],[s*92,y,-400]] for s in(-1,1) for y in(-60,-100)])
# icons
ic=set()
for i in (36,37,38,39,*new,*range(245,251)): ic.add((P[i][0],P[i][1]))
for pid,col in ic:
    rot=[0,0,1,0,1,0,-1,0,0] if pid in('4519','32209','2780') else [1,0,0,0,1,0,0,0,1]
    jobs.append(dict(file=f'out/i-{pid}-{col}.png',eye=[.8,-.9,1] if pid not in('64681','64393') else [.35,-1.1,.7],parts=[[pid,col,[0,0,0],rot]],previous=0,size=170,arrows=[],width=1,outline=False,full=True))
sel=sys.argv[1:]
json.dump([j for j in jobs if not sel or any(s in j['file'] for s in sel)],open('jobs.json','w'))
subprocess.run(['node','run.cjs'],check=True)
