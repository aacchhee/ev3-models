"""Sweep the chute and roller shafts independently and flex both moving leads."""
import numpy as np
from scipy.optimize import brentq
from parts import assembly as g, parts, plan, check_assembly
import keyed_leads as lead
from ribbon import bends, scene, gap, twist

BASE_AXIS = (-230, 0, 10)
FEED_AXIS = (0, -332.025, 70)


def mesh(i, sub=None):
    design, _, t = parts[i]
    return g.placed(g.lib.triangles((sub or design) + '.dat'), t)


def moving(i):
    return i == 61 or i >= 89


def minimum(view, triangles):
    return float(view.compute_distance(triangles.reshape(-1,3).astype('f4'), nthreads=1).numpy().min() * .4)


def travel(view, group, angles, axis, centre):
    # Sample vertices on moving parts and cast their paths through the fixed shell.
    vertices = np.unique(np.concatenate(group).reshape(-1,3).round(3), axis=0)
    previous = None
    clearance = float('inf')
    for angle in angles:
        current = g.placed(vertices, g.rotation(angle, axis, centre))
        clearance = min(clearance, minimum(view, current))
        if previous is not None:
            rays = np.hstack((previous,current-previous)).astype('f4')
            if np.any(view.cast_rays(rays, nthreads=1)['t_hit'].numpy() < 1):
                raise ValueError(f'Contact around {axis} at {angle}°')
        previous = current
    return clearance


def slack(key, route, moved):
    # Let the broad loop move so that both ends of the ribbon stay seated.
    def adjusted(distance):
        points = np.array(route['points'],float)
        if key == 'D':
            points[2:5,2] -= distance
            points[8:11,2] += distance
        elif key == '1':
            points[3:8,2] -= distance
        elif key == "C":
            points[5:8,2] += distance
        return lead.lead({**route,'points':points}, moved)
    def length(distance):
        line, rings, _ = adjusted(distance)
        return bends(line, rings)[0] - (route['cm'] - .1)
    return adjusted(brentq(length,-50,100,xtol=.001))


def lifted(key,offset):
    route=plan['routes'][key]
    moved=dict(parts)
    for i in range(80,89):
        d,c,t=parts[i]
        moved[i]=d,c,g.shift(0,offset,0)@t
    path=np.array(route['points'],float)
    if key=='2':
        path[:,1]+=offset
        return lead.lead({**route,'points':path},moved)
    first,last={'1':(3,7),'D':(6,9),'C':(3,7)}[key]
    path[:,1]+=offset*np.clip((np.arange(len(path))-first)/(last-first),0,1)
    return slack(key,{**route,'points':path},moved)


def flex(key, matrix):
    route = plan['routes'][key]
    if key in ('C','2'):
        return lead.lead(route,parts)
    moved = dict(parts)
    device = route['from']
    d,c,t = parts[device]
    moved[device] = d,c,matrix @ t
    points = np.array(route['points'])
    weights = ([1,1,1,1,.8,.55,.3,.1,0,0] if key == '1'
               else [1,1,1,.85,.6,.4,.25,.1,0,0,0,0,0])
    path = points + np.array(weights)[:,None]*(g.placed(points,matrix)-points)
    return slack(key, {**route,'points':path}, moved)


def charge_gap(vertices):
    # 8 mm diameter, 30 mm long clear cylinder at the charging socket.
    x,y,z = g.placed(vertices.reshape(-1,3), np.linalg.inv(parts[80][2])).T
    radial = np.maximum(np.hypot(x,y-80)-10,0)
    axial = np.maximum(np.maximum(z+111,-186-z),0)
    return np.hypot(radial,axial).min() * .4


def wiring(lower, upper):
    results = []
    for a in range(-10,11):
        turn = g.rotation(a,'y',BASE_AXIS)
        wires = []
        for key in ('C','2','1','D'):
            line,rings,ends = flex(key, turn)
            length,flat,edge = bends(line,rings)
            other = np.concatenate(lead.solids(rings,ends))
            cable_gap = minimum(scene(wires),other) if wires else np.inf
            free = min(gap(lower,rings), gap(upper,g.placed(rings,np.linalg.inv(turn))))
            charger = charge_gap(other)
            if (abs(length-plan['routes'][key]['cm'])>.11 or length>plan['routes'][key]['cm']
                    or flat<3.5 or edge<8 or min(free,charger,cable_gap)<=.5):
                raise ValueError((a,key,length,flat,edge,free,charger,cable_gap))
            results.append([flat,edge,free,charger,cable_gap,twist(line,rings)])
            wires.append(other)
    worst = np.min(results, axis=0)
    print('21 positions from −10° to +10°, 4 leads per position')
    print('Minimum bend radii, flat and edge, then minimum distance to parts, charger and leads (mm)')
    print(worst[:5].round(2), 'maximum twist (°/mm)', round(np.max(results,axis=0)[5],2))


def feed_direction():
    # As for Robot Educator, positive speed rotates about the housing's
    # negative local X axis. The rollers turn directly with the D hub.
    negative_axis = parts[95][2][:3,0]
    crown = np.array([0,-1,0])
    towards_chute = np.cross(negative_axis, crown)
    if towards_chute[2] < .999:
        raise ValueError('Check the sign of motor D against the chute')
    print('Negative D feeds towards +Z')


def check():
    check_assembly()
    feed_direction()
    objects = {i:mesh(i) for i in parts}
    lower = [m for i,m in objects.items() if not moving(i) and i != 60]
    lower.append(g.placed(g.lib.triangles('95656.dat'), parts[80][2] @ g.shift(0,90,0)))
    upper = [m for i,m in objects.items() if moving(i)]
    # The red output of 95658 turns with the axle. Leave that output out of
    # the stationary 99550c01 casing when checking the parts attached to it.
    fixed = scene([*lower,mesh(60,'99550c01')])
    near = [m for m in upper if m[...,1].max()>-145]
    print('Chute to base (mm)', travel(fixed, near, range(-10,11),'y',BASE_AXIS))
    feed = [objects[i] for i in range(307,314)]
    fixed = scene([mesh(95,'99550c01'),*[m for i,m in objects.items() if i<307 and i!=95
                                         and m[...,1].min() < -273]])
    print('Rollers to frame (mm)',travel(fixed,feed,range(0,361,2),'x',FEED_AXIS))
    wiring(scene([*lower,objects[60]]), scene(upper))


if __name__ == '__main__':
    check()
