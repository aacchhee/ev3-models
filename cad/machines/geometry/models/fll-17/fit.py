"""Offline checks on the generated placements. Distances in LDraw units (2.5 = 1 mm), y points down."""
import json
from math import asin, atan2, degrees, dist, hypot, sqrt, tan
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def points(pid):
    return [tuple(point) for key, _, point, _ in rows if key == str(pid)]


def ramp(pid):
    """Placements on the ramp grid: x, height below the rows of beams, distance along the ramp from the rear edge."""
    return [(x, (12*(y+220) - 5*(z+40))/13, (5*(y+220) + 12*(z+40))/13 + 300) for x, y, z in points(pid)]


def require(found, *expected):
    for xyz in expected:
        assert any(dist(xyz, actual) < 1e-4 for actual in found), (xyz, found)


# Four long pins join the ramp to the posts, 13 holes apart along the ramp, 12 across and 5 up in the robot.
require(ramp(6558), *((x, 0, w*20) for x in (-140, 140) for w in (2, 15)))
require(points(40490), (120, -140, -40), (-120, -140, -40))
require(points(32525), (120, -220, -280), (-120, -220, -280))
# Rows of beams under the balls and the frames beside them.
require(ramp(32278), *((x, 0, w*20) for x, w in ((-100, 8), (100, 8), (-40, 15), (40, 15))))
require(ramp(32524), *((x, 0, w*20) for x, w in ((-100, 19), (100, 19), (-40, 4), (40, 4))))
require(ramp(64178), *((x, -40, w*20) for x in (-140, 0, 140) for w in (5, 16)))

R = 50                                             # table tennis ball, 40 mm
centre = -10 - sqrt(R*R - 20*20)                   # it rests on two edges 40 apart
assert centre + R < 10                             # and stays above the cross beams
lane = 140 - 10 - 10
assert 2*R > lane - R                              # no room for two balls side by side
sideways = lane - 2*R
needed = tan((90 - degrees(asin(sideways/(2*R))))/2 * 3.141592653589793/180)
print(f"Lane {lane*.4:.0f} mm for a 40 mm ball. Two balls could only wedge with friction above {needed:.2f}.")

slope = degrees(atan2(5, 12)) - degrees(asin((70 - (40 + 22.5))/hypot(260, 30)))
notch = degrees(asin(10/sqrt(R*R - 20*20)))
assert slope > notch
print(f"Ramp slope {slope:.0f} degrees on the floor. A joint in a row of beams holds a ball below {notch:.0f} degrees.")

# Gate: closed it lies in front of the balls and on the long blue pin. It turns in its own plane.
require(ramp(32278), (0, -40, 440))
require(ramp(6558), (-140, 0, 440))
assert 440 - 10 >= 16*20 + 110                     # in front of the frames
assert abs(centre + 40) < R and -40 + 10 == -10 - 20
room = 430 - 10
assert room >= 8*R
print(f"{int(room // (2*R))} balls in each lane.")
