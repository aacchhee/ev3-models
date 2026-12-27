"""Offline checks on the generated placements. Distances in LDraw units (2.5 = 1 mm), y points down."""
import json
from math import dist, hypot, pi, sin
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def points(pid):
    return [tuple(point) for key, _, point, _ in rows if key == str(pid)]


def require(pid, *expected):
    for xyz in expected:
        assert any(dist(xyz, actual) < 1e-4 for actual in points(pid)), (pid, xyz)


# Sprockets, both frames of each side and the gears share the upright axles.
require(57519, *((x, 10, z) for x in (-120, 120) for z in (120, 240)))
require(64178, *((x, y, 180) for x in (-160, 160) for y in (-140, -60)))
require(32270, *((x, -120, 120) for x in (-120, 120)), *((x, -100, 120) for x in (-100, 100)))
require(99455, (120, -170, 120))
require(3708, (120, -70, 120))

# Two closed belts of 18 links, 12 mm between hinges, on the pitch circle of a sprocket with ten pockets.
radius = 15/sin(pi/10)
hinges = points(57518)
for side in (-1, 1):
    loop = [q for q in hinges if q[0]*side > 0]
    assert len(loop) == 18
    for a, b in zip(loop, loop[1:] + loop[:1]):
        assert abs(dist(a, b) - 30) < 1e-3
    for x, _, z in loop:
        gap = max(120 - z, 0, z - 240)
        assert abs(hypot(abs(x) - 120, gap) - radius) < 1e-3
gap = 2*(120 - radius - 14)
print(f"Gap between the belts {gap*.4:.0f} mm.")

# The floor touches the wheels (radius 70) and the steel ball at the back.
slope = (70 - 62.5)/260
floor = lambda z: 70 + slope*z
foot = points(32525)[0]
print(f"Feet {(floor(foot[2]) - foot[1] - 110)*.4:.0f} mm, belts {(floor(120) - 58)*.4:.0f} mm, cross beam "
      f"{(floor(200) + 70)*.4:.0f} mm above the floor.")
assert floor(foot[2]) - foot[1] - 110 > 5
