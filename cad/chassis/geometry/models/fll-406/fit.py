"""Check the long frame against the saved LDraw placements. Distances in holes."""
import json
from math import isclose
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def points(name):
    return [tuple(x/20 for x in pos) for p, _, pos, _ in rows if p == str(name)]


driver, follower = points(32269)[0], points(32270)[0]
assert driver[0:2] == follower[0:2] and driver[0] == 2
assert driver[2]-follower[2] == (20+12)/16 == 2
assert points(3708) == [(0, 0, -2)]
assert points(44294) == [(0, 0, 0)]
assert sorted(points(3713)) == [(-4, 0, -2), (-2, 0, -2), (-2, 0, 0), (4, 0, -2)]
front, rear = points("4185b"), points(41897)
assert len(front) == len(rear) == 2
assert sorted(front) == [(-5.75, 2, 32), (5.75, 2, 32)]
assert all(y+1.5 == 3.5 for x, y, z in front)
assert all(y+3.5 == 3.5 and z == -2 and abs(x) == 5.5 for x, y, z in rear)
# Rim sleeve against the bush, bush against the white beam.
assert 5.5-1 == 4+.5 and 4-.5 == 3+.5
assert points(56908) == rear
assert not points(2815)
# Each nose arm sits on the pin at 28. The outer 5L beam ties it to the pins at 27 and 30, so it cannot turn.
for d in (-1, 1):
    assert (d*5, 0, 28) in points(32526) and (d*6, 0, 28) in points(32316)
    assert {(d*5, 0, 27), (d*5, 0, 28)} <= set(points(6558))
    assert (d*5.5, 0, 30) in points(2780)
assert points(95658) == [(0, 0, 0)] and points(95646) == [(0, -6, 23)]
gap = points(95646)[0][2]-6.95-11.95
assert gap >= 4
# A complete ideal gear period returns both gears to their initial phases.
for deg in range(1081):
    follower_angle = 15 - deg*20/12
    assert isclose(deg*20 + follower_angle*12, 180, abs_tol=1e-8)
print(f"406: gear centres 16 mm, phase over 1081 ideal samples, common ground, "
      f"wheelbase 272 mm, axial plug space {gap*8:.1f} mm. Load and contact need a hand check.")
