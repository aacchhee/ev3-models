"""Check ambiguous insertions in the actual loose assemblies and sample the moving mechanisms."""
import os
import sys

os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
from illustrate import load, HERE, ROOT
sys.path.insert(0, str(ROOT/'tools'/'routine-check'))

import audit_geometry as g
from connections import reference, placed
import numpy as np


def poses():
    g.setup(str(ROOT/'ldraw'/'used-parts.zip'))
    plan,rows,frames = load(HERE)
    parts = {}
    for i,row in rows.items():
        name,t = reference(row.split())
        parts[i] = name[:-4],t
    return parts,plan,frames


def insertion(parts, frames, actions):
    """Generic insertion sees only the final model and cannot separate nested subassemblies."""
    bounds = {i: np.array(g.bounds(*part)) for i,part in parts.items()}
    checked = set()
    for number,frame in enumerate(frames,1):
        if number not in actions:
            continue
        delta = {i: np.array(v,float) for group,v in frame.pull for i in group}
        if not delta:
            raise ValueError(('Missing pull',number))
        for i,v in delta.items():
            if not np.any(v):
                continue
            for j in frame.assembled:
                if i == j or (j in delta and j < i and delta[j].any()):
                    continue
                move = v - delta.get(j,0)
                size = np.linalg.norm(move)
                if size == 0:
                    continue
                lo,hi = bounds[i]
                a,b = bounds[j]
                if np.any(np.minimum(hi+np.maximum(move,0),b)-np.maximum(lo+np.minimum(move,0),a)<1.5):
                    continue
                name,m = parts[i]
                for step in np.arange(1.5,size,3):
                    u = move*step/size
                    if np.any(np.minimum(hi+u,b)-np.maximum(lo+u,a)<1.5):
                        continue
                    volume = g.shared((name, g.shift(*u) @ m), parts[j])
                    if volume and volume[0] >= 350:
                        raise ValueError((number,frame.step['id'],i,j,round(step,2),volume))
        print('Insertion', number, frame.step['id'], flush=True)
        checked.add(number)
    if checked != actions:
        raise ValueError(('Missing insertion',actions-checked))


def drive(parts):
    """Fixed machine against the travelling hopper. The belt is checked separately."""
    fixed = list(range(33,192))
    moving = [i for i in range(192,345) if i not in range(233,240)]
    a = np.array([g.bounds(*parts[i]) for i in fixed])
    b = np.array([g.bounds(*parts[i]) for i in moving])
    # 95648 is a housing and a sprung red plunger. At the manual test
    # limit the drawing requires compression, which is a physical check.
    switch = parts[121][1]
    contact = switch[0,3]-80-(parts[244][1][0,3]+10)
    children = [reference(line.split()) for line in g.lib.text('95648.dat').splitlines()
                if line.startswith('1 ')]
    if {name for name,t in children} != {'99385c01.dat','99386.dat'}:
        raise ValueError('Recheck touch sensor children')
    for dx in [*range(-360,46,6),contact,45]:
        travel = max(0,dx-contact)
        if travel>5.6:
            raise ValueError(('Plunger overtravel',travel))
        radius = 15/np.sin(np.pi/10)
        height = -np.sqrt(radius**2-(parts[234][1][0,3]+dx-300)**2) if dx>=contact else 0
        dy = height-parts[234][1][1,3] if dx>=contact else 0
        x = b+[dx,dy,0]
        pairs = np.nonzero(np.all((np.minimum(a[:,None,1],x[None,:,1])
                                  -np.maximum(a[:,None,0],x[None,:,0]))>=3,axis=2))
        for i,j in zip(*pairs):
            name,m = parts[moving[j]]
            obstacles = [parts[fixed[i]]]
            if fixed[i]==121:
                obstacles = [(p[:-4],g.shift(travel if p=='99386.dat' else 0,0,0) @ switch @ t)
                             for p,t in children]
            for obj in obstacles:
                hit = g.shared(obj,(name, g.shift(dx,dy,0)@m))
                if hit and hit[0]>50:
                    raise ValueError(('Travel',dx,fixed[i],moving[j],hit))
    print('Hopper stroke sampled against the frame every 2.4 mm and at the hand limit')


def feed(parts):
    """Cam turns +180 degrees towards the yellow half bushes then reverses."""
    base = np.linalg.inv(parts[192][1])
    local = {i:(p,base@m) for i,(p,m) in parts.items() if 192<=i<=344}
    moving = {193,194,199,200,201}
    slide = set(range(308,318))
    fixed = set(local)-moving-slide
    for angle in range(0,181,15):
        # The cam pin has a one-stud throw. Leave 1 LDU of take-up at the follower.
        height = max(0,-20*np.cos(np.radians(angle))-1)
        carrier = g.shift(0,height,0)
        cam = g.rotation(angle,'z',[0,0,0])
        scene = {i:(p,cam@m if i in moving else carrier@m if i in slide else m)
                 for i,(p,m) in local.items()}
        for i in {200}|slide:
            for j in fixed|(slide if i==200 else set()):
                hit = g.shared(scene[i],scene[j])
                if hit and hit[0]>50:
                    raise ValueError(('Cam',angle,height,i,j,hit))
    print('Feeder sampled every 15 degrees with a 19 LDU follower rise')


def cables(parts,plan):
    """Sample route lengths and clearance against the fixed and moving meshes."""
    from open3d.core import Tensor
    from open3d.t.geometry import RaycastingScene
    import draw

    def scene(ids):
        world = RaycastingScene(nthreads=1)
        for i in ids:
            name,t = parts[i]
            v = placed(g._triangles(name+'.dat').reshape(-1,3),t)
            world.add_triangles(v.astype('float32'),np.arange(len(v),dtype='uint32').reshape(-1,3))
        return world

    fixed = [*range(33,192),*range(233,240),*range(345,388)]
    moving = [i for i in range(192,345) if i not in fixed]
    frame, tray = scene(fixed), scene(moving)
    # Incident rays stop at the top of the sensor where the colour is read.
    ray = Tensor(np.array([[-120,-200,-286,0,1,0]],dtype='float32'))
    first = frame.cast_rays(ray,nthreads=1)
    if fixed[int(first['geometry_ids'].numpy()[0])] != 63:
        raise ValueError('Blocked sensor lens')
    travel = [-360,-300,-240,-180,-120,-60,0,30,45]
    for key,nominal in [('touch',350),('colour',250),('drive',500),('feeder',350)]:
        maximum = 0
        for dx in (travel if key=='feeder' else [0]):
            points = np.array(plan['routes'][key]['points'],float)
            if key=='feeder':
                points[-4:,0] += dx
            draw.tube(key,points)
            triangles = draw.TUBE[key+'.dat'][0]
            # In the shared drawing each slice has 14 vertices, followed by two end caps.
            centres = triangles[:-28:2,0].reshape(-1,14,3).mean(axis=1)
            length = .4*np.linalg.norm(np.diff(centres,axis=0),axis=1).sum()
            maximum = max(maximum,length)
            for world,ids in [(frame,fixed),(tray,moving)]:
                for offset in (travel if world is tray and key!='feeder' else [dx]):
                    line = (centres-[offset if world is tray else 0,0,0]).astype('float32')
                    res = world.compute_closest_points(line,nthreads=1)
                    d = np.linalg.norm(line-res['points'].numpy(),axis=1)
                    near = set(np.array(ids)[res['geometry_ids'].numpy()][d<3.6])
                    ports = {45,{'touch':121,'colour':63,'drive':117,'feeder':192}[key]}
                    if near-ports:
                        raise ValueError(('Cable',key,offset,near-ports))
        if nominal-maximum < 12:
            raise ValueError(('Cable reserve',key,maximum))
        print(f'{key} cable up to {maximum:.1f} mm of {nominal} mm')
