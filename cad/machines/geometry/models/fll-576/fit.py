"""Offline checks on the generated placements. Distances in LDraw units, the table is y=0."""
import json
from math import cos, dist, radians, sin
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def points(pid):
    return [tuple(point) for key, _, point, _ in rows if key == str(pid)]


def require(pid, *expected):
    for xyz in expected:
        assert any(dist(xyz, actual) < 1e-5 for actual in points(pid)), (pid, xyz)


require(95658, (140, -370, 0))
require(99455, (90, -310, 320))
require(44294, (140, -310, 320))
# Both cross-hole ends of the gripper sit on the drive axle.
require(32140, (120, -310, 320), (160, -310, 320))
# Each counterweight wheel has a bush on both sides.
require(56908, (70, -370, -260), (210, -370, -260))
require(3713, *((x, -370, -260) for x in (40, 100, 180, 240)))


def swing(y, z, up):
    a = radians(up)
    return y*cos(a) - z*sin(a) - 370, z*cos(a) + y*sin(a)


for up in range(-40, 21):
    tip, _ = swing(130, 290, up)
    assert -350 < tip < -80
    # Rear tyres, radius 70, against the EV3 (rear face at z=-108, top at y=-289).
    y, z = swing(0, -260, up)
    assert z + 70 < -108 and y + 70 < 0
low, high = (-swing(130, 290, a)[0]*.4 for a in (-40, 20))
print(f"Gripper tip {low:.0f} mm to {high:.0f} mm above the table for 40 degrees down to 20 degrees up.")
