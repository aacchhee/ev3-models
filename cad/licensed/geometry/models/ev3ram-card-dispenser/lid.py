"""Exercise the AA change and check the charging socket above the table."""
import numpy as np
from motion import plan, parts, mesh, g, scene, lifted, lead, minimum, bends


def service():
    feet = max(mesh(i)[..., 1].max() for i in parts)
    brick = parts[80][2]
    pack = g.placed(g.lib.triangles('95656.dat'), brick @ g.shift(0, 90, 0))
    pack_above_floor = (feet - pack[..., 1].max()) * .4
    charger_above_floor = (feet - brick[1, 3] - 90) * .4
    print('Pack and bottom of charging plug above floor (mm)', round(pack_above_floor,2), round(charger_above_floor,2))
    if min(pack_above_floor, charger_above_floor) <= 0:
        raise ValueError('Check the underside')
    lid = g.placed(g.lib.triangles('99143.dat'), brick @ g.shift(0,90,0))
    solids = {i:mesh(i) for i in parts}
    for offset in (-45,-85,-130):
        shifted = {i:solid+[0, offset if 80 <= i <= 88 else 0, 0] for i,solid in solids.items()}
        view = scene(list(shifted.values()))
        wires = []
        for key in 'C21D':
            line,rings,ends = lifted(key,offset)
            length, flat, edge = bends(line,rings)
            path = np.concatenate(lead.solids(rings,ends))
            cable_gap = minimum(scene(wires),path) if wires else np.inf
            clearance = minimum(view,rings)
            if (abs(length-plan['routes'][key]['cm'])>.11 or length>plan['routes'][key]['cm'] or flat<3.5 or edge<8
                    or min(clearance,cable_gap)<=.5):
                raise ValueError((offset,key,length,flat,edge,clearance,cable_gap))
            print('Lift',offset,'lead',key,'clearance (mm)',round(clearance,2))
            wires.append(path)
    other = scene([*wires, *[solid for i,solid in shifted.items() if i != 80]])
    vertices = np.unique(lid.reshape(-1,3),axis=0)
    separation = min(minimum(other,vertices+[0,offset+y,0]) for y in range(0,66))
    print('Lid path minimum clearance (mm)',round(separation,2))
    if separation <= .5:
        raise ValueError('Check the lid')


if __name__ == '__main__':
    service()
