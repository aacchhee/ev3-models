"""Travel of the arm and the clip from the exported positions, in LDU (0.4 mm). Side view, no load, no leads."""
import json
from math import cos, hypot, radians, sin, tan
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def at(part):
    return {tuple(row[2]) for row in rows if row[0] == str(part)}


assert at(95658) == {(0, -320, -100)} and at(95648) == {(0, -100, 160)} and at(95652) == {(0, -660, 140)}
assert {(-60, -320, 20), (60, -320, 20)} <= at(32278)
bar = 260                                       # hub to the front bar of the window, 10 half height
button, face = 320 - 180, 660 - 320 - 89.55     # below and above the hub


def down(a):
    """(underside of the front bar below the hub, its distance to the front) with the arm a degrees down"""
    return bar*sin(radians(a)) + 10*cos(radians(a)), bar*cos(radians(a)) - 100


press = next(a/10 for a in range(600) if down(a/10)[0] >= button)
assert 110 < down(press)[1] < 130               # straight above the button at z = 120
# The arm swings past the upper sensor: its front corners against the nearest corner of the sensor's box at z = 71.
reach, gap = hypot(270, 10), hypot(100 + 71, face) - hypot(270, 10)
assert gap > 25
# The eyes sit at x = -40 and 40, z = 100, radius 16. Rays within 10 degrees stay clear of the upright arm (front face at z = -90).
assert 100 - 16 - (button + face)*tan(radians(10)) > -90 + 90
mm = [(down(press)[0] - down(press - d)[0])*.4/d for d in (10, 20, 30, 40)]
room = (down(press)[0] - down(press - 45)[0])*.4
assert max(abs(m - 1.7) for m in mm) < .1 and room > 60
assert (button + face)*.4 - 60 > 30             # the ultrasonic sensor needs 3 cm above a sample 6 cm high
# Clip: the lever turns about x = 100, z = 140, the fixed beam ends at x = 230 and z = 110.
assert (180, -40, 140) in at(40490) and (160, -40, 100) in at(32524) and (180, -20, 160) in at(6558)
shut = next(a/10 for a in range(300) if 30 - 120*sin(radians(a/10)) - 9*cos(radians(a/10)) <= 0)
print(f"Button after {press:.1f} degrees down. The arm passes the upper sensor with {gap*.4:.0f} mm to spare. "
      f"The sensor is {(button + face)*.4:.0f} mm above the button. "
      f"{min(mm):.2f} to {max(mm):.2f} mm per degree, {room:.0f} mm free above the button after 45 degrees. "
      f"Clip shuts after {shut:.1f} degrees")
