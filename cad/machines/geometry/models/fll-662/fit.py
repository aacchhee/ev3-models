"""Travel of the rocker and the motor arm from the exported positions, in LDU (0.4 mm). Side view, no load."""
import json
from math import cos, radians, sin
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def at(part):
    return {tuple(row[2]) for row in rows if row[0] == str(part)}


assert (0, 0, 0) in at(95658) and (0, 60, -100) in at(95648)
assert (0, -60, -200) in at(44294) and (0, -140, 0) in at(32073)
assert {(-20, -60, -160), (20, -60, -160)} == at(41239)
reach = 140                                     # hub to roller
tail = 160                                      # pivot to the last hole of the rocker
button = 180                                    # front face of the button, -z


def above(arm, rocker):
    """(distance of the roller centre above the rocker centre line, distance along it). Arm 90 = straight up."""
    up, back = reach*sin(radians(arm)) - 60, 200 - reach*cos(radians(arm))
    b = radians(rocker)
    return up*cos(b) - back*sin(b), back*cos(b) + up*sin(b)


# Button: the white arm is 9 thick behind its centre and hangs 80 below the pivot. The button stands out 10.
touch = next(b/10 for b in range(400) if 80*sin(radians(b/10)) + 9/cos(radians(b/10)) >= 200 - button)
full = next(b/10 for b in range(400) if 80*sin(radians(b/10)) + 9/cos(radians(b/10)) >= 200 - button + 10)
# The pressed rocker never blocks the arm on its way down: the roller meets the top of the tail, not its end.
meet = next(a/10 for a in range(900, 0, -1) if above(a/10, full)[0] < 9 + 10)
assert 0 < above(meet, full)[1] < tail
# After 60 degrees the rocker has let go of the button. The rocker lies on the sensor at -19 degrees.
let_go = next(b/10 for b in range(200, -300, -1) if above(30, b/10)[0] >= 9 + 10)
stop = next(a/10 for a in range(900, 0, -1) if above(a/10, -19)[0] < 9 + 10)
assert let_go < touch - 10 and 90 - stop > 65
print(f"Button touched at {touch:.1f}, fully in at {full:.1f}. Arm meets the pressed rocker after {90 - meet:.1f}, "
      f"rocker at {let_go:.1f} after 60, arm stops at the resting rocker after {90 - stop:.1f} degrees")
