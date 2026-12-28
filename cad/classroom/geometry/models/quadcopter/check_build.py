"""Check the stationary display, both plans, trays, supports and combined stock."""
from collections import Counter
from itertools import combinations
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
from build import drawn, row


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
        ids, shown = drawn(parts,frame)
        moves = [([ids.index(i) for i in group],vector) for group,vector in frame.pull]
        pull.pull(library, shown, moves, ids)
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


def check_arm(a, rows, i):
    """Return one arm to the front pose and follow its loose parts into place."""
    rotation = np.linalg.matrix_power([[0,0,1],[0,1,0],[-1,0,0]],i//30)
    local = {k:a[k+i]@rotation for k in range(40,70)}
    out = np.array([-1.,0,0])
    # The rotor wheel goes in from the open side while the closing beam is off. It ends
    # flush against the lower guide, so start a hair below.
    for key in range(40,59):
        require(clear_path(local[60]+[0,.05,0],local[key],72*out),f'Rotor wheel blocked by {key+i}')
    # The closing beam arrives with both small gears and its knob wheel. Only the 6L axle
    # and the two blue pins enter its holes. Flush faces get the same hair of room.
    for part in (64,65,66,67,68):
        for key in range(40,63):
            if part == 65 and key in (51,55,58) or (part,key) == (64,60):
                continue
            require(clear_path(local[part]+.05*out,local[key],108*out),
                    f'{part+i} meets {key+i} on the way in')
    # A seated 1:1 pair touches in the drawing. The top knob must pass freely between
    # two knobs of the rotor wheel once it is 0.2 mm slimmer all round.
    hub = np.array([-20,-40,-400])
    wheel = local[64].reshape(-1,3,3)-hub
    top = (wheel[:,:,1] < -10).all(1)
    require(np.allclose(np.abs(wheel[top]).max((0,1)),[7,30,8],atol=.01),'Recheck the knob size')
    slim = (wheel[top]+[0,22,0])*(1-.5/8)-[0,22,0]
    for shape in (wheel[~top],slim):
        require(clear_path((shape+hub).reshape(-1,3),local[60],108*out),f'Knob wheels jam at {60+i}')
    # Seated axle cross, knob pair, idler, and both gears in the arm's face-on view.
    for key,angle in ((51,0),(63,0),(64,0),(66,22.5),(67,22.5),(68,0),(69,0)):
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
    pad,buttons,c,b = inspect(HERE/'controller',library,51)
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
    for pair in [(52,1),(52,20),(52,21),(23,21),(22,1),(22,20),(26,20),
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
    require(np.isclose(c[26][:,1].min(),c[27][:,1].min(),atol=1),'Crank axle ends flush')
    require(np.isclose(c[25][:,1].min(),c[27][:,1].max(),atol=1),'Crank blocks must touch')
    for key in (20,25,26,27):
        basis = np.reshape(buttons[key][3],(3,3))
        require(np.allclose(abs(basis).max(0),1),f'Controller cross of {key} must be square')
    shaft = np.array(buttons[26][2])[[0,2]]
    reach = [np.linalg.norm(c[k][:,[0,2]]-shaft,axis=1).max() for k in (25,27)]
    require(c[25][:,0].max()-shaft[0] > 40 < shaft[0]-c[27][:,0].min(),'Blocks must point apart')
    # The lower block turns above the EV3. Nothing else may reach up into either circle.
    for key,mesh in c.items():
        if key in (20,25,26,27):
            continue
        near = np.clip(shaft,mesh[:,[0,2]].min(0),mesh[:,[0,2]].max(0))
        if np.linalg.norm(near-shaft) < max(reach):
            room = mesh[:,1].min()-c[25][:,1].max()
            require(room >= 10,f'Crank meets {key}')
            print(f'Crank passes {room*.4:.1f} mm above part {key}')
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
    # The captions send the builder back to this step for the other three arms.
    require(sequence.index('motor-frame') == 29 and sequence.index('finished-arm') == 50,
            'Correct the step numbers in the captions and introductions')
    close = next(f for f in frames if f.step['id']=='close')
    require(close.pull==[[[64,63,65,68,66,67],[-108,0,0]]], 'Recheck the closing path')
    shafts = []
    radii = []
    for number,wall in enumerate((18,2,21,25)):
        i=number*30
        check_arm(a,rows,i)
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
        # Looking outwards the authors have the red bracket on the left and the gears on the
        # right, PDF pages 18-42. Here +Y is down.
        upright = (p(65)-p(52))/80
        vertical = np.array([0,1,0])
        outward = (p(40)-p(45))/np.linalg.norm((p(40)-p(45))[[0,2]])*[1,0,1]
        require(np.allclose(upright,np.cross(outward,-vertical)) and
                np.allclose(p(48)-p(40),-20*upright-60*outward-60*vertical),'Arm is mirrored')
        require(np.allclose(p(64)-p(60),20*upright+20*vertical),'Knob centres')
        require(np.allclose(p(63)-p(65),-20*vertical),'Centre the short axle')
        gap = (a[65+i]@upright).min()-(a[64+i]@upright).max()
        require(abs(gap)<.05,'Wheel must sit against the closing beam')
        knob = lambda n: np.reshape(rows[n+i][3],(3,3))[:,:2]
        # Page 26. The top knob of the closing wheel stands between two knobs of the rotor wheel.
        require(np.allclose(abs(upright@knob(60)),2**-.5),'A gap must face the open side')
        require(np.isclose(np.max(abs(vertical@knob(64))),1),'One knob must point up')
        require(np.allclose((p(61)+p(62))[[0,2]],2*p(59)[[0,2]]),'Off-centre blades')
        # Page 42. The upper long leg rests between the centre and the gears. Seen from
        # above, both tips bend clockwise.
        for key,turn in ((62,1),(61,-1)):
            bend,_,leg = np.reshape(rows[key+i][3],(3,3)).T*turn
            require(np.allclose(leg*2**.5,upright-outward) and
                    np.allclose(bend*2**.5,-upright-outward),'Blade direction')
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
    print('Four sets of alignment, closing-path and axial gear checks passed.')
    print('236 pieces covered by two 45544 sets. Unpowered geometry only.')


if __name__=='__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'ldraw/used-parts.zip')
