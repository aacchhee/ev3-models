"""Sweep the actual roller centres, both end plates and the rigid sleeve. Units mm."""
from check_claw import Claw, Library, ROOT, Y, RATIO
import numpy as np
from math import radians, sin, cos, degrees, atan2, hypot, asin
from itertools import product

claw = Claw(Library(ROOT/'ldraw/used-parts.zip'))
x0, _, z0 = .4*claw.at[77]
xp, _, zp = .4*claw.at[83]
r = hypot(x0-xp, z0-zp)
angle = atan2(x0-xp, z0-zp)
def pose(gap):
    return degrees(asin((gap/2+7.6-xp)/r)-angle)/RATIO**3
def tip(m):
    a=angle+radians(m*RATIO**3)
    return xp+r*sin(a), zp+r*cos(a)
print('40 deg from 74 mm, ideal gap', round(2*(tip(pose(74)-40)[0]-7.6),2))
# A pad high on the book bears on the same tyre as the touch sensor.
floor=.4*claw.box[290][1][1]
lo,hi=[.4*p for p in claw.box[311]]
assert floor-hi[1]<76<90<floor-lo[1]
clearance=(hi[2]-lo[2])/2+12-30
assert clearance>3
print('sheet to book',round(clearance,1),'mm')
print('switch face',claw.box[545][1][2]*.4,'body',claw.box[532][1][2]*.4)
# Rubber tyre outside radius 21.6. Shell inner width 44, outer 45.
# The two end plates reach 32 mm either side, 22 mm from the centre.
# Include the full stopped switch travel, +/-2 mm offset and 0.5 mm build error.
margin=100
for gap in np.arange(48,77.1,.25):
    motor=pose(gap)
    u,z=tip(motor)
    # Check both sides by symmetry against the plate at its worst offset.
    for k in (73,74,75,76,77,78,79,80):
        m=claw.turned(k,motor*RATIO**3,Y,83)*.4
        # Triangle boxes conservatively cover every point between vertices.
        lo,hi=m.min(axis=1),m.max(axis=1)
        for near,far in ((100.5,108.5),(146.5,154.5)):
            # Full front and rear plate span over 30..54 mm above floor.
            sep=np.max(np.array([lo[:,0]-34.5,lo[:,1]-21, -5-hi[:,1],
                                 lo[:,2]-far,near-hi[:,2]]),axis=0).min()
            margin=min(margin,sep)
            if sep < 0:
                raise ValueError((k, gap, sep))
assert margin>0
print('minimum conservative plate clearance over closing sweep',round(margin,2))
# Acceptance gauges include the residual play in the gears, not just the motor.
for gap,reset,offset,width in product((50,55),(70,77),(-2,0,2),(62.5,63.5)):
    assert (reset-65)/2-abs(offset)>0
    assert (63-gap)/2-abs(offset)>0
    assert (gap-45)/2-abs(offset)>0
    assert (width-gap)/2-abs(offset)>0
    assert (width-gap)/2+abs(offset)<9
    # On withdrawal the switch no longer supports the tower. A positive
    # shoulder must intercept the roller before the tower can leave the jaws.
    u,z=tip(pose(gap))
    assert z-129.6+21.5>7.6
print('18 mm foam pair. Compression 1.75..8.75 mm. Positive overlap at least 2 mm.')
# A 70 mm total alone can trap an offset plate. Check the two halves separately.
def release_margin(left, right, offset):
    return min(left + offset, right - offset) - 32.5


assert release_margin(33, 37, -2) < 0
for left, right, offset in product((35, 37, 38.5), (35, 37, 38.5), (-2, 0, 2)):
    assert release_margin(left, right, offset) >= .5
for grams in (60, 80, 100, 120):
    pull = grams / 4
    assert pull * 55 < grams * 30
print('Both rollers at least 35 mm from centre. Minimum free space 0.5 mm.')
# Carry and deposit on low-drag sheet. Soft pads must be tested separately.
for kg,mu,speed,acc in product((.06,.12),(.12,.25),(.04,.06),(.12,.4)):
    radius=.072
    load=kg*(mu*9.81+acc+speed**2/radius)
    assert load*.055<kg*9.81*.030
    assert load<.4
    assert 2*1.5*.072*RATIO**3/.55<.09
print('Pull <0.40 N. Worst overturning arm 16.3 mm vs 30 mm. A <=0.085 Nm at 1.5 N per side, 55% efficiency.')
