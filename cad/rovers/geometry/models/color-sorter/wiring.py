"""Cable paths in LDraw units. Both ends of the moving lead follow the socket axes."""
import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import brentq


def feeder(points, dx=0, dy=0):
    """Store the slack high behind the chute. Keep 12 mm straight at both plugs."""
    a, b = np.asarray(points, float)
    b += (dx, dy, 0)
    t = np.array([0., -.6, -.8])
    x = b[0]

    def path(height):
        controls = [a + t*30, a + t*98, [56, -320, -545], [0, 65-height, -545],
                    [(a[0]+x)/2, -height, -421], [x, -height, -340], b + t*147, b + t*30]
        curve = BSpline([0]*4+[1,2,3,4]+[5]*4, controls, 3)
        # Resample at equal distances for the shared tube renderer.
        span = curve(np.linspace(0, 5, 451))
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(span, axis=0), axis=1))]
        return span, length

    h = brentq(lambda y: path(y)[1][-1] + 60 - 875, 430, 900)
    line, length = path(h)
    arc = np.linspace(0, length[-1], 55)
    bends = np.array([np.interp(arc, length, col) for col in line.T]).T
    return np.vstack([a, a + t*15, bends, b + t*15, b])


def smooth(controls, spacing):
    """A uniform cubic through the end tangents, sampled at equal arc lengths."""
    n = len(controls)-3
    knots = [0]*4 + list(range(1,n)) + [n]*4
    curve = BSpline(knots,controls,3)
    span = curve(np.linspace(0,n,800))
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(span,axis=0),axis=1))]
    arc = np.linspace(0,length[-1],round(length[-1]/spacing)+1)
    return np.array([np.interp(arc,length,col) for col in span.T]).T


AXIS = np.array([0., .6, .8])
DOWN = np.array([0., .8, -.6])
SIDE = np.array([1., 0., 0.])


def fixed(spec):
    """Round the static lead paths, leaving a straight tail at each socket."""
    a,*controls,b = np.array(spec['points'], float)
    if spec['colour'] == 901:
        # The light grey frame limits the first turn. Keep the barrel straight.
        theta = np.linspace(0,np.pi/2,13)[:,None]
        arc = a + 13*AXIS + 12*np.sin(theta)*AXIS + 12*(1-np.cos(theta))*DOWN
        q = arc[-1]
        spline = smooth([q,q+22*DOWN,*controls,b+27*SIDE],1.57)
        path = np.vstack([a+np.linspace(0,13,9)[:,None]*AXIS,arc[1:-1],
                          spline,b+np.linspace(27,0,18)[1:,None]*SIDE])
    else:
        colour = spec['colour']==904
        start = AXIS if colour else -AXIS
        end = np.array([0,1,0]) if colour else np.array([0,0,1])
        spline = smooth([a+26*start,a+(64 if colour else 98)*start,
                         *controls,b+(89 if colour else 64)*end,b+26*end],5.2)
        tail = np.linspace(0,26,6)[:-1,None]
        path = np.vstack([a+tail*start,spline,b+tail[::-1]*end])
    for _ in range(3):
        path[1:-1] = .25*path[:-2]+.5*path[1:-1]+.25*path[2:]
    # Loose ends continue beyond the detail drawing before their next plug-in.
    if 'thread' in spec:
        # Keep the free tail at input 3 straight through the frame opening.
        return a + np.linspace(0,spec['thread'],28)[:,None]*AXIS
    if 'show' in spec:
        distance = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        return path[distance<=spec['show']]
    return path


def route(spec, dx=0, dy=0):
    if spec['colour']==905:
        return feeder(spec['points'],dx,dy)
    return fixed(spec)


def plug(spec):
    """Input 1 clearance envelope, LDU. Check the actual latch before seating."""
    a = np.array(spec['points'][0],float)
    # Width, height and protrusion from the EV3 socket plane.
    for x,y,z,w,h,l in [(0,0,0,24,20,13),(-5.5,-12.5,0,8,5,11),
                        (0,0,13,11,8,2)]:
        yield a + x*SIDE + y*DOWN + z*AXIS, np.array([w,h,l])


def centreline(points):
    """Same cardinal cubic interpolation as draw.tube, including both endpoints."""
    p = np.array(points, float)
    e = np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    a,b,c,d = [e[i:i+len(p)-1,None] for i in range(4)]
    t = np.arange(24)[None,:,None]/24
    v = b + .5*((c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)
    return np.vstack([v.reshape(-1,3),p[-1]])
