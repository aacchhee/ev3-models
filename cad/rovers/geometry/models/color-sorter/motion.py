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


def batteries(parts, plan):
    """Take the EV3 out for an AA change, the way it also goes back in, with its leads."""
    from itertools import combinations
    from scipy.spatial import cKDTree
    from flat_cable import surface
    import batteries as change
    import wiring

    def mesh(i, move=np.eye(4)):
        return placed(g._triangles(parts[i][0]+'.dat').reshape(-1,3),move@parts[i][1])

    rest = [i for i in parts if i>32 and i not in change.UNIT]
    solid = scene(*map(mesh,rest))
    aside = [np.array([x,0,0]) for x in np.arange(1.5,change.ASIDE+1,3)]
    out = [np.array([x,0,0])-wiring.AXIS*v for x in (change.PINS,change.ASIDE) for v in np.arange(3,change.OUT+1,3)]

    # Off the pins, then straight out. The same poses in reverse order are the way in.
    limits = {n:g.bounds(*parts[n]) for n in rest}
    for i in change.UNIT:
        lo,hi = g.bounds(*parts[i])
        for v in aside+out:
            for n in rest:
                a,b = limits[n]
                if np.any(np.minimum(hi+v,b)-np.maximum(lo+v,a)<3):
                    continue
                hit = g.shared((parts[i][0],g.shift(*v)@parts[i][1]),parts[n])
                if hit and hit[0]>=350:
                    raise ValueError(('EV3 blocked',i,n,v.round(1).tolist(),hit))
    shell = sample(g._triangles(wiring.PLUG).reshape(-1,3,3),4)
    plugs = np.vstack([placed(shell,wiring.seated(45,port)) for port in wiring.PORTS])
    seated = gap(scene(*(mesh(i) for i in rest if i<64)),plugs,[np.zeros(3),*aside,*out[::2]])

    # The chute rolls along X. Seen that way the EV3 never reaches it, so it may stand anywhere.
    y,z = (v.ravel() for v in np.meshgrid(np.arange(-420,111,2),np.arange(-640,161,2)))

    def outlines(ids):
        rays = np.column_stack([np.full(len(y),-2000),y,z,np.ones(len(y)),0*y,0*y]).astype('float32')
        seen = np.isfinite(scene(*map(mesh,ids)).cast_rays(rays,nthreads=1)['t_hit'].numpy())
        return np.column_stack([y,z])[seen]
    tray = cKDTree(outlines([i for i in range(192,345) if not 233<=i<240]))
    unit = outlines(change.UNIT)
    chute = .4*min(tray.query(unit+v[1:])[0].min() for v in [np.zeros(3),*out[:len(out)//2]])
    if seated<=0 or chute<3:
        raise ValueError(('No room for the EV3',seated,chute))
    print(f'EV3 out for the batteries: free after {change.PINS*.4:.1f} mm sideways, plugs {seated:.2f} mm, '
          f'chute {chute:.1f} mm clear')

    slack,nearest,apart = [],[],[]
    for place,move in change.places().items():
        world = scene(*map(mesh,rest),*(mesh(i,move) for i in change.UNIT))
        leads = {k:lead for k,(lead,_) in change.leads(plan,place).items()}
        for key,lead in leads.items():
            spare = plan['routes'][key]['stock']*10-lead.millimetres
            flat,edge = (.4*r.min() for r in lead.bends())
            clear = gap(world,free(lead))
            low = lead.rings[:,:,1].max()
            if not -.15<spare<12 or flat<3.5 or edge<8 or clear<1 or crosses(world,lead.rings[4:-4]) or low>change.TABLE:
                raise ValueError(('Lead',place,key,spare,flat,edge,clear,low))
            slack.append(spare)
            nearest.append(clear)
        apart += [gap(scene(surface(a.rings)),outline(b.rings)) for a,b in combinations(leads.values(),2)]
    if min(apart)<4:
        raise ValueError(('Leads meet',apart))
    print(f'Leads in {len(change.places())} poses of the EV3: {min(nearest):.1f} mm from the parts, '
          f'{min(apart):.1f} mm from each other')

    cords = scene(*(surface(lead.rings) for lead,_ in change.leads(plan,'table').values()))
    # On its screen the EV3 rests on the table, clear of the robot, and nothing hangs over the lid.
    move = change.places()['table']
    unit = {i:(parts[i][0],move@parts[i][1]) for i in change.UNIT}
    low = max(g.bounds(*part)[1][1] for part in unit.values())
    room = gap(solid,np.vstack([sample(mesh(i,move).reshape(-1,3,3),12) for i in change.UNIT]))
    if abs(low-change.TABLE)>1 or room<5:
        raise ValueError(('EV3 on the table',low,room))
    brick = unit[45][1]
    for part,depth in (('99143',90),('95656',90)):
        box = placed(sample(g._triangles(part+'.dat').reshape(-1,3,3),12),brick@g.shift(0,depth,0))
        if gap(cords,box,[-v*np.eye(3)[1] for v in range(0,change.LID+1,10)])<3:
            raise ValueError(('A lead in the way of the battery',part))
        for up in range(3,change.LID+1,3):
            lifted = part,brick@g.shift(0,depth+up,0)
            for i in change.UNIT[1:]:
                hit = g.shared(lifted,unit[i])
                if hit and hit[0]>=350:
                    raise ValueError(('Battery lid blocked',part,i,up,hit))
    print(f'Battery lid free on the table, EV3 {room:.0f} mm from the robot')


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
        # At full lift the cam end (200) reaches y=29 and the follower (316)
        # starts at y=11 in the motor frame. Their 9 LDU radii leave 2 LDU of play.
        height = max(0,-20*np.cos(np.radians(angle))-2)
        carrier = g.shift(0,height,0)
        cam = g.rotation(angle,'z',[0,0,0])
        scene = {i:(p,cam@m if i in moving else carrier@m if i in slide else m)
                 for i,(p,m) in local.items()}
        for i in {200}|slide:
            for j in fixed|(slide if i==200 else set()):
                hit = g.shared(scene[i],scene[j])
                if hit and hit[0]>50:
                    raise ValueError(('Cam',angle,height,i,j,hit))
    print('Feeder sampled every 15 degrees with an 18 LDU follower rise')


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


def scene(*meshes):
    from open3d.t.geometry import RaycastingScene
    world = RaycastingScene(nthreads=1)
    for v in meshes:
        v = v.reshape(-1,3).astype('float32')
        world.add_triangles(v,np.arange(len(v),dtype='uint32').reshape(-1,3))
    return world


def gap(world,points,shifts=((0,0,0),)):
    """Smallest distance in mm while the points move through every shift."""
    points = np.asarray(points,float).reshape(-1,3)
    return .4*min(float(world.compute_distance((points+v).astype('float32'),nthreads=1).numpy().min())
                  for v in shifts)


def crosses(world,rings):
    """Distances have no sign. Also look for a surface between neighbouring sections."""
    rays = np.concatenate([rings[:-1],np.diff(rings,axis=0)],axis=2).reshape(-1,6)
    return bool((world.cast_rays(rays.astype('float32'),nthreads=1)['t_hit'].numpy()<1).any())


def outline(rings):
    """Close each section with points across its two flat faces."""
    t = np.linspace(0,1,6)[1:-1,None]
    return np.concatenate([rings,*(rings[:,i,None]*(1-t)+rings[:,j,None]*t for i,j in ((8,9),(17,0)))],axis=1)


def free(lead):
    # The first and last 8 LDU stay in the moulded housings.
    return outline(lead.rings)[4:-4]


def sample(mesh,spacing):
    out = []
    for a,b,c in mesh:
        n = max(1,int(np.ceil(max(np.linalg.norm(b-a),np.linalg.norm(c-a),np.linalg.norm(c-b))/spacing)))
        out.extend(a+(b-a)*i/n+(c-a)*j/n for i in range(n+1) for j in range(n+1-i))
    return np.unique(np.round(out,1),axis=0)


def cables(parts,plan,frames):
    """Check the flat leads at their real length against the parts, the plugs and each other."""
    from itertools import combinations
    from open3d.core import Tensor
    from flat_cable import surface
    from manual import ruler_travel
    from insets import PLUGGED
    import wiring
    from wiring import AXIS, Lead

    def solids(ids):
        return scene(*(placed(g._triangles(parts[i][0]+'.dat').reshape(-1,3),parts[i][1]) for i in ids))

    shell = sample(g._triangles(wiring.PLUG).reshape(-1,3,3),2)
    latch,body = shell[shell[:,1]>9],shell[shell[:,1]<=9]

    def housing(pose,points=shell):
        return placed(points,pose)

    def path(end,length):
        return np.linspace([0,0,0],np.asarray(end,float)*length,int(abs(length))+1)

    fixed = [*range(33,192),*range(233,240),*range(345,388)]
    moving = [i for i in range(192,345) if i not in fixed]
    frame,tray = solids(fixed),solids(moving)
    routes = plan['routes']
    leads = {key:Lead(spec) for key,spec in routes.items()}
    steps = {f.step['id']:f for f in frames}
    table = max(placed(g._triangles(parts[i][0]+'.dat').reshape(-1,3),parts[i][1])[:,1].max() for i in fixed)

    # Incident rays stop at the top of the sensor where the colour is read.
    ray = Tensor(np.array([[-120,-200,-286,0,1,0]],dtype='float32'))
    first = frame.cast_rays(ray,nthreads=1)
    seen = scene(*(surface(lead.rings) for lead in leads.values())).cast_rays(ray,nthreads=1)
    if fixed[int(first['geometry_ids'].numpy()[0])]!=63 or seen['t_hit'].numpy()[0]<first['t_hit'].numpy()[0]:
        raise ValueError('Blocked sensor lens')

    def shape(key,lead):
        """Length from nose to nose, and the bends over the faces and across the width."""
        stock = routes[key]['stock']*10
        flat,edge = (.4*r.min() for r in lead.bends())
        spare = stock-lead.millimetres
        if not (abs(spare)<.15 if key=='feeder' else 0<spare<12) or flat<3.5 or edge<8:
            raise ValueError(('Length or bend',key,lead.millimetres,flat,edge))
        return flat,edge

    around = {'one-free':solids([45,46,47]),'three-free':solids([45,46,47]),'one':solids(range(33,64))}
    for key,lead in leads.items():
        flat,edge = shape(key,lead)
        if key in ('three','feeder'):
            continue
        world = around.get(key,frame)
        clear = gap(world,free(lead))
        if clear<=0 or crosses(world,lead.rings[4:-4]):
            raise ValueError(('Lead meets a part',key,clear))
        if not key.endswith('-free') and lead.rings[:,:,1].max()>table:
            raise ValueError(('Lead below the table',key))
        print(f'{key}: {lead.millimetres:.1f} of {routes[key]["stock"]*10} mm, bends {flat:.1f} mm flat and '
              f'{edge:.1f} mm on edge, {clear:.2f} mm clear')

    # Slide every plug 24 mm along its socket past the parts of that step.
    for name,ends in PLUGGED.items():
        key = 'touch' if name=='touch-wire' else steps[name].step['routes'][-1]
        if name in plan['leadTrays'] and plan['leadTrays'][name][0]!=routes[key]['stock']:
            raise ValueError(('Wrong lead in the tray',name))
        for end in ends:
            host = routes[key]['device'] if end else wiring.BRICK
            pose = leads[key].plugs[end]
            near = [i for i in steps[name].assembled if i>32 and i!=host]
            others = [leads[k] for k in steps[name].step['routes'] if k!=key and k!=key+'-free']
            world = scene(*(placed(g._triangles(parts[i][0]+'.dat').reshape(-1,3),parts[i][1]) for i in near),
                          *(surface(lead.rings) for lead in others))
            slide = gap(world,housing(pose),path(pose[:3,2],60))
            finger = gap(world,housing(pose,latch))
            if slide<=0 or finger<3:
                raise ValueError(('No room for the plug',name,slide,finger))
            print(f'{name}, part {host}: plug passes with {slide:.1f} mm, {finger:.1f} mm beside the latch')

    # The free plug of lead 3 goes first. The EV3 then follows along the same axis.
    entry = solids(range(33,45))
    delta = np.array(steps['tilt'].pull[0][1],float)
    if not np.allclose(delta,-125*AXIS):
        raise ValueError('Follow the input 3 lead into the frame')
    straight = wiring.threading(routes['three'])
    # Follow the free plug from above the frame until its cable lies in the opening.
    exit_ = straight.centres[-1]
    thread = gap(entry,housing(straight.plugs[1]),
                 [AXIS*v for v in np.arange(-190-exit_[2],-80-exit_[2])/AXIS[2]])
    slack = gap(entry,free(straight),path(delta/125,125))
    seat,catch = (gap(entry,np.vstack([housing(leads[k].plugs[0],points) for k in ('one','three')]),
                      path(delta/125,125)) for points in (body,latch))
    bend = gap(entry,free(leads['one']),path(delta/125,125))
    hung = leads['three'].moved(delta)
    rest = gap(entry,free(hung))
    if min(thread,slack,seat,catch,bend,rest)<=0 or crosses(entry,hung.rings) or hung.rings[:,:,1].max()>table:
        raise ValueError(('EV3 does not pass the frame',thread,slack,seat,catch,bend,rest))
    print(f'Into the frame: free plug 3 {thread:.2f} mm, housings of 1 and 3 {seat:.2f} mm, their latches '
          f'{catch:.2f} mm, first bend of 1 {bend:.2f} mm clear')
    # Turn lead 3 round the edge of the frame towards the colour sensor. Its far end is held by hand.
    start,stop = (outline(lead.rings)[4:78] for lead in (straight,leads['colour']))
    turn = gap(solids([i for i in steps['colour-wire'].assembled if 32<i!=45]),np.linspace(start,stop,33))
    if turn<=0:
        raise ValueError(('Lead 3 catches the frame',turn))

    # Later parts arrive past the leads that are already in place.
    order = {f.step['id']:n for n,f in enumerate(frames)}
    present = [('one','tilt','touch-wire'),('colour','colour-wire',None),('touch','touch-wire',None),
               ('drive','drive-wire',None)]
    nearest = np.inf,''
    for n,f in enumerate(frames):
        for ids,v in f.pull:
            here = [k for k,a,b in present if order[a]<n and (b is None or n<order[b])]
            ids = [i for i in ids if i>32]
            rest = [i for i in f.assembled if i>32 and i not in ids]
            if not here or not ids or not np.any(v) or not (45 in ids or 45 in rest):
                continue
            size = np.linalg.norm(v)
            sign,world = (1,solids(rest)) if 45 in ids else (-1,solids(ids))
            for k in here:
                clear = gap(world,free(leads[k])[::2],sign*path(np.array(v,float)/size,size)[::2])
                nearest = min(nearest,(clear,f'{f.step["id"]} past {k}'))
    if nearest[0]<=0:
        raise ValueError(('A part meets a lead on its way',nearest))
    print(f'Parts arriving later stay {nearest[0]:.2f} mm from the leads, closest {nearest[1]}')

    limit = ruler_travel(parts[73][1][0,3],parts[256][1][0,3])
    travel = [*range(-360,46,9),30,39.4065,limit]

    def climb(dx):
        if dx<=37:
            return 0
        radius = 15/np.sin(np.pi/10)
        return -np.sqrt(radius**2-(parts[234][1][0,3]+dx-300)**2)-parts[234][1][1,3]

    static = {k:leads[k] for k in ('touch','colour','drive')}
    for a,b in combinations(static,2):
        near = gap(scene(surface(static[a].rings)),outline(static[b].rings))
        if near<4:
            raise ValueError(('Leads meet',a,b,near))
    for key,lead in static.items():
        near = gap(tray,free(lead),[[-dx,-climb(dx),0] for dx in travel])
        if near<4:
            raise ValueError(('The feeder meets a lead',key,near))
    fences = scene(*(surface(lead.rings) for lead in static.values()))
    worst = np.full(6,np.inf)
    former = None
    for dx in sorted(travel):
        dy = climb(dx)
        lead = Lead(routes['feeder'],dx,dy)
        points = free(lead)
        flat,edge = shape('feeder',lead)
        if crosses(frame,lead.rings[4:-4]) or crosses(tray,lead.rings[4:-4]-[dx,dy,0]):
            raise ValueError(('Moving loop passes through a part',dx))
        # The ends rest in their sockets. Report the loop beyond them on its own.
        worst = np.minimum(worst,[flat,edge,gap(frame,points),gap(tray,points,[[-dx,-dy,0]]),
                                  gap(fences,points),min(gap(frame,points[8:-8]),gap(tray,points[8:-8],[[-dx,-dy,0]]))])
        # The whole ribbon follows the feeder smoothly, without a sudden turn.
        stations = lead.rings[np.linspace(0,len(lead.rings)-1,101).astype(int)]
        if former is not None and np.linalg.norm(stations-former,axis=-1).max()>12:
            raise ValueError(('The loop jumps',dx))
        former = stations
    if worst[2:].min()<=0:
        raise ValueError(('Moving loop',worst))
    print(f'Moving loop at {len(travel)} positions: bends {worst[0]:.1f} mm flat and {worst[1]:.1f} mm on edge, '
          f'{worst[2:4].min():.2f} mm clear at the plugs, {worst[5]:.1f} mm beyond them, '
          f'{worst[4]:.1f} mm from other leads')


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
