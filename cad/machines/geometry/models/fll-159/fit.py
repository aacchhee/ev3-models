"""Offline checks on the generated placements. Distances in LDraw units (2.5 = 1 mm), y points down."""
import json
from math import dist, hypot, sqrt
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def points(pid):
    return [tuple(point) for key, _, point, _ in rows if key == str(pid)]


def require(pid, *expected):
    for xyz in expected:
        assert any(dist(xyz, actual) < 1e-4 for actual in points(pid)), (pid, xyz)


# Paddles on the shaft, side walls, stop beam, divider and both gears.
SHAFT = (-60, 220)
require(32140, *((x, *SHAFT) for x in (-80, -60, -40, 40, 60, 80)))
require(64178, (140, -20, 160), (-140, -20, 160))
require(32278, (0, 40, 60))
require(32525, (0, 0, 180))
require(32270, (160, -60, 220), (180, -80, 220))
require(99455, (180, -110, 220))

R = 50                                    # table tennis ball, 40 mm
reach = hypot(60, 20) + 10                # outermost point of a paddle
# The floor touches the wheels (radius 70) and the steel ball at the back.
slope = (70 - 62.5)/260
z = 60 + 10 + 50
ball = 70 + slope*z - R                   # centre height of a ball at the stop beam
gap = dist((ball, z), SHAFT) - reach - R
low = dist((70 + slope*SHAFT[1] - R, SHAFT[1]), SHAFT)
lane = 140 - 10 - 10
print(f"Lane {lane*.4:.0f} mm. Paddles pass a ball at the stop with {gap*.4:.0f} mm.")
print(f"Paddle ends {(70 + slope*220 + 60 - reach)*.4:.0f} mm above the floor. Under the shaft a ball has {(low - R - 10)*.4:.0f} mm of room.")
assert gap > 5 and low < R + reach and low > R + 10 and lane - 2*R >= 10
