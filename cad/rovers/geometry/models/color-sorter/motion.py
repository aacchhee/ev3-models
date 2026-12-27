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


def insertion(parts, frames):
    """Replay the physical groups, including joins hidden by cropped detail views."""
    bounds = {i: np.array(g.bounds(*part)) for i,part in parts.items()}
    checked = set()
    snaps = set()

    def contact(i,j,m,step):
        hit = g.shared((parts[i][0],m @ parts[i][1]),parts[j])
        if not hit or hit[0]<350:
            return
        if parts[i][0]==parts[j][0]=='57518' and step<=12:
            # Only a neighbouring hinge can flex to accept a pin.
            ends = [placed(np.array([[0.,0,0],[0,0,-30]]),parts[k][1]) for k in (i,j)]
            if min(np.linalg.norm(a-b) for a,b in zip(ends[0],ends[1][::-1]))<.002:
                snaps.add(tuple(sorted((i,j))))
                return
        raise ValueError((number,key,i,j,round(step,2),hit))

    def sweep(ids, fixed, moves):
        lo,hi = np.stack([bounds[i] for i in fixed],axis=1)
        for move,step in moves:
            for i in ids:
                name,m = parts[i]
                a,b = g.bounds(name,move@m)
                for n in np.flatnonzero(np.all(np.minimum(hi,b)-np.maximum(lo,a)>=3,axis=1)):
                    contact(i,fixed[n],move,step)

    for number,frame in enumerate(frames,1):
        key = frame.step['id']
        if not frame.pull or key in ('battery','chassis'):
            continue
        delta = {i:np.array(v,float) for group,v in frame.pull for i in group}
        if not any(np.any(d) for d in delta.values()):
            raise ValueError(('Missing path',key))
        if key=='conveyor':
            for i in frame.step['join']:
                delta[i]=delta[133]
        # The first eight steps each repeat a four-piece loose build twice.
        all_ids = [i for i in frame.assembled if i>32]
        if number<=8:
            delta.update({i+4:v for i,v in delta.items()})
            all_ids = sorted({i+j for i in frame.step['draw'] for j in [0,4]})
        # A copy indicator represents identical short, loose tread strips.
        strips = key in ('return-run','top-run')
        if strips:
            first = all_ids[0]
            width = len(frame.step['draw'])
            if len(all_ids)%width or not all_ids==list(range(first,first+len(all_ids))):
                raise ValueError(('Unequal tread strips',key))
            delta = {i:delta[first+(i-first)%width] for i in all_ids}
        fixed = [i for i in all_ids if i not in delta]
        if key=='chute-seat':
            from fitting import tilt
            motor = parts[192][1]
            raised = tilt(motor,30)
            moves = [(g.shift(dx,0,0)@raised,dx) for dx in range(106,0,-2)]
            moves += [(tilt(motor,a),a) for a in range(30,0,-2)]
            sweep(list(delta), fixed, moves)
        elif key=='thread':
            from fitting import around
            # Introduce the straight strip from the end opposite the motor.
            # All 25 treads repeat the same path. Check one full traversal.
            lead=387
            start=825
            shift=int(delta[lead][1])
            straight=around(lead,0)@np.linalg.inv(parts[lead][1])
            sweep([lead],fixed,[(g.shift(-dx,shift,0)@straight,dx) for dx in range(start,0,-2)])
            for i in delta:
                transform=around(i,0)@np.linalg.inv(parts[i][1])
                sweep([i],fixed,[(g.shift(0,y,0)@transform,y) for y in range(shift,0,-2)])
                if not np.allclose(around(i,180),parts[i][1],atol=.002):
                    raise ValueError(('Tread phase',i))
            roll(parts,fixed)
        elif key=='right-wrap':
            # Both groups are laid out flat before threading.
            from fitting import around
            for dx in np.arange(1.5,104,3):
                a=(parts[383][0],g.shift(dx,0,0)@around(383,0))
                b=(parts[382][0],around(382,0))
                hit=g.shared(a,b)
                if hit and hit[0]>=350 and dx>8:
                    raise ValueError(('End clip',dx,hit))
        else:
            if key in ('panel-18','panel-17'):
                i,=delta
                side=1 if i==339 else -1
                sweep([i],fixed,[(g.shift(*(delta[i]+[side*x,0,0])),x) for x in range(140,0,-2)])
            for i,v in delta.items():
                if not v.any():
                    continue
                for j in all_ids:
                    if strips and (i-first)//width!=(j-first)//width:
                        continue
                    if number<=8 and (i-1)//4!=(j-1)//4:
                        continue
                    if i==j or (j in delta and j<i and delta[j].any()):
                        continue
                    move = v-delta.get(j,0)
                    size = np.linalg.norm(move)
                    if size==0:
                        continue
                    lo,hi = bounds[i]
                    a,b = bounds[j]
                    if np.any(np.minimum(hi+np.maximum(move,0),b)-np.maximum(lo+np.minimum(move,0),a)<3):
                        continue
                    spacing = 2 if key in ('hinges','panel-18','panel-17') else 3
                    for step in np.arange(spacing/2,size,spacing):
                        u = move*step/size
                        if np.any(np.minimum(hi+u,b)-np.maximum(lo+u,a)<3):
                            continue
                        contact(i,j,g.shift(*u),step)
        print('Insertion', number, key, flush=True)
        checked.add(key)
    print('Swept',len(checked),'actions. Hinge snap contacts',sorted(snaps))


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
    from manual import ruler_travel
    limit = ruler_travel(parts[73][1][0,3],parts[256][1][0,3])
    for dx in [*range(-360,46,6),contact,limit,45]:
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


def exposed(parts,frames):
    """Check front access to the loose cam at step 122, before motor coupling."""
    from open3d.t.geometry import RaycastingScene
    turn = next(f for f in frames if f.step['id']=='stop-seat')
    if set(turn.assembled)!=set(range(195,205)):
        raise ValueError('Check the loose cam before motor coupling')
    base = np.linalg.inv(parts[192][1])
    scene = RaycastingScene(nthreads=1)
    for i in turn.assembled:
        name,m = parts[i]
        mesh = placed(g._triangles(name+'.dat').reshape(-1,3),base@m).astype('float32')
        if i==200:
            # At -Z the flat rim of the round end is fully exposed.
            arm = RaycastingScene(nthreads=1)
            arm.add_triangles(mesh,np.arange(len(mesh),dtype='uint32').reshape(-1,3))
            continue
        scene.add_triangles(mesh,np.arange(len(mesh),dtype='uint32').reshape(-1,3))

    # A 6 mm radius probe approaches from the open side and follows
    # the face of the rim through a half-turn on the loose axle.
    radius, reach = 15., 28.5
    a = np.radians(np.arange(181))
    path = np.column_stack([reach*np.sin(a),-reach*np.cos(a),np.full(len(a),-100-radius)])
    gap = float(arm.compute_distance(path[:1].astype('float32'),nthreads=1).numpy()[0])
    if abs(gap-radius)>.05:
        raise ValueError(('Missed cam face',gap))
    approach = np.vstack([path-[0,0,dz] for dz in range(0,51)])
    margin = scene.compute_distance(approach.astype('float32'),nthreads=1).numpy().min()-radius
    if margin<=0:
        raise ValueError(('Obstruction at exposed cam',margin))
    print(f'Loose cam: 6 mm radius probe clear through 180°, minimum gap to neighbours {margin*.4:.2f} mm')


def presentation(parts):
    """Yellow sample centred on the entrance. Do not let it slide in the hand check."""
    base = np.linalg.inv(parts[192][1])
    walls = [(i,(name,base@m)) for i,(name,m) in parts.items() if 276<=i<=344]
    bounds = [(i,np.array(g.bounds(*part)),part) for i,part in walls]
    for i in range(25,29):
        name,m = parts[i]
        for y in range(215,57,-1):
            sample=(name,g.shift(120,y-101,170-200)@m)
            lo,hi=g.bounds(*sample)
            for j,(a,b),wall in bounds:
                if min(np.minimum(hi,b)-np.maximum(lo,a))<1:
                    continue
                hit=g.shared(sample,wall)
                if hit and hit[0]>25:
                    raise ValueError(('Sample at entrance',i,j,y,hit))
    print('Centred sample clears the upper entrance from 215 to 58 LDU')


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


def trial(parts):
    """The empty direction test, including both wrong directions, before anything can touch."""
    from open3d.t.geometry import RaycastingScene
    import trials
    placed3 = {i:(p,None,m) for i,(p,m) in parts.items()}
    base = np.linalg.inv(parts[192][1])
    local = {i:(p,base@m) for i,(p,m) in parts.items() if 192<=i<=344}
    turning = {193,194,199,200,201}

    def blocked(angle):
        q = g.rotation(angle,'z',[0,0,0])
        for i in (200,201):
            for j in set(local)-turning:
                hit = g.shared((local[i][0],q@local[i][1]),local[j])
                if hit and hit[0]>5:
                    return j
    for angle in range(-trials.GATE,trials.GATE+1):
        if blocked(angle):
            raise ValueError(('Arm in the direction test',angle,blocked(angle)))
    stop = next(a for a in range(trials.GATE,91) if blocked(-a))
    if stop-trials.GATE<5 or any(blocked(a) for a in range(0,91,5)):
        raise ValueError(('Reverse margin',stop))
    # A wrong sign on D moves one link towards the switch, far short of contact.
    mm = trials.START-trials.LINK
    if trials.BELT*120/360!=trials.LINK or mm<50 or trials.START+trials.LINK>150:
        raise ValueError('Check the starting position')
    dx = [trials.carriage(placed3,trials.START+s*trials.LINK) for s in (-1,1)]
    if min(dx)<-360 or max(dx)>0:
        raise ValueError(('Outside the sampled hopper stroke',dx))
    # From behind and slightly above, the round end stays in view over the EV3.
    eye = np.array([0,-.36,-1])/np.linalg.norm([0,-.36,-1])
    seen = []
    for angle in (0,trials.GATE):
        world = RaycastingScene(nthreads=1)
        shift = g.shift(trials.carriage(placed3,trials.START),0,0)
        for i,(p,m) in parts.items():
            if i<33:
                continue
            if 192<=i<=344 and i not in trials.BELT_LINKS:
                m = shift@(trials.cam(placed3,angle)@m if i in turning else m)
            v = placed(g._triangles(p+'.dat').reshape(-1,3),m).astype('float32')
            k = world.add_triangles(v,np.arange(len(v),dtype='uint32').reshape(-1,3))
            if i==200:
                arm = k
        a = np.linspace(0,2*np.pi,24,endpoint=False)
        ring = np.column_stack([7.5*np.cos(a),-20+7.5*np.sin(a),np.full(24,-100.),np.ones(24)])
        points = (shift@trials.cam(placed3,angle)@parts[192][1]@ring.T).T[:,:3]
        rays = np.column_stack([points+eye*3000,np.tile(-eye,(24,1))]).astype('float32')
        ids = world.cast_rays(rays,nthreads=1)['geometry_ids'].numpy()
        seen.append(float((ids==arm).mean()))
    if min(seen)<.6:
        raise ValueError(('Round end hidden from behind',seen))
    print(f'Direction test: {mm} mm left before the switch after a wrong D sign, arm clear for '
          f'{stop-1}° the wrong way, {min(seen):.0%} of the round end in view from behind')


def cables(parts,plan):
    """Sample route lengths and clearance against the fixed and moving meshes."""
    from open3d.core import Tensor
    from open3d.t.geometry import RaycastingScene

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
    from wiring import centreline, route
    from scipy.spatial import cKDTree

    def closest(world,ids,line,radii,ports=()):
        res = world.compute_closest_points(line.astype('float32'),nthreads=1)
        d = np.linalg.norm(line-res['points'].numpy(),axis=1)
        near = set(np.asarray(ids)[res['geometry_ids'].numpy()][d<radii])
        if near-set(ports):
            raise ValueError(('Cable',key,near-set(ports),line[np.argmin(d-radii)]))

    from wiring import AXIS, DOWN, SIDE, plug

    def clearance(world, line, radii, shifts):
        # Rotating the fully supported frame and the two leads together
        # preserves every gap. Test the installation before the rigid turn.
        margin = np.inf
        for v in shifts:
            d = world.compute_distance((line+v).astype('float32'),nthreads=1).numpy()
            margin = min(margin,min(d-radii))
        if margin < 0:
            raise ValueError(('Check plug and exposed wire',margin))
        return .4*margin

    def entry():
        world = scene(range(33,45))
        delta = np.array(next(s for s in plan['steps'] if s['id']=='tilt')['pull'][0][1])
        if not np.allclose(delta, -125*AXIS):
            raise ValueError('Follow the input 3 lead into the frame')
        steps = np.linspace(delta,[0,0,0],126)
        envelope = []
        for a,(w,h,l) in plug(plan['routes']['one']):
            # Sample the exposed shell and offset latch at most 1 LDU apart.
            for z in range(int(l)+1):
                for x in range(int(w)+1):
                    for y in range(int(h)+1):
                        if x in (0,w) or y in (0,h) or z in (0,l):
                            envelope.append(a + z*AXIS + (x-w/2)*SIDE + (y-h/2)*DOWN)
        shell = clearance(world,np.array(envelope),0,steps)
        line = centreline(route(plan['routes']['one']))
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        if np.max(np.linalg.norm(np.cross(line[arc<=13]-line[0],AXIS),axis=1))>.1:
            raise ValueError('Bent input plug')
        bend = clearance(world,line[arc>=13],3.6,steps)
        thru = centreline(route(plan['routes']['three']))
        free = clearance(world,thru,8,steps)
        # Turn the loose lead around the frame edge towards the colour
        # sensor. The unseen tail is supported by hand outside the frame.
        path = centreline(route(plan['routes']['colour']))
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        path, arc = path[arc<=157], arc[arc<=157]
        first = path[0]+arc[:,None]*AXIS
        turn = np.vstack([first+q*(path-first) for q in np.linspace(0,1,33)])
        clearance(world,turn,np.tile(np.where(arc<24,8.,3.6),33),[[0,0,0]])
        print(f'Input 1 shell and latch {shell:.2f} mm, bend {bend:.2f} mm, input 3 {free:.2f} mm clear')

    entry()
    static = []
    from manual import ruler_travel
    limit = ruler_travel(parts[73][1][0,3],parts[256][1][0,3])
    travel = [*range(-360,46,9),30,39.4065,limit]
    for key,nominal in [('touch',350),('colour',250),('drive',500),('feeder',350)]:
        minimum = float('inf')
        for dx in (travel if key=='feeder' else [0]):
            dy = 0
            if dx>37:
                radius = 15/np.sin(np.pi/10)
                dy = -np.sqrt(radius**2-(parts[234][1][0,3]+dx-300)**2)-parts[234][1][1,3]
            line = centreline(route(plan['routes'][key],dx,dy))
            arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
            length = arc[-1]*.4
            plug = 13 if key=='touch' else 24
            radii = np.where((arc<plug)|(arc>arc[-1]-plug),8.,3.6)
            port = {'touch':121,'colour':63,'drive':117,'feeder':192}[key]
            closest(frame,fixed,line,radii,[45,port])
            offsets = travel if key!='feeder' else [dx]
            shifted = np.vstack([line-[off,dy,0] for off in offsets])
            closest(tray,moving,shifted,np.tile(radii,len(offsets)),[port])
            for other,samples,gauge in static:
                gap,i=cKDTree(samples).query(line)
                if np.min(gap-radii-gauge[i])<0:
                    raise ValueError(('Leads meet',other,key,dx))
            v=np.diff(line,axis=0)
            u,w=v[1:],v[:-1]
            norm=lambda a:np.linalg.norm(a,axis=1)
            r=norm(u)*norm(w)*norm(u+w)/np.maximum(2*norm(np.cross(u,w)),1e-12)
            minimum=min(minimum,min(r))
            # The input 1 corner is constrained by the white frame.
            # Check the rest separately from this short outlet bend.
            if minimum < (10 if key=='touch' else 30) or (
                    key=='touch' and min(r[arc[1:-1]>40])<20):
                raise ValueError(('Tight bend',key,dx,minimum))
            if key=='feeder':
                if abs(350-length)>.15:
                    raise ValueError(('Length changed',dx,length))
            elif nominal-length<12:
                raise ValueError(('Cable reserve',key,length))
            else:
                static.append((key,line,radii))
        print(f'{key} cable {length:.1f} mm of {nominal} mm, minimum radius {minimum*.4:.1f} mm')
    print(f'Moving loop at {len(travel)} positions, minimum radius {minimum*.4:.1f} mm')


def roll(parts,fixed):
    """Sample one tooth on the straight return and all five around the drive wheel."""
    from fitting import around
    rotating = [74,75,76,78,79,80,143,144,145,147,148,149]
    for degrees in range(0,181,3):
        objects=[(k,parts[k][0],g.rotation(-degrees,'z',parts[k][1][:3,3])@parts[k][1]
                  if k in rotating else parts[k][1]) for k in fixed]
        lo,hi=np.stack([g.bounds(name,m) for _,name,m in objects],axis=1)
        # Straight motion repeats after a pitch. The last five links change angle.
        for i in range(363 if degrees<=36 or degrees==180 else 383,388):
            a=(parts[i][0],around(i,degrees))
            u,v=g.bounds(*a)
            for n in np.flatnonzero(np.all(np.minimum(v,hi)-np.maximum(u,lo)>=3,axis=1)):
                j,name,m=objects[n]
                hit=g.shared(a,(name,m))
                if hit and hit[0]>=350:
                    raise ValueError(('Roll',degrees,i,j,hit))
    print('Threaded 25 treads from the free end and rolled five pitches at 3° intervals')


def guards(parts,frames):
    """Swing each short guard inward from its own side around the 87082 pin."""
    for panel,pivot,side in [(338,335,-1),(343,340,1)]:
        frame=next(f for f in frames if panel in f.step.get('join',[]))
        fixed=[k for k in frame.assembled if k!=panel]
        lo,hi=np.stack([g.bounds(*parts[k]) for k in fixed],axis=1)
        axis=parts[pivot][1]
        for degrees in range(30,-1,-3):
            turn=axis@g.rotation(side*degrees,'x',[0,0,0])@np.linalg.inv(axis)
            item=parts[panel][0],turn@parts[panel][1]
            a,b=g.bounds(*item)
            for n in np.flatnonzero(np.all(np.minimum(b,hi)-np.maximum(lo,a)>=3,axis=1)):
                j=fixed[n]
                hit=g.shared(item,parts[j])
                if hit and hit[0]>=80:
                    raise ValueError(('Guard',panel,degrees,j,hit))
    print('Swivel panels clear from 30° out to upright')
