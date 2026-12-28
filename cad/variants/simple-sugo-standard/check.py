"""Verify the four Standard builds. Use --routine for the full geometry and guide checks."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / "tools" / "routine-check"
GUIDE = ROOT / "robots" / HERE.name / "guide"
sys.path.extend([str(HERE.parent), str(TOOLS)])
from assembly import lib, placed, rotation
from pull import joints
from steps import FRAMES, GUIDE as generated, PARTS, PLAN, ROWS, leads
import count_guide


def check_joints():
    # Draw one wheel, but export both loose wheels throughout the build.
    stages = {frame.step["id"]: frame for frame in FRAMES}
    pair = set()
    for name in ("tyres", "wheel-axles", "wheel-discs", "wheel-blue-pins"):
        pair.update(stages[name].step["refs"])
        if set(stages[name].assembled) != pair:
            raise ValueError(f"Check both wheel assemblies at {name}")
    if pair != set(stages["mount-wheels"].step["join"]):
        raise ValueError("Mount both completed wheels")
    keys = list(PARTS)
    rows = [[part, colour, m[:3, 3], m[:3, :3]] for part, colour, m in PARTS.values()]
    targets = {}
    for pin, hole, _, _, _ in joints(lib, rows):
        targets.setdefault(keys[pin], set()).add(keys[hole])
    required = {
        28: {10, 26, 33}, 34: {10, 26, 33}, 35: {10, 26, 33},
        38: {11, 36, 43}, 44: {11, 36, 43}, 45: {11, 36, 43},
        73: {70, 72}, 96: {95, 97, 99}, 138: {135, 137},
        107: {62, 108}, 109: {106, 110}, 111: {108, 110},
        129: {103, 106, 112, 130, 132}, 131: {112, 130},
    }
    for pin, holes in required.items():
        if targets.get(pin) != holes:
            raise ValueError(f"Check part {pin} against {holes}")
    # Axle limits in LDraw units include the small bevels at each end.
    for key, axis, ends in [(28, 0, [-210, -90]), (38, 0, [90, 210]),
                            (73, 0, [-150, -110]), (96, 0, [-30, 30]), (138, 0, [110, 150]),
                            (111, 1, [10, 70]), (129, 0, [70, 170])]:
        part, _, m = PARTS[key]
        installed = placed(lib.pin_axis(part + ".dat"), m)
        if not np.allclose(sorted(installed[:, axis]), ends, atol=1):
            raise ValueError(f"Wrong insertion depth for axle {key}")
    for axle, blue in ((28, (34, 35)), (38, (44, 45))):
        for pin, delta in zip(blue, (-20, 20)):
            code, _, transform = PARTS[pin]
            # The short end stays one stud out of the disc to engage the hub.
            # Each pin points from the centre of the robot towards the outside.
            ends = placed(lib.pin_axis(code + ".dat"), transform)
            side = np.sign(PARTS[axle][2][0, 3])
            if code != "6558" or not np.allclose(side * ends[:, 0], [130, 190], atol=1):
                raise ValueError(f"Check the long end of wheel pin {pin}")
            offset = transform[1:3, 3] - PARTS[axle][2][1:3, 3]
            if not np.allclose(offset, [delta, 0]):
                raise ValueError(f"Wheel pin {pin} must align with the axle cross")
    if not np.isclose(abs(PARTS[109][2][0, 3] - PARTS[103][2][0, 3]), 80):
        raise ValueError("Check the support pin beneath the medium motor")


def check_cables():
    """Flat cables with both plugs: length, bends, distance to the parts, each other and what turns."""
    import draw

    def shape(key, turn=np.eye(4)):
        name, _, at = PARTS[key]
        return placed(draw.coloured(name + ".dat")[0], turn @ at)

    # The EV3 with its battery cover.
    pack = placed(draw.coloured("95646c01.dat")[0], PARTS[1][2])
    whole = leads.scene([shape(key) for key in PARTS] + [pack])
    stages = {frame.step["id"]: frame for frame in FRAMES}
    base = PLAN["cover"]["refs"]
    flag = [key for key in stages["flag-cable"].before if key not in base]
    axle = PARTS[PLAN["flagDrive"]["axle"]][2][:3, 3]
    turning = [leads.scene([shape(key, rotation(angle, "x", axle)) for key in flag])
               for angle in range(-30, 81, 5)]
    for side in (28, 38):
        centre = PARTS[side][2][:3, 3]
        wheel = [key for key in stages["mount-wheels"].step["join"] if PARTS[key][2][0, 3] * centre[0] > 0]
        turning += [leads.scene([shape(key, rotation(angle, "x", centre)) for key in wheel])
                    for angle in range(0, 180, 15)]
    # The side approach in step 29 must clear both leads at every position.
    # Sample at half-LDU intervals, including the turn onto the pin.
    approach = PLAN["drawing"]["support-pin"]["approach"]
    move, target = (np.asarray(approach[k]) for k in ("move", "target"))
    pin, block = stages["support-pin"].step["refs"]
    zero = np.zeros(3)
    paths = [(pin, target, zero), (block, move, target), (block, target, zero)]
    sweeps = []
    for key, start, stop in paths:
        mesh = shape(key)
        steps = int(np.ceil(2 * np.linalg.norm(start - stop)))
        sweeps.append(leads.scene([mesh + delta for delta in np.linspace(start, stop, steps + 1)]))
    fitted = {}
    for name, route in PLAN["routes"].items():
        rings, plugs = leads.check(name, route, PARTS, whole)
        for other in turning + list(fitted.values()):
            if leads.gap(other, rings) <= .5:
                raise ValueError(f"Cable {name} touches another cable, a wheel or the flag")
        if name in ("left", "right"):
            clearance = min(leads.gap(sweep, rings) for sweep in sweeps)
            print(f"Support entry past {name}: {clearance:.2f} mm")
            if clearance <= .5:
                raise ValueError(f"Check the path of the support past {name}")
        fitted[name] = leads.scene(leads.solids(rings, plugs))


def check_build(reader, options, routine):
    model, steps = [], []
    used, leads = Counter(), Counter()
    for number, (frame, saved) in enumerate(zip(FRAMES, reader["steps"], strict=True), 1):
        if frame.step.get("optional", 0) not in options:
            continue
        if steps:
            model.append("0 STEP")
        ids = frame.step["refs"]
        model.extend(ROWS[k] for k in ids)
        tray = {name: int(n) for name, n in (token.split(":") for token in saved["parts"].split())}
        if tray != Counter(f"{PARTS[k][0]}-{PARTS[k][1]}" for k in ids):
            raise ValueError(f"Check tray {number}")
        used.update(count_guide.norm(PARTS[k][0]) for k in ids)
        tags = list(frame.step.get("tags", []))
        if socket := PLAN.get("drawing", {}).get(frame.step["id"], {}).get("socket"):
            tags.append(socket["tag"])
        labels = Counter(x[-1] for x in tags)
        for key in frame.step.get("routes", []):
            route = PLAN["routes"][key]
            if route["colour"] in labels:
                names = {x[0] for x in tags if x[-1] == route["colour"]}
                if labels.pop(route["colour"]) != 2 or len(names) != 1:
                    raise ValueError(f"Check both plugs at step {number}")
                leads[route["cm"]] += 1
        if labels:
            raise ValueError(f"Unmatched cable label at step {number}")
        steps.append(dict(text=saved["text"], parts=tray, pictures=[f"{number}.webp"]))
    sensor, flag = 1 in options, 2 in options
    if (sum(used.values()) != 111 + sensor * 6 + flag * 21
            or count_guide.short(used, [("45544", 1)]) != ({"95650": 1} if sensor else {})
            or leads != {35: 2, 25: 2 + sensor + flag}):
        raise ValueError(f"Unexpected parts or cable count for options {options}")
    print(f"Sensor {sensor}, flag {flag}: {len(steps)} steps, {sum(used.values())} pieces, "
          f"{sum(leads.values())} cables", flush=True)
    if routine:
        # Stock above is checked against one set, allowing exactly one additional colour sensor.
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            # Keep the cover and omitted options out of this path's picture inventory.
            for step in steps:
                name = step["pictures"][0]
                copyfile(GUIDE / name, folder / name)
            (folder / "model.ldr").write_text("\n".join(model) + "\n", encoding="utf8")
            (folder / "reader.json").write_text(json.dumps({
                "kit": "45544x2" if sensor else "45544", "steps": steps,
            }), encoding="utf8")
            subprocess.run([sys.executable, str(TOOLS / "routine.py"), str(folder / "model.ldr")],
                           check=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--routine", action="store_true")
    args = parser.parse_args()
    reader = json.loads((GUIDE / "model.json").read_text(encoding="utf8"))
    if generated != reader:
        raise ValueError("Regenerate the reader from plan.json")
    check_joints()
    check_cables()
    for choices in ([0], [0, 1], [0, 2], [0, 1, 2]):
        check_build(reader, choices, args.routine)
