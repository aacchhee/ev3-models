"""Check assembly moves with the routine-check voxel library and plan IDs."""
import sys
import numpy as np
from parts import ROOT, parts, frames, plan, check_assembly
import keyed_leads as lead
sys.path.insert(0, str(ROOT/'tools/routine-check'))
import insert
import geometry


def check():
    check_assembly()
    geometry.init(ROOT/'ldraw/used-parts.zip')
    data = [(i, 0, '95646c01' if i == 80 else d, c, t) for i,(d,c,t) in parts.items()]
    plugs = {}
    for k,key in enumerate('C21D'):
        a,b = lead.ends(plan['routes'][key],parts)
        dev = plan['routes'][key]['from']
        plugs[dev] = 320+k
        data.append((320+k,0,'933c01',47,a))
        data.append((330+k,0,'933c01',47,b))
    world = insert.World(data)
    blockers = []

    def with_plugs(items):
        return [*items, *[plugs[i] for i in items if i in plugs]]

    def check_move(ids, others, direction, n):
        d = np.array(direction,float)
        length = np.linalg.norm(d)
        if length:
            overlap,a,b,at = world.path(ids,others,d/length,reach=length)
            if overlap>350:
                blockers.append(n)
                print(n, 'contact',a,b,at,overlap)
            elif overlap>195:
                print(n, 'close',a,b,at,overlap)
        else:
            best = min((world.path(ids,others,v,reach=140)[0],name) for name,v in insert.DIRS.items())
            print(n, 'loose',ids[:2],best)
            if best[0] > 350:
                blockers.append(n)
    for n,frame in enumerate(frames,1):
        step = frame.step
        if step['id'].startswith(('plug','connect')):
            key = step['routes'][-1][0]
            i = 'C21D'.index(key)
            device_end = step['id'].startswith('plug')
            others = list(frame.before) if device_end else with_plugs(frame.assembled) + list(range(330,330+i))
            plug = i+(320 if device_end else 330)
            check_move([plug],others,world.T[plug][1][:3,2]*67,n)
        before = with_plugs(frame.before)
        for ids,offset in frame.pull:
            if not before or step['id'].startswith('tyre'):
                continue
            group = with_plugs(ids) if step.get('join') else ids
            check_move(group,before,offset,n)
            before.extend(group)
    ev3 = [*range(80,89),321,*range(330,334)]
    check_move(ev3,set(world.T) - set(ev3),(0,-130,0),'service')
    if blockers:
        raise ValueError(f"Blocked path(s) {blockers}")
    print("No blocked path.")


if __name__ == '__main__':
    check()
