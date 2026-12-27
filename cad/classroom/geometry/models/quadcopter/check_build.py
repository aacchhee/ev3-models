"""Check the stationary display, both plans, trays, supports and combined stock."""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT/'cad'), str(ROOT/'tools/routine-check')]
import count_guide
import pull
import step_plan
from build import row
from aids import TOOLS, CROWN


def require(test, message):
    if not test:
        raise ValueError(message)


def inspect(folder, library, n):
    plan, parts, frames = step_plan.load(folder)
    keys = list(parts)
    rows = [row(line) for line in parts.values()]
    require(len(rows) == n, 'Unexpected assembly size')
    book = json.loads((folder/'reader.json').read_text())
    written = (folder/'model.ldr').read_text().split('0 STEP')
    require(len(written) == len(frames) == len(book['steps']), 'Step count changed')
    for source, frame, item in zip(written,frames,book['steps'],strict=True):
        placements = list(step_plan.part_rows(source.splitlines()))
        name = frame.step['id']
        require([i for i,_ in placements] == frame.step['refs'], name+' changed LDraw order')
        box = Counter(f"{line.split()[-1][:-4]}-{line.split()[1]}" for _,line in placements)
        require(box == item['parts'], name+' mismatched tray')
        require(all((folder/p).is_file() for p in item['pictures']), name+' missing picture')
        ids = frame.before+[i for group,_ in frame.pull for i in group]
        moves = [([ids.index(i) for i in group],vector) for group,vector in frame.pull]
        pull.pull(library, [row(parts[i]) for i in ids], moves, ids)
    totals = Counter(count_guide.norm(r[0]) for r in rows)
    mates = Counter((keys[i],keys[j]) for i,j,*_ in pull.joints(library,rows))
    meshes = {}
    for key,(part,_,pos,mat) in zip(keys,rows):
        m = np.reshape(mat,(3,3))
        require(np.isclose(np.linalg.det(m),1),f'Invalid rotation of part {key}')
        meshes[key] = library.triangles(part+'.dat').reshape(-1,3)@m.T+pos
    print(folder.name, len(frames), 'steps,', sum(totals.values()), 'parts')
    return totals,dict(zip(keys,rows)),meshes,mates


def clear_path(wheel, fixed, offset):
    """Separate each translating triangle's swept prism from the fixed mesh."""
    faces = fixed.reshape(-1,3,3)
    low, high = faces.min(1), faces.max(1)
    for moving in wheel.reshape(-1,3,3):
        bottom = moving.min(0) + np.minimum(offset,0)
        top = moving.max(0) + np.maximum(offset,0)
        inside = np.all((low <= top) & (high >= bottom),axis=1)
        if not inside.any():
            continue
        # The two normal directions, three side walls and pairs of edges
        # supply all separating axes for the triangular prism and triangle.
        a = np.roll(moving,1,axis=0)-moving
        remaining = faces[inside]
        for normal in [np.cross(a[0],a[1]), *np.cross(a,offset)]:
            lo,hi = (moving@normal).min(),(moving@normal).max()
            travel = offset@normal
            values = remaining@normal
            remaining = remaining[(values.max(1) >= lo+min(0,travel)-1e-7) &
                                  (values.min(1) <= hi+max(0,travel)+1e-7)]
            if not len(remaining):
                break
        if not len(remaining):
            continue
        b = np.roll(remaining,1,axis=1)-remaining
        axes = np.concatenate([np.cross(b[:,0],b[:,1])[:,None],
                               *(np.cross(edge,b) for edge in [*a,offset])],axis=1)
        axes = axes.transpose(0,2,1)
        span = moving@axes
        end = offset@axes
        target = remaining@axes
        apart = ((target.max(1) < span.min(1)+np.minimum(0,end)-1e-7) |
                 (target.min(1) > span.max(1)+np.maximum(0,end)+1e-7))
        if not apart.any(1).all():
            return False
    return True


def box_contact(mesh, low, high):
    """Triangle vs axis-aligned tool. Include face contact for the seating tests."""
    triangles = mesh.reshape(-1,3,3)
    faces = triangles[((triangles.max(1)>=low) & (triangles.min(1)<=high)).all(1)]
    if not len(faces):
        return False
    edges = np.roll(faces,1,axis=1)-faces
    axes = np.concatenate([np.cross(edges[:,0],edges[:,1])[:,None],
                           *(np.cross(e,edges) for e in np.eye(3))],axis=1).transpose(0,2,1)
    vertices = np.array(list(product(*zip(low,high))))
    a, b = faces@axes, vertices@axes
    apart = (a.max(1)<b.min(1)-1e-7) | (a.min(1)>b.max(1)+1e-7)
    return bool((~apart.any(1)).any())


def check_aids(a, rows, i):
    """Return each arm to the same local frame to check contact and removal."""
    rotation = np.linalg.matrix_power([[0,0,1],[0,1,0],[-1,0,0]],i//30)
    local = {k:a[k+i]@rotation for k in range(40,70)}
    eps = .001  # LDraw mesh rounding, not a manufactured clearance.
    expected = {'shim':[63,64,65], 'brace':[64], 'jaw-a':[64], 'jaw-b':[64], 'pad':[40]}
    for tool, (_,start,end) in TOOLS.items():
        low, high = np.array(start), np.array(end)
        for host in expected[tool]:
            require(box_contact(local[host], low-eps, high+eps), f'{tool} misses {host+i}')
        # The handle travels along -Z. The envelope also includes the inward
        # path of the strip as the upright slides along X.
        if tool != 'pad':
            low[2] -= 125
        for key,mesh in local.items():
            end = high.copy()
            if tool == 'shim' and key < 63:
                end[0] += 108
            require(not box_contact(mesh,low+eps,end-eps), f'{tool} inside {key+i}')
        if tool in ('brace','jaw-a','jaw-b'):
            # The 3L axle, upright and upper gear approach along +X in
            # the exploded view. Neither the brace nor a jaw may block them.
            for key in (63,65,68):
                require(not box_contact(local[key],low-[108,0,0]+eps,high-eps),
                        f'{tool} obstructs closure at {key+i}')
        if tool in ('brace','shim'):
            for key in (66,67):
                require(not box_contact(local[key],low-[71,0,0]+eps,high-eps),
                        f'{tool} obstructs gear seating at {key+i}')
        if tool == 'pad':
            # Check the two bearing surfaces separately.
            for zlow,zhigh in ((-335,-300),(-270,-210)):
                start = np.maximum(low, [low[0],low[1],zlow])
                stop = np.minimum(high, [high[0],high[1],zhigh])
                require(box_contact(local[40],start-eps,stop+eps), 'Support misses motor case')
        if tool.startswith('jaw'):
            # A diagonal lift sweeps the tweezer tip from the open side.
            corners = np.array(list(product(*zip(low+eps,high-eps))))
            faces = [[0,1,3],[0,3,2],[4,5,7],[4,7,6],[0,4,6],[0,6,2],
                     [1,5,7],[1,7,3],[0,1,5],[0,5,4],[2,3,7],[2,7,6]]
            for key in range(40,63):
                require(clear_path(corners[faces], local[key], np.array([64,32,0])),
                        f'{tool} blocked by {key+i} during lift')
    require(np.isclose(TOOLS['shim'][2][0]-TOOLS['shim'][1][0],3.75),'Gauge thickness')
    require(np.isclose(local[63][:,1].min(),CROWN,atol=eps),'Check the X shaft')
    require(np.isclose(local[64][:,0].max()-local[63][:,0].min(),15.75),'Short shaft depth')
    # Seated axle cross, knob pair, idler, and both gears in the arm's face-on view.
    for key,angle in ((51,0),(63,45),(64,45),(66,22.5),(67,22.5),(68,45),(69,0)):
        basis = rotation.T @ np.reshape(rows[key+i][3],(3,3))
        column = basis[:,2] if key in (51,63,66) else basis[:,0]
        got = np.degrees(np.arctan2(column[1],column[2]))
        require(abs((got-angle+45)%90-45)<.001, f'Cross angle of {key+i} is {got}')
    for gear,other,travel in [(67,68,71),(69,67,160)]:
        require(clear_path(local[gear],local[other],np.array([travel,0,0])),
                f'Blocked spur gear {gear+i} on axial approach')


def check(archive):
    library = pull.Library(archive)
    air,rows,a,j = inspect(HERE,library,185)
    pad,buttons,c,b = inspect(HERE/'controller',library,52)
    require(not count_guide.short(air+pad,[('45544',2)]), 'Combined stock exceeded')
    require(not count_guide.short(pad,[('45544',1)]), 'Controller needs more than one set')
    require(air['95658']==4 and pad['99455']==1 and air['6629']==8, 'Motor or blade mismatch')
    require(air['10928']==8 and air['3649']==4 and air['32072']==8,'Gear inventory mismatch')
    print('Missing from one 45544 for airframe', count_guide.short(air,[('45544',1)]))
    for i in (19,20,22,23):
        require(sum(n for (male,_),n in j.items() if male==i)==3, f'Loose corner {i}')
    for pair in [(9,19),(11,22),(19,8),(22,8),(13,17),(14,17),(15,17),(16,17)]:
        require(j[pair]==1, f'Incomplete left rail closure {pair}')
    require(j[182,105]==j[184,105]==2,'Gyro bracket needs all four pegs')
    for i in (12,13):
        require(b[i,11]==2 and b[i,5 if i==12 else 17]==2, f'Loose controller corner {i}')
    for pair in [(52,1),(52,20),(52,21),(23,21),(22,1),(22,20),(24,20),(24,25),
                 (26,25),(26,27),(29,28),(29,30),(29,1),(31,28),(31,32),(31,1),
                 (44,45),(44,43),(44,47),(49,46),(49,50),(49,51)]:
        require(b[pair], f'Unseated controller connection {pair}')
    require(b[23,20]==2 and b[44,28]==2,'Incomplete axle through fork or pivot')
    # The transverse eye of 87082 is open. Its own pin ends run along Y.
    centre = buttons[43][2]
    require(np.allclose(centre,buttons[44][2]), 'Pivot off centre')
    eye = np.linalg.norm((c[43]-centre)[:,1:],axis=1).min()
    axle = np.linalg.norm((c[44]-centre)[:,1:],axis=1).max()
    require(eye + .001 >= axle and b[44,43] == 1, 'Axle too large for the eye')
    print(f'Pivot eye / shaft radii {eye:.3f} / {axle:.3f} LDU')
    require(c[24][:,1].max() <= 11 and c[24][:,1].min() >= -30,'Crank hits hub floor')
    require(np.isclose(c[25][:,1].min()-c[27][:,1].max(),20),'Crank gap must be 1L')
    for key in (20,24,25,26,27):
        basis = np.reshape(buttons[key][3],(3,3))
        require(np.allclose(abs(basis).max(0),1),f'Controller cross of {key} must be square')
    require(all(np.allclose(np.subtract(buttons[k][2],buttons[20][2])[[0,2]],[0,z])
                for k,z in ((24,0),(25,20),(26,40),(27,60))),'Crank must point to A–D')
    require(c[1][:,0].min()-c[25][:,0].max()>=20,'Parked crank too near EV3')
    # +Y down. In the controller pose only the grip reaches the lowest plane.
    grip = c[11]
    bottom = grip[:,1].max()
    line = grip[np.isclose(grip[:,1],bottom),2]
    require(np.ptp(line)<.01 and all(t[:,1].max()<bottom for k,t in c.items() if k!=11),
            'Recheck hand support for changed grip')
    floor = a[17][:,1].max()
    clearance = floor-max(t[:,1].max() for k,t in a.items() if k!=17)
    require(clearance>0,'Airframe would not rest on its battery cover')
    print(f'Nominal floor clearance {clearance*.4:.2f} mm. Controller needs hand support.')
    _,_,frames = step_plan.load(HERE)
    sequence = [f.step['id'] for f in frames]
    require(sequence[49:57] == ['place-spacer','output','wheel-brace','close','idler',
                                'spur-gears','remove-brace','check-gap'], 'Gauge sequence changed')
    require(all(set(f.step['tags']['strips']) == {'brace','shim'} for f in frames[53:55]),
            'Both strips must stay in place until the small gears are seated')
    approach = next(f for f in frames if f.step['id']=='output')
    require(approach.pull==[[[64],[64,32,0]]], 'Recheck loose knob-wheel approach')
    shafts = []
    radii = []
    for number,wall in enumerate((18,2,21,25)):
        i=number*30
        check_aids(a,rows,i)
        for pin in (41+i,43+i):
            require(j[pin,wall] and j[pin,40+i], 'Motor misses its rail')
        for pin in (42+i,44+i):
            require(j[pin,45+i] and j[pin,40+i], 'Motor misses its frame')
        for shaft,holes in [(46,[40,48]),(47,[40,48]),(51,[40,52,65,69]),(55,[54,65]),
                            (58,[57,65]),(59,[54,57,60,61,62]),(63,[64,65,68]),(66,[65,67])]:
            require(all(j[shaft+i,h+i] for h in holes), f'Unsupported shaft {shaft+i}')
        p = lambda key: np.array(rows[key+i][2])
        drive,idler,out = p(69),p(67),p(68)
        for centre,teeth in [(drive,40),(out,8)]:
            # 1 mm gear module, 2.5 LDU/mm. Two external meshes preserve direction.
            require(np.isclose(np.linalg.norm(centre-idler),1.25*(teeth+8)),'Incorrect pitch')
        # In the closing view one knob on the vertical axle points towards
        # the other wheel, whose knobs straddle it at 45 degrees.
        upright = (p(65)-p(52))/80
        vertical = np.array([0,1,0])
        require(np.allclose(p(64)-p(60),16.25*upright+20*vertical),'Knob centres')
        require(np.allclose(p(63)-p(65),-20*vertical),'Centre the short axle')
        gap = (a[65+i]@upright).min()-(a[64+i]@upright).max()
        require(np.isclose(gap*.4,1.5),'Wheel to upright gap')
        travel = 64*upright+32*vertical
        require(clear_path(a[64+i],a[60+i],travel),f'Knob-wheel interference on arm {number+1}')
        knob = lambda n: np.reshape(rows[n+i][3],(3,3))[:,:2]
        require(np.isclose(np.max(abs(upright@knob(60))),1),'Knob must face open side')
        require(np.allclose(abs(vertical@knob(64)),2**-.5),'Diagonal knobs required')
        require(np.allclose((p(61)+p(62))[[0,2]],2*p(59)[[0,2]]),'Off-centre blades')
        require(np.allclose(np.array(rows[61+i][3])[::3],-np.array(rows[62+i][3])[::3]),'Blade direction')
        shafts.append(p(59)[[0,2]])
        blades = np.vstack([a[61+i],a[62+i]])
        radii.append(np.linalg.norm(blades[:,[0,2]]-shafts[-1],axis=1).max())
        require(blades[:,1].max() <= -110 and blades[:,1].min() >= -150,'Blade height')
    pitch = min(np.linalg.norm(x-y) for x,y in combinations(shafts,2))
    require(pitch > 2*max(radii), 'Rotor envelopes overlap')
    # Check every fixed mesh against each swept volume, apart from its intended axle.
    for k,t in a.items():
        if k in {i+n for i in (0,30,60,90) for n in (59,61,62)}:
            continue
        if t[:,1].min() >= -110.001 or t[:,1].max() <= -150:
            continue
        for shaft,radius in zip(shafts,radii):
            near = np.clip(shaft,t[:,[0,2]].min(0),t[:,[0,2]].max(0))
            require(np.linalg.norm(near-shaft)>radius, f'Obstacle {k} in blade envelope')
    print(f'Shaft spacing {pitch:.2f}, blade radius {max(radii):.2f}, '
          f'minimum tip gap {pitch-2*max(radii):.2f} LDU')
    print('Four sets of alignment, tool clearance and axial gear checks passed.')
    print('237 pieces covered by two 45544 sets. Unpowered geometry only.')


if __name__=='__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'ldraw/used-parts.zip')
