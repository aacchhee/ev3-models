"""Tilt of the sensor and the numbers in the text from the exported positions, in LDU (0.4 mm). No load, no leads."""
import json
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def at(part):
    return {tuple(row[2]) for row in rows if row[0] == str(part)}


floor = 70                                      # underside of the tyres and of the red beams
assert at(41897) == {(-210, 0, 0), (210, 0, 0)} and {y for _, y, _ in at(32523)} == {floor - 10}
(x, y, z), = at(95652)                          # cross hole in the sensor rib
assert (x, y, z) == (-230, -240, -40)
eyes, face, half = 40, 89.55, 69                # above the hole, in front of it, half width of the sensor
ahead, height = z + face, floor - (y - eyes)    # looking forward
top, behind = floor - (y - face), -(z - eyes)   # looking up
assert abs(2*ahead*.04 - 4) < .05 and abs(top*.04 - 16) < .05 and abs(height*.04 - 14) < .05
bridge = 150                                    # end of the white 15L beams
assert -x - half > bridge + 10                  # the sensor turns beside them at any angle
assert y + face < -100                          # and above the motors, wheels and EV3
# Axle stops: grey bush between the post and the motor, half bush inside each motor hub.
assert (-80, y, z) in at(3713) and {(-105, 0, 0), (105, 0, 0)} <= at("32123a")
print(f"Eyes {height*.4:.0f} mm above the floor, face {ahead*.4:.1f} mm ahead of the wheel axle. "
      f"Looking up: face {top*.4:.1f} mm above the floor, eyes {behind*.4:.0f} mm behind the axle. "
      f"Sideways gap to the bridge {(-x - half - bridge)*.4:.1f} mm")
