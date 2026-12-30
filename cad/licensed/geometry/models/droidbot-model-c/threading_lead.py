"""Loose bumper lead before fitting the nose and connecting the EV3 end."""
import numpy as np
import keyed_leads as lead
import assembly
import ribbon


def between():
    # Keep both plugs outside the drive unit. No plug passes through the slot.
    points = np.array([[380, -133, 0], [270, -133, 0], [-36, -133, 0],
                       [-325, -133, 0], [-461, -133, 0]], dtype=float)
    # The two catches are on opposite faces of the untwisted ribbon.
    front = ribbon.loose(points[::-1], [0, 1, 0])
    back = ribbon.loose(points, [0, -1, 0])
    return *ribbon.cable(points, front, back), [front, back]


def sliding(parts, x, y):
    """Position of the bumper lead when its socket still moves with the nose."""
    front = assembly.shift(x,y,0) @ lead.seated(parts[186])
    points = [[-34+x,-34+y,0],[-44+x,-34+y,0],[-57+x,-51+y,0],
              [-58+x,-96+y*.5,0],[-71+x,-133,0],[-123+x,-133,0],
              [-175+x,-133,0],[-330+x,-133,0],[-778+x+y,-133,0]]
    back = ribbon.loose(np.array(points,dtype=float),[0,-1,0])
    return *ribbon.cable(points,front,back,{'4':[0,0,1]}),[front,back]
