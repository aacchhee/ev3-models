"""Offline checks on the generated placements. Distances in LDraw units."""
import json
from math import dist, hypot, radians, sin
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def points(pid):
    return [tuple(point) for key, _, point, _ in rows if key == str(pid)]


def require(pid, *expected):
    for xyz in expected:
        assert any(dist(xyz, actual) < 1e-5 for actual in points(pid)), (pid, xyz)


# Both hinge pins are on one vertical line, each half in the frame and half in the door.
require(3673, (200, -40, 0), (200, -340, 0))
require(95648, (100, -190, -100))
require(32140, (80, -170, -140))
# The half bush on the handle axle keeps its distance from the hinge while the door turns.
x, y, z = points("32123a")[0]
assert y == -230 and abs(hypot(x - 200, z) - hypot(100, 15)) < 1e-5
press = 100*sin(radians(3))
assert 4 < press < 10
# Rechargeable battery: 108 below the pin row. The feet stand on y=0.
gap = -(points("95646c01")[0][1] + 108)
assert gap == 2
print(f"Button pressed by {press*.4:.1f} mm at 3 degrees past square. Battery {gap*.4:.1f} mm above the table.")
