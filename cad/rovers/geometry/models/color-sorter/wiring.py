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


def socket_one(points):
    """A 5.2 mm exposed barrel turns down on the screen side of the white frame."""
    a, *tail = np.asarray(points, float)
    t = np.array([0., .6, .8])
    u = np.array([0., .8, -.6])
    theta = np.linspace(0, np.pi/2, 6)[:,None]
    arc = a + 13*t + 12*np.sin(theta)*t + 12*(1-np.cos(theta))*u
    return np.vstack([a, a+5*t, a+9*t, arc, arc[-1]+4*u, arc[-1]+10*u, *tail])


def route(spec, dx=0, dy=0):
    if spec['colour'] == 905:
        return feeder(spec['points'], dx, dy)
    if spec['colour'] == 901:
        return socket_one(spec['points'])
    return np.asarray(spec['points'], float)


def centreline(points):
    """Same cardinal cubic interpolation as draw.tube, including both endpoints."""
    p = np.array(points, float)
    e = np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    a,b,c,d = [e[i:i+len(p)-1,None] for i in range(4)]
    t = np.arange(24)[None,:,None]/24
    v = b + .5*((c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)
    return np.vstack([v.reshape(-1,3),p[-1]])
