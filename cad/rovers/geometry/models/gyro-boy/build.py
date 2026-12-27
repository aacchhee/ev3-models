"""Generate the Gyro Boy model and build chapters offline. See CREDITS.md."""
from math import dist
from pathlib import Path

import sys
sys.path[:0] = [str(Path(__file__).resolve().parents[i]) for i in (1, 4)]
from step_plan import load
import home_steps
from home_steps import Build

MANUAL = ("https://assets.education.lego.com/v3/assets/blt293eea581807678a/"
          "blt9b683d3a8c4c4078/5f8801eba0ee6b216678e013/"
          "ev3-model-core-set-gyro-boy.pdf?locale=en-us")
INTRO = ("Start with loose parts from 45544 and its rechargeable pack. Reserve four 25 cm, "
         "two 35 cm and one 50 cm cable. Work with the EV3 off and support the body throughout. "
         "Build the separate stand first. New parts appear in colour, earlier parts in pale grey. "
         "Each list gives LDraw IDs. L counts holes on a beam or studs along an axle. "
         "Follow each linked LEGO drawing for the insertion order and cable paths.")


def check_fasteners(rows):
    """Sample one centre per stud of selected straight fasteners in this pose."""
    lengths = {
        "3673": 2, "2780": 2, "43093": 2, "3749": 2, "32054": 3, "6558": 3,
        "87083": 4, "3705": 4, "4519": 3, "32062": 2, "32073": 5,
        "44294": 7, "55013": 8, "60485": 9,
    }
    points = []
    contacts = 0
    for line in rows:
        if not line.startswith("1 "):
            continue
        fields = line.split()
        part = fields[-1].removesuffix(".dat")
        if part not in lengths:
            continue
        length = lengths[part]
        centre = home_steps.Vec(*map(float, fields[2:5])) * .05
        axis = home_steps.Vec(*map(float, fields[5:14:3]))
        for k in range(length):
            pos = centre + axis * (k - (length - 1) / 2)
            for old, index, other, direction in points:
                if dist(pos, other) >= .7:
                    continue
                # Steps 16 and 25 insert axles into the bush ends of stop pins.
                pair = {old: index, part: k}
                if (pair.get("32054") == 0 and
                        (pair.get("43093") == 1 or pair.get("4519") in (0, 2)) and
                        dist(pos, other) < 1e-6 and dist(axis.cross(direction), (0, 0, 0)) < 1e-6):
                    contacts += 1
                    continue
                raise ValueError(f"Check {part} against {old} near {pos}")
            points.append((part, k, pos, axis))
    if contacts != 8:
        raise ValueError(f"Expected eight axle ends in stop bushes, found {contacts}")


def main():
    plan, rows, frames = load(Path(__file__).parent)
    book = Build(__file__, kit=45544, title="Gyro Boy", manual=MANUAL, intro=INTRO)
    for number, frame in enumerate(frames, 1):
        step = frame.step
        key = step["id"]
        if key in plan["chapters"]:
            book.chapter("|".join(plan["chapters"][key]))
        first = next((i for i, f in enumerate(frames, 1)
                      if f.step["refs"][0] not in step.get("away", [])))
        book.step(plan["pages"][key], "|".join(t[0] for t in step["text"]),
                  eye=step["eye"], start=first)
        for i in step["refs"]:
            book.rows.extend([f"0 !BRICKSTUDIO ID {i}", rows[i]])
    check_fasteners(book.rows)
    book.finish()
    from checks import verify
    verify(Path(__file__).with_name("model.ldr"))
    from manual import write
    write(book)


if __name__ == "__main__":
    main()
