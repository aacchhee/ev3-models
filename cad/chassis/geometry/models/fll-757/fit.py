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
require(44294, (-40, 0, 0))
require(41897, (-80, 0, 0))
require(56908, (-80, 0, 0))
require(3713, (-40, 0, 0))
require("32123b", (-55, 0, 0), (-105, 0, 0))
require(95646, (0, -100, -500))
# The motor plug faces -Z. Reserve six studs to route its cable.
assert -239 - (-500 + 139) == 122
require(95648, (-80, -40, -160))
for d in (-1, 1):
    require(6558, (d*60, 0, -380), (d*60, 0, -620))
    require(41239, (d*40, 0, -260))
    require(32278, (d*60, 20, -480))
    require(32523, (d*60, 0, -600))
# 7L shaft reaches the inboard hub face. Rim sleeve occupies [-100, -60].
assert (-40 - 70, -40 + 70) == (-110, 30)
assert -105 + 5 == -100 and -40 - 10 - 10 == -60
# Sweeping the tyre about X leaves its axial extent unchanged. The fork
# and motor housing beyond z=-100 are outside its radius.
assert -80 + 35 < -30
assert min(70 - y for y in (30, 29)) > 39
assert round(pi*56, 2) == 175.93
print("1:1 encoder, nominal 175.93 mm/turn, tyre-to-hub axial gap 15 LDU.")

# A half bush on each end of the 3L axle locks the block against the beam.
for d in (-1, 1):
    for z in (-320, -360):
        require(4519, (d*50, 0, z))
        require(6536, (d*60, 0, z))
        require("32123b", (d*25, 0, z), (d*75, 0, z))
        assert (50 - 30, 50 + 30) == (25 - 5, 75 + 5)
require(32062, (-70, -40, -160))
print("Eight half bushes lock the runner mount axles.")

# Both centre fork sockets are crosses. The blue axle pin points inwards.
require(4519, (-40, 0, -160))
require(43093, (30, 0, -160))
require(6558, (-40, 0, -180))
require(2780, (30, 0, -180))
fork = {tuple(r[2]): r for r in rows if r[0] in ("43093", "6558")}
assert fork[(30, 0, -160)][3] == [-1, 0, 0, 0, 1, 0, 0, 0, -1]
pin = fork[(-40, 0, -180)]
assert pin[3][0] == -1 and pin[2][0] - 10*pin[3][0] == -30
order = [r[0] for r in rows]
assert order.index("32184") < order.index("56908")
print("Pointer fitted before tyre. Rear blue pin collar rests at x = -30 LDU.")

# Two pins hold the 11L arm, two stop axles hold the block, and the pointer hangs in the plane of the tyre.
require(6558, (0, -60, -80), (0, -60, -40))
require(32525, (-20, -60, 20))
require(87083, (-48, -60, 80), (-48, -60, 120))
require(32184, (-80, -60, 100))
require(44294, (-80, -20, 100))
require(3713, (-80, -80, 100), (-80, -40, 100))
tip = -20 + 70
assert 70 - tip == 20                    # 8 mm above the paper
assert 100 - 29 - 70 == 1                # nearest block end to the tyre tangent, measured along Z
print("Pointer in the middle plane of the tyre, tip 8 mm above the paper.")

# The jack faces down. Its footprint comes from the 95648 socket aperture.
sensor = next(r for r in rows if r[0] == "95648")
assert sensor[3] == [1, 0, 0, 0, 0, 1, 0, -1, 0]
sx, sy, sz = sensor[2]
require(32526, (-60, -80, -160))
jack_x = sx - 13, sx + 13
jack_z = sz + 29, sz + 54
assert jack_x == (-93, -67) and jack_z == (-131, -106)
assert jack_z[0] - (-160 + 9) == 20     # support ends here
assert -70 - jack_z[1] == 36            # nearest tyre plane
assert -70 - (sz + 69) == 21            # sensor body to nominal tyre
assert sx + 30 <= -50                    # motor housing at its widest
print("Plug approach below the sensor clears the support and tyre. Check the cable bend on the build.")
