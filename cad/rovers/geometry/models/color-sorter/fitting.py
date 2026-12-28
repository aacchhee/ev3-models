"""Swing the chute on the bottom peg. The medium motor's local +Z points uphill."""
import numpy as np


def tilt(motor, degrees):
    a = np.radians(-degrees)
    s,c = np.sin(a),np.cos(a)
    q = np.array([[1.,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1]])
    centre = np.array([0.,40,-70])
    q[:3,3] = centre-q[:3,:3]@centre
    return motor@q@np.linalg.inv(motor)


# The generic pin catalogue does not include the four moulded pegs of 48989.
# Each entry is (connector, receiving liftarm, hole indices in the library).
STUDS = {
    'white-brace': [(110,111,[1,3])],
    'crank-sides': [(195,i,[1]) for i in (197,198)],
    'bumper-243': [(243,244,[1,2])],
    'bumper-248': [(248,249,[1,2])],
    'bumper-seat-243': [(243,216,[4,6])],
    'bumper-seat-248': [(248,223,[4,6])],
    'chute-seat': [(195,283,[0])],
    'lower-close': [(195,285,[0])],
}
ARROWS = {'motor-side-close':2, 'return-side-close':2, 'rear-leg-seat':2,
          'return-foot-seat':2, 'parallel':2, 'white-brace':2, 'crank-sides':4, 'bumper-243':2,
          'bumper-248':2, 'bumper-seat-243':2, 'bumper-seat-248':2,
          'chute-seat':1, 'lower-close':5, 'front-bridge-seat':8}


def joints(base, ids, key, parts):
    from connections import placed

    def together(lib,rows):
        yield from base(lib,rows)
        for male,hole,indices in STUDS.get(key,[]):
            p,_,m=parts[male]
            q,_,h=parts[hole]
            if p!='48989':
                raise ValueError(('Expected double pin',male))
            for i in indices:
                ends=placed(np.array(lib.holes(q+'.dat')[i]),h)
                centre=ends.mean(axis=0)
                local=m[:3,:3].T@(centre-m[:3,3])
                side=np.sign(local[2])
                axis=side*m[:3,2]
                pin=np.array([centre-10*axis,centre+9*axis])
                if (np.linalg.norm(abs(local)-[0,20,20])>.01 or
                        np.max(np.linalg.norm(np.cross(ends-centre,axis),axis=1))>.01):
                    raise ValueError(('Peg off axis',key,male,hole,local))
                yield ids.index(male),ids.index(hole),axis,pin,ends
    return together


def arrows(pull, matches, key):
    """A coincident row of already joined parts must never create an arrow."""
    def connect(lib,rows,moves):
        moved, lines=pull(lib,rows,moves)
        shift=np.zeros((len(rows),3))
        for ids,v in moves:
            shift[ids]=v
        targets=[]
        for i,j,axis,pin,ends in matches(lib,rows):
            if np.linalg.norm(shift[i]-shift[j])>.1:
                targets.append((ends[0],axis))
        active=[]
        for a,b in lines:
            if any(np.max(np.linalg.norm(np.cross(np.array([a,b])-origin,axis),axis=1))<.02
                   for origin,axis in targets):
                active.append((a,b))
        if len(active)!=ARROWS[key]:
            raise ValueError(('Check receiving sockets',key,len(active),ARROWS[key]))
        return moved,active
    return connect


def around(number, degrees):
    """Lower strip entering the switch wheel. Return a transform for one tread.

    The drive wheel is indexed in 36 degree pitches. Put the last hinge of the
    straight section on the pitch circle. Each further hinge is one chord ahead.
    """
    r=15/np.sin(np.pi/10)
    n=int(np.floor((degrees+9)/36))
    angle=np.radians(9-degrees+36*n)
    last=388-n
    hinge=np.array([300-r*np.sin(angle),r*np.cos(angle),0])
    if number<last:
        hinge[0]+=(number-last)*30
        a=np.pi
    else:
        a=angle-(number-last)*np.pi/5
        hinge=np.array([300-r*np.sin(a),r*np.cos(a),0])
        a+=np.pi-np.pi/10
    c,s=np.cos(a),np.sin(a)
    t=np.array([[0,-s,c,0],[0,c,s,0],[-1,0,0,0],[0,0,0,1.]])
    t[:3,3]=hinge
    return t
