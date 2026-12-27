"""Travel of the parallel arms from the exported positions, in LDU (0.4 mm). Plain geometry, no load."""
import json
from math import cos, radians, sin
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def at(part):
    return {tuple(row[2]) for row in rows if row[0] == str(part)}


hub, bearing = (0, -100), (60, -60)
assert (160, 0, -100) in at(95658) and (160, 60, -60) in at(44294)
assert at(41239) == {(x, y, z) for x in (120, 200) for y, z in ((0, -200), (60, -160))}
assert at(3673) == {(x, y, z) for x in (130, 190) for y, z in ((0, -320), (60, -280))}
# Both links are 220 long and both ends are offset by the same (60, 40): a parallelogram, so the cup keeps its angle.
assert (0 - hub[0], -320 - hub[1]) == (60 - bearing[0], -280 - bearing[1]) == (0, -220)

table = 110                                     # underside of the two feet
assert {row[2][1] for row in rows if row[0] in ("32278", "32524") and abs(row[2][2]) == 120} == {table - 10}


def gap(a):
    """Between the edges of the upper and lower arm. A beam is 18 wide."""
    return 60*cos(radians(a)) - 40*sin(radians(a)) - 18


def height(a):
    """Lower arm tip above the table."""
    return table - (60 - 220*sin(radians(a)) + 9)


down = next(a/10 for a in range(0, -200, -1) if height(a/10) < 0)
up = next(a/10 for a in range(0, 900) if gap(a/10) < 0)
assert down < -10 and up > 41 and up - down > 45
print(f"Table at {down:.1f} degrees, arms touch at {up:.1f}, travel {up - down:.1f}, rise {.4*220*(sin(radians(up)) - sin(radians(down))):.0f} mm")
