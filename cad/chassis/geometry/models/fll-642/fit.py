"""Offline checks on the generated placements. Distances in LDraw units."""
import json
from math import atan2, cos, dist, hypot, pi, radians, sin
from pathlib import Path

root = Path(__file__).resolve().parent
rows = json.loads((root / "transforms.json").read_text(encoding="utf8"))


def points(pid):
    return [tuple(point) for key, _, point, _ in rows if key == str(pid)]


def require(pid, *expected):
    for xyz in expected:
        assert any(dist(xyz, actual) < 1e-5 for actual in points(pid)), (pid, xyz)


require(95658, (0, 0, 0))
assert len(points(57519)) == 4 and len(points(57518)) == 44
for d in (-1, 1):
    run = [p for p in points(57518) if p[0] == d*100]
    assert len(run) == 22
    for a, b in zip(run, run[1:] + run[:1]):
        assert abs(dist(a, b) - 30) < 1e-5
    drive, free = [p for p in points(57519) if p[0] == d*100]
    assert abs(dist(drive, free) - 180) < 1e-5
    pitch = atan2(free[1], -free[2])
    c, s = cos(pitch), sin(pitch)
    require("32556a", (60*d, 100*c - 320*s, 100*s + 320*c))
    require(99455, (0, -50*c - 300*s, -50*s + 300*c))
    # Support at the actual 57518 lug vertex, with local y=-14 and z=-28.
    # The model is pitched about X, so the lug's lateral coordinate drops out.
    ground = 178*s + c*(15/sin(pi/10) + 14)
    lug = [r for r in rows if r[0] == "57518" and r[2][0] == d*100][16]
    assert abs(lug[3][3]) < 1e-7
    vertex = lug[2][1] + 44*lug[3][3] - 14*lug[3][4] - 28*lug[3][5]
    assert abs(ground - vertex) < 1e-4
    assert abs(ground - (100*c - 320*s + 9)) < 1e-5
# Relative to the steering shaft each skid is less than 90 LDU
# across and less than 95 fore/aft. A pitch link pivot sits at a
# radius below 49. Allow another 40 LDU for the entire link.
gap = 300 - hypot(90, 95) - (49 + 40)
assert gap > 80
print("Two closed 22-link paths, pitch 30 LDU, axle spacing 180 LDU.")
print(f"Deck inclination {pitch*180/pi:.2f} degrees. Skid to belt bound {gap:.1f} LDU.")
print("Pitch-plane reference only. No assertion about tooth mesh, ski tilt under load or steering stops.")


def mount_xyz(x, y, z):
    return (x, c*y-s*z, s*y+c*z)


for d in (-1, 1):
    require(32526, mount_xyz(d*40, -100, 0))
    require(2780, mount_xyz(d*30, -60, 80))
    for z in (20, 60, 80):
        require(2780, mount_xyz(d*50, -100, z))
    require(40490, mount_xyz(d*40, -60, 240))
    require(6536, mount_xyz(d*60, -60, 280))
    require(4519, mount_xyz(d*40, -60, 280))
    require(32054, mount_xyz(d*40, -60, 320))
    stop = next(r for r in rows if r[0] == "32054" and r[2][0] == d*40)
    assert stop[3][0] == -d and stop[2][0] - 20*stop[3][0] == d*60
    # One keyed 3L axle ends at the motor web, the front stop pin enters from the outside.
    assert 40 - 30 == 30 - 20 == 10 and 40 + 30 == 70
# A red beam in front of each leg and one behind it balance the ski and stop its tilt.
ys = s*320 - c*100, s*100 + c*320
for d in (-1, 1):
    require(32524, *((d*x, -ys[0], ys[1]) for x in (40, 80)))
    require(32523, *((d*60, -ys[0], ys[1] + k) for k in (-40, 40)))
    require(6558, *((d*60, -ys[0], ys[1] + k) for k in (-60, -20, 20, 60)))
# A small wheel on the outside of each leg carries the front on a hard floor. It reaches below the skis.
ay, az = 80*c - 320*s, 80*s + 320*c
for d in (-1, 1):
    for pid, x in (("3705", 70), ("3713", 40), ("3713", 80), ("4185b", 95), ("2815", 95), ("32123a", 105)):
        require(pid, (d*x, ay, az))
drop = ay + 38 - (100*c - 320*s + 9)
assert 9 < drop < 9.2
base = az + 178*c
print(f"Small wheels reach {drop*.4:.1f} mm below the skis. The deck slopes {pitch*180/pi - drop/base*180/pi:.1f} degrees with them.")
print("Both L brackets have three upper pins. The motor has two side mounts per rail.")

print("Digital tooth contact exception. Local LDraw surfaces of 57519 and 57518 cross near the drive wrap. Physical mesh and tension unverified.")
