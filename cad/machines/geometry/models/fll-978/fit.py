"""Sweep of both clock hands from the exported positions, in LDU (0.4 mm). No load, no leads."""
import json
from pathlib import Path

rows = json.loads(Path(__file__).with_name("transforms.json").read_text("utf8"))


def at(part):
    return {tuple(row[2]) for row in rows if row[0] == str(part)}


# Both motors turn about the line x = y = 0. The short hand has its centre at x = 20, the long one at y = -40.
assert at(95658) == {(0, 0, -80), (0, 0, 80)}
assert (20, 0, -20) in at(32316) and at(32524) == {(0, -40, 20)}
short, long = 20 + 50, 40 + 70                  # hub to the round end
planes = {"short": (-30, -10), "long": (10, 30)}
assert planes["short"][1] < planes["long"][0]   # 20 LDU between the hands
inner = 160 - 10                                # flat side of the dial
assert max(short, long) < inner
# Lowest reach of a hand against the axle, its bushes and the top of the EV3.
axle = 160 - 12
top = 220 - 19
assert at("95646c01") == {(80, 220, 0)} and long < axle < top
# Rotation matrices: both motors sit the same way round, so equal signs turn both hands the same way.
# Positive speed turns the hub about local -x, which is world +z here: right goes to down, clockwise from the front.
turns = {tuple(row[3]) for row in rows if row[0] == "95658"}
assert len(turns) == 1 and [-v for v in turns.pop()[0::3]] == [0, 0, 1]
print(f"Hands reach {short} and {long}, dial opening {inner}, bushes below {axle}. "
      f"Gap between hands {planes['long'][0] - planes['short'][1]}. Motor to hand 1:1, both the same way round.")
