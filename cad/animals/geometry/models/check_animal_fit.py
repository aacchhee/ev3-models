"""Geometry regressions for the animal mechanisms. Requires numpy and python-fcl.
Run from models: python check_animal_fit.py SCRATCH/ldraw-library.zip
Use --models to test a different checkout. All measurements are in LDraw units.
"""
import argparse
import json
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

import fcl
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from connections import Library, model, placed

X, Y, Z = np.eye(3)
GEARS = {'3648b', '3649', '10928', '32270', '32269', '32072', '32498'}
ANIMALS = (746, 646, 674, 647, 372, 416, 373, 431, 680, 715)


def spin(axis, a):
    x, y, z = axis
    k = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
    return np.eye(3) + np.sin(a)*k + (1-np.cos(a))*(k@k)


def turn(t, axis, centre, radians):
    m = t.copy()
    m[:3, 3] -= centre
    m[:3] = spin(axis, radians) @ m[:3]
    m[:3, 3] += centre
    return m


def offset(t, delta):
    m = t.copy()
    m[:3, 3] += delta
    return m


class Surfaces:
    def __init__(self, lib):
        self.lib = lib

    @lru_cache(None)
    def shape(self, name):
        vertices = self.lib.triangles(name).reshape(-1, 3)
        bvh = fcl.BVHModel()
        bvh.beginModel(len(vertices)//3, len(vertices))
        bvh.addSubModel(vertices, np.arange(len(vertices), dtype=np.int32).reshape(-1, 3))
        bvh.endModel()
        return bvh

    def object(self, name, matrix):
        return fcl.CollisionObject(self.shape(name),
                                   fcl.Transform(matrix[:3,:3].copy(), matrix[:3,3].copy()))


class Build:
    def __init__(self, surfaces, folder):
        self.mesh = surfaces
        self.lib = surfaces.lib
        self.step, self.part, self.pose = map(list, zip(*model(self.lib, folder/'model.ldr')))
        self.pid = [Path(s).stem for s in self.part]
        # The units that are built on the table, by name, and the step in which each goes in.
        info = json.loads((folder/'steps.json').read_text('utf8'))
        if folder.name == "fll-416":
            self.camel_plan = json.loads((folder/"plan.json").read_text("utf8"))
        if folder.name == "fll-674":
            self.plan = json.loads((folder/"plan.json").read_text("utf8"))
        self.unit = [s.get('unit') for s in info for _ in range(s['first'],s['last']+1)]
        self.joined = {name:n for n,s in enumerate(info,1) for name in s.get('join',())}
        self.p = np.array([t[:3,3] for t in self.pose])
        self.all = range(len(self.part))
        self.static = [self.mesh.object(n,t) for n,t in zip(self.part,self.pose)]
        self.box = np.array([self.bounds(i,t) for i,t in enumerate(self.pose)])
        self.errors = []

    def bounds(self, i, t):
        v = placed(self.lib.triangles(self.part[i]).reshape(-1,3), t)
        return np.stack((v.min(axis=0), v.max(axis=0)))

    def find(self, *ids):
        return [i for i in self.all if self.pid[i] in ids]

    def describe(self, i):
        return f'#{i+1} {self.pid[i]} (step {self.step[i]})'

    @lru_cache(None)
    def mated(self, i, j):
        # The pin core and insertion depth are independently tested by check.py.
        a, b = self.pid[i], self.pid[j]
        if {a,b} in ({'41897','56908'}, {'56145','44309'}):
            return np.linalg.norm(self.p[i]-self.p[j]) < 1
        if a in GEARS and b in GEARS:
            teeth = {'3649':40, '3648b':24, '10928':8}
            if a in teeth and b in teeth:
                return abs(np.linalg.norm(self.p[i]-self.p[j])-1.25*(teeth[a]+teeth[b])) < .2
            if a == b == '32270':
                return abs(np.dot(self.pose[i][:3,2],self.pose[j][:3,2])) < .001
        for centre, other in ((i,j),(j,i)):
            axis = self.pose[centre][:3,2]
            delta = self.p[other]-self.p[centre]
            if np.linalg.norm(np.cross(axis,delta))>.15:
                continue
            if self.pid[centre]=='56908' and self.pid[other] in ('3713','32123a','4265c'):
                return abs(np.dot(axis,self.pose[other][:3,2])) > .999
            if self.pid[centre]=='3648b' and self.lib.male(self.part[other]):
                return abs(np.dot(axis,self.pose[other][:3,0])) > .999
        for pin, host in ((i,j),(j,i)):
            if not self.lib.male(self.part[pin]):
                continue
            u = self.pose[pin][:3,0]
            for ends in self.lib.holes(self.part[host]):
                v,w = placed(np.array(ends), self.pose[host])
                if max(np.linalg.norm(np.cross(pt-self.p[pin],u)) for pt in (v,w)) < .2:
                    return True
        return False

    def clash(self, i, j, t, box=None):
        if box is None:
            box = self.bounds(i,t)
        lo, hi = self.box[j]
        if np.min(np.minimum(hi,box[1])-np.maximum(lo,box[0])) < .4:
            return False
        # Reject flush faces and slight drafting tolerances. The separating
        # translations include both part frames for oblique beam joints.
        def touch(m):
            return fcl.collide(self.mesh.object(self.part[i],m), self.static[j],
                               fcl.CollisionRequest(), fcl.CollisionResult()) > 0
        if not touch(t):
            return False
        for axes in (t[:3,:3],self.pose[j][:3,:3]):
            for u in axes.T:
                for dist in (.7,-.7):
                    if not touch(offset(t,dist*u)):
                        return False
        # The tangent plane at a rounded or recessed seat may be oblique.
        for direction in product((-1,0,1),repeat=3):
            if sum(abs(k) for k in direction) < 2:
                continue
            step = np.array(direction)/np.linalg.norm(direction)
            if not touch(offset(t,.7*step)):
                return False
        return True

    def solid(self):
        for i,j in combinations(self.all,2):
            if np.any(np.minimum(self.box[i,1],self.box[j,1]) -
                      np.maximum(self.box[i,0],self.box[j,0]) < .4):
                continue
            if not self.mated(i,j) and self.clash(i,j,self.pose[i],self.box[i]):
                self.errors.append('surface '+self.describe(i)+' / '+self.describe(j))

    def travel(self, moving, fixed, *legs):
        # Reverse the assembly path. Each module retains its internal geometry.
        d = np.zeros(3)
        for vector in legs:
            for q in np.linspace(0,1,int(np.ceil(np.linalg.norm(vector)/2))+1)[1:]:
                v = d + q*vector
                for i in moving:
                    box = self.box[i]+v
                    for j in fixed:
                        if i == j or np.any(box[0] >= self.box[j,1]-.4) or np.any(box[1] <= self.box[j,0]+.4):
                            continue
                        if self.mated(i,j):
                            continue
                        if self.clash(i,j,offset(self.pose[i],v),box):
                            self.errors.append(f'entry {self.describe(i)} against {self.describe(j)} at {v.round(1)}')
                            return
            d += vector

    def staging(self, n):
        if n == 416:
            for name, nstep in self.joined.items():
                group = [i for i in self.all if self.unit[i] == name]
                fixed = [i for i in self.all if self.joined.get(self.unit[i], self.step[i]) < nstep]
                self.travel(group, fixed, (-205 if name == 'right-seat' else 205)*X)
        if n == 372:
            for name, step in self.joined.items():
                parts = [i for i in self.all if self.unit[i] == name]
                fixed = [i for i in self.all if self.joined.get(self.unit[i],self.step[i]) < step]
                self.travel(parts, fixed, (-138 if name=='right-seat' else 138)*X)
        if n == 646:
            # Each side frame with sole and gear axles goes on from outside.
            for d in (-1,1):
                side = [i for i in self.all if self.unit[i]=='frames' and self.p[i,0]*d>0]
                self.travel(side,[i for i in self.all if self.step[i]<self.joined['frames'] and self.unit[i]!='frames'],80*d*X)
        if n == 647:
            # Each arm is finished on the table and pressed on from its side.
            for sign in (-1,1):
                arm = [i for i in self.all if self.unit[i]=='arms' and self.p[i,0]*sign>0]
                self.travel(arm,[i for i in self.all if self.step[i]<self.joined['arms'] and self.unit[i]!='arms'],160*sign*X)
        if n == 674:
            # The travel of each finished subassembly is in the step plan.
            for step in self.plan['steps']:
                if 'join' in step:
                    moving = [i for i in self.all if self.unit[i] == step['id']]
                    fixed = [i for i in self.all if self.step[i] < self.joined[step['id']] and i not in moving]
                    self.travel(moving, fixed, np.array(step['pull'][0][1]))
        if n == 715:
            # Resolve the table assemblies in their recorded order.
            for name, step in self.joined.items():
                moving = [i for i in self.all if self.unit[i] == name]
                seated = [i for i in self.all if self.joined.get(self.unit[i],self.step[i]) < step]
                if name in ('grip', 'drive'):
                    way = 174*Y
                else:
                    way = (-100 if name in ('right-wall','leg-1-mount','leg-3-mount') else 100)*X
                self.travel(moving, seated, way)
        if n == 680:
            # The mast with motor and sensor is lowered onto the black axle and two blue pins.
            mast = [i for i in self.all if self.unit[i] in ('mast','eyes','postL','postR')]
            self.travel(mast,[i for i in self.all if self.step[i]<=self.joined['mast'] and i not in mast],-200*Y)

    def movement(self,n):
        # Test swept links against the stationary structure in model coordinates.
        # Step groups include loose components. Use placement numbers, not steps,
        # for the two groups at the same stage of an assembly.
        def sweep(label, parts, surrounding, angles, motion):
            indices = np.array(list(surrounding),int)
            if not len(indices):
                raise ValueError('empty environment')
            walls = self.box[indices]
            for degree in angles:
                for i in parts:
                    m = motion(i, np.radians(degree))
                    b = self.bounds(i,m)
                    candidates = np.all((b[1]>walls[:,0]+.4)&(b[0]<walls[:,1]-.4),axis=1)
                    for j in indices[candidates]:
                        if not self.mated(i,j) and self.clash(i,j,m,b):
                            self.errors.append(f'{label}: {self.describe(i)} vs {self.describe(j)} at {degree} degrees')
                            return

        def sector(label, motor, axis, first, last, group, omit=()):
            fixed = set(self.all)-set(group)-set(omit)-{motor}
            sweep(label,group,fixed,range(first,last+1),
                  lambda i,a:turn(self.pose[i],axis,self.p[motor],a))

        cycle = range(0,360,5)
        if n == 674:
            trunk_motor, ear_motor = self.find('95658')
            ids = [i for step in self.plan['steps'] for i in step['refs']]
            trunk = [k for k, i in enumerate(ids) if 75 <= i <= 78 or 100 <= i <= 112]
            ears = [k for k, i in enumerate(ids) if i == 171 or 189 <= i <= 202 or 219 <= i <= 232]
            sector('trunk', trunk_motor, X, -24, 24, trunk)
            sector('ears', ear_motor, X, -32, 32, ears)
        if n == 715:
            swing, drive = self.find('95658')
            finger = [i for i in self.all if self.unit[i]=='grip' and i>self.find('99455')[0]]
            tail = [i for i in self.all if self.unit[i]=='tail' and self.step[i]>=self.step[swing]
                    and (self.p[i,2] > 260 and i != swing)]
            sector('finger',self.find('99455')[0],Z,-18,19,finger)
            sector('tail',swing,X,-65,26,tail)
            sector('pincer',drive,Y,-65,2,[i for i in self.all if self.unit[i]=='drive' and i>drive])
        if n == 746:
            # The beams with the four walking legs run in a circle on the cranks.
            walk = {i for i in self.all if self.pid[i]=='32271' or (self.pid[i],abs(self.p[i,2])) in (('32278',140),('2780',150))}
            def stride(i,a):
                return offset(self.pose[i],spin(Z,a)@(-20*Y)+20*Y)
            pins = set(self.find('3749','3673'))
            sweep('walk',walk,set(self.all)-walk-pins,cycle,stride)
            for gear in self.find('3649'):
                side = self.p[gear][0]
                shaft = {i for i in self.all if self.p[i][0]==side and (self.p[i][1]==self.p[gear][1] or i in pins)}
                sweep('shaft',shaft,set(self.all)-shaft-walk,cycle,
                      lambda i,a:turn(self.pose[i],Z,self.p[gear],a))
                sweep('crank',shaft-pins,walk,cycle,
                      lambda i,a:offset(turn(self.pose[i],Z,self.p[gear],a),spin(Z,a)@(20*Y)-20*Y))
        if n == 646:
            # The wings leave the bevel gear out, it turns against the gear on the motor.
            shaft = self.find('60485')[0]
            wings = [i for i in self.all if self.step[i]>=self.step[self.find('32009')[0]]]+[shaft,*self.find('32073')]
            sector('wings',shaft,X,-40,40,wings)
            for w in (-30,30):
                self.cycle(self.crawler()+[(wings,lambda i,a,w=np.radians(w):turn(
                    self.pose[i],X,self.p[shaft],w))],cycle)
        if n == 647:
            # The links bound the arm swing. Hubs and links move on their own.
            pivot = self.find('32556')[0]
            loose = [i for i in self.all if self.pid[i]=='32524' and abs(self.p[i,0]) in (120,200) or self.pid[i]=='3673' and self.unit[i]=='arms']
            arm = [i for i in self.all if self.unit[i]=='arms' and self.pid[i]!='40490' and i not in (pivot,*loose)]
            sector('forearms',pivot,X,-20,2,arm,loose)
        if n == 373:
            # The two legs with their soles against the leaning body.
            legs = [i for i in self.all if self.step[i] >= self.step[self.unit.index('feet')]-2]
            ankle = self.p[self.find('95658')[0]]
            sweep('rock',legs,set(self.all)-set(legs),range(-45,46),
                  lambda i,a:turn(self.pose[i],X,ankle,a))
        if n == 416:
            # The common shaft turns the rear gears. Each 40-tooth idler
            # reverses once, so the two 24-tooth cranks agree on each side.
            ids = [i for s in self.camel_plan['steps'] for i in s['refs']]
            at = {key: i for i, key in enumerate(ids)}
            groups = []
            def rotate(keys, ratio=1):
                centre = self.p[at[keys[0]]]
                groups.append(([at[k] for k in keys], lambda i,a: turn(self.pose[i],X,centre,ratio*a)))
            rotate([51,52,53,200,76,79,85,88])
            for j in (0,1):
                rotate([55+3*j,64+4*j,74+3*j,84+3*j])
                rotate([56+3*j,65+4*j,75+3*j],-.6)
                for first in (112+50*j,122+50*j):
                    rotate(range(first,first+4))
                v = (self.p[at[84+3*j]]-self.p[at[74+3*j]])*[0,1,1]
                rear = (self.p[at[85+3*j]]-self.p[at[76+3*j]])*[0,1,1]
                if not np.allclose(v,rear) or (j == 1 and not np.allclose(v,-other)):
                    self.errors.append('check the phase of the four camel crank pins')
                other = v
                feet = [at[86+3*j]] + [at[n+50*j+k] for n in (130,140) for k in range(9)]
                groups.append((feet,lambda i,a,v=v: offset(self.pose[i],spin(X,a)@v-v)))
            self.cycle(groups,cycle)
        if n == 372:
            self.cycle(self.crawler(separate=True), cycle)
        if n == 646:
            self.cycle(self.crawler(), cycle)
        if n == 680:
            # Each arm turns with its gear axle, the bushes under the beam hold it.
            jaw = [i for i in self.all if self.unit[i] in ('gears','arms') or self.pid[i]=='3713' and self.step[i]==self.joined['arms']+1]
            left = {i for i in jaw if self.p[i,0]<0}
            near, far = (next(i for i in jaw if self.unit[i]=='gears' and self.pid[i]==k) for k in ('44294','32073'))
            def swing(i,a):
                hand = 1 if i in left else -1
                return turn(self.pose[i],hand*Y,self.p[near if hand>0 else far],a)
            sweep('grab',jaw,set(self.all)-set(jaw),range(-6,19),swing)
            sweep('jaw gap',left,set(jaw)-left,range(-6,19),lambda i,a:turn(swing(i,a),Y,self.p[far],a))
        if n in (431,680):
            tyres = self.find('41897')
            sweep('wheels',tyres,set(self.all)-set(tyres),range(0,360,15),
                  lambda i,a:turn(self.pose[i],X,self.p[i],a))

    def crawler(self, separate=False):
        # The links and feet move on a circle without turning, the gears and crank pins spin.
        groups = []
        for d in (-1,1):
            side = [i for i in self.all if self.p[i,0]*d>0]
            wheels = [i for i in side if self.pid[i] in ('3648b','3649','10928')]
            pins = [i for i in side if self.pid[i]=='3673']
            hub = {i:min(wheels,key=lambda w:np.linalg.norm((self.p[w]-self.p[i])[1:])) for i in wheels+pins}
            v, *more = ((self.p[i]-self.p[hub[i]])*[0,1,1] for i in pins)
            if not more or any(np.linalg.norm(v-w) > .01 for w in more):
                self.errors.append('the crank pins of a side do not run in step')
            first = self.step[pins[0]]
            last = min((self.step[i] for i in self.find('32009')),default=1000)  # the wings of 646
            feet = [i for i in side if first<=self.step[i]<last and i not in pins and abs(self.p[i,0])!=140]
            if separate:
                # Feelers are stationary. The crank beams, their pins and both
                # white feet lie outboard of the gears throughout the stroke.
                feet = [i for i in side if abs(self.p[i,0]) >= 160]
            groups.append((feet,lambda i,a,v=v:offset(self.pose[i],spin(X,a)@v-v)))
            groups.append((list(hub),lambda i,a,hub=hub:turn(
                self.pose[i],X,self.p[hub[i]],{'3648b':1,'3649':-.6,'10928':-3}[self.pid[hub[i]]]*a)))
        return groups

    def cycle(self, groups, angles):
        # Every group moves by its own rule. Test it against the still parts and all other groups.
        owner = {i:k for k,(parts,_) in enumerate(groups) for i in parts}
        for degree in angles:
            pose = [groups[owner[i]][1](i,np.radians(degree)) if i in owner else t for i,t in enumerate(self.pose)]
            box = [self.bounds(i,pose[i]) if i in owner else self.box[i] for i in self.all]
            for i in owner:
                for j in self.all:
                    if owner.get(j)==owner[i] or (j in owner and j<i) or self.mated(i,j):
                        continue
                    if np.min(np.minimum(box[i][1],box[j][1])-np.maximum(box[i][0],box[j][0]))<.4:
                        continue
                    # Seen from part j, which clash() keeps at its drawn place.
                    if self.clash(i,j,self.pose[j]@np.linalg.inv(pose[j])@pose[i]):
                        self.errors.append(f'cycle {self.describe(i)} vs {self.describe(j)} at {degree} degrees')
                        return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library',type=Path)
    parser.add_argument('--models',type=Path,default=HERE)
    parser.add_argument('--ids',type=int,nargs='+',default=ANIMALS)
    args = parser.parse_args()
    surfaces = Surfaces(Library(args.library))
    fail = False
    for n in args.ids:
        build = Build(surfaces,args.models/f'fll-{n}')
        build.solid()
        build.staging(n)
        build.movement(n)
        print(n,len(build.part),'pieces',len(build.errors),'issues',flush=True)
        for err in build.errors:
            print('  ',err,flush=True)
        fail |= bool(build.errors)
        build.mated.cache_clear()
    return int(fail)


if __name__ == '__main__':
    sys.exit(main())
