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
from steps import FRAMES, GUIDE as generated, PARTS, PLAN, ROWS, leads, positioned
from step_plan import assembly_lines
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
        158: {1, 156}, 160: {1, 156}, 162: {1, 156},
        159: {1, 157}, 161: {1, 157}, 163: {1, 157},
        165: {156, 157, 164, 66, 167, 168, 171, 172, 173, 186, 187, 188},
        166: {156, 157, 164, 66, 169, 170, 171, 172, 173, 177, 178, 179},
        189: {177, 193, 186}, 190: {178, 193, 187},
        191: {179, 180, 188}, 192: {179, 180, 188}, 183: {180, 106},
        184: {177, 106}, 155: {178, 106}, 104: {112, 195}, 105: {112, 195}, 131: {112, 195},
        194: {106, 195, 185}, 200: {106, 196},
        198: {106, 202, 185}, 201: {196, 202, 185},
    }
    for pin, holes in required.items():
        if targets.get(pin) != holes:
            raise ValueError(f"Check part {pin} against {holes}")
    # The outboard bearing is a round hole in a fixed beam, a stud beyond
    # the crank. The axle must engage the short end, not the long-arm cross.
    if (PARTS[185][0] != "32523" or PARTS[195][0] != "32271"
            or set(PLAN["flagDrive"]["fixed"]) != {196, 200, 198, 202, 201, 185}):
        raise ValueError("Check the stationary bearing and moving flag parts")
    # Both friction pins present their long ends to the two overlapping beams.
    for key, z in ((198, -260), (201, -240)):
        name, _, pose = PARTS[key]
        if name != "6558" or not np.allclose(placed(lib.pin_axis(name + ".dat"), pose),
                                              [[70, 0, z], [130, 0, z]], atol=1):
            raise ValueError(f"Check the long end of support pin {key}")
    if PARTS[202][0] != "32523" or PARTS[200][0] != "43093" or PARTS[200][2][2, 0] != 1:
        raise ValueError("Fit the three-hole link and orient the short axle pin")
    crank = PARTS[195][2]
    if not np.allclose(crank @ [32, 0, 144, 1], [100, 0, -280, 1]):
        raise ValueError("Drive the short bent end of the arm")
    if not np.allclose(PARTS[194][2][:3, 1], crank[:3, :3] @ [-.6, 0, .8]):
        raise ValueError("Align the axle with the angled cross")
    # Axle limits in LDraw units include the small bevels at each end.
    for key, axis, ends in [(28, 0, [-210, -90]), (38, 0, [90, 210]),
                            (73, 0, [-150, -110]), (96, 0, [-30, 30]), (138, 0, [110, 150]),
                            (194, 0, [70, 130]), (201, 0, [70, 130]), (198, 0, [70, 130])]:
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
    # Test the chassis with the motor and its mounting pins still on the bench.
    # A round hole can slide along a frictionless axle and rotate about it.
    # Neither permits lifting both ball-holder holes across the two axles.
    chassis = stages["right-rail"].assembled
    if 106 in chassis or not {1, 66, 67, 156, 157, 164, 165, 166} <= set(chassis):
        raise ValueError("Complete the caster before fitting the motor")
    if PARTS[164][0] != "64179" or PARTS[66][0] != "92911":
        raise ValueError("Fit the ball holder inside a single 5 × 7 frame")
    if not np.allclose(PARTS[67][2][:3, 3], [0, 120, -220]):
        raise ValueError("Check the steel ball position")
    for rail, pins in ((156, (158, 162, 160)), (157, (159, 163, 161))):
        if PARTS[rail][0] != "32009" or not set(pins) <= set(chassis):
            raise ValueError("Check both one-piece side arms")
        for pin, y in zip(pins, (0, 20, 40)):
            part, _, m = PARTS[pin]
            if (part != ("43093" if y == 0 else "2780") or abs(m[0, 0]) != 1
                    or not np.allclose(m[1:3, 3], [y, -80]) or (y == 0 and m[0, 0]*m[0, 3] < 0)):
                raise ValueError(f"Check side pin {pin} and its direction")
    # Require two separate contacts on the *same* frame, one in each wall.
    bare = [rows[keys.index(key)] for key in chassis]
    bearing = {}
    for pin, hole, _, _, ends in joints(lib, bare):
        if chassis[pin] in (165, 166):
            bearing.setdefault((chassis[pin], chassis[hole]), []).append(np.mean(ends, axis=0)[0])
    for key, z, bushes in ((165, -200, (167, 168)), (166, -240, (169, 170))):
        code, _, m = PARTS[key]
        ends = placed(lib.pin_axis(code + ".dat"), m)
        if code != "3708" or not np.allclose(ends, [[-120, 80, z], [120, 80, z]], atol=1):
            raise ValueError(f"Check transverse axle {key} and its depth")
        for part, x in ((66, [0]), (164, [-60, 60]), (156, [-100]), (157, [100]),
                        (bushes[0], [-115]), (bushes[1], [115])):
            contacts = sorted(bearing.get((key, part), []))
            if len(contacts) != len(x) or not np.allclose(contacts, x):
                raise ValueError(f"Check axle {key} bearing at {part}")
    # Each motor pin is supported by a pair of uprights, one on each axle.
    # Verify both legs and the through pins on the motor-free assembly.
    for x, rear, front, pins in ((20, 177, 186, [189]), (40, 178, 187, [190]),
                                 (80, 179, 188, [191, 192])):
        for axle, post in ((165, front), (166, rear)):
            contacts = bearing.get((axle, post), [])
            if (PARTS[post][0] != "42003" or len(contacts) != 1
                    or not np.isclose(contacts[0], x)):
                raise ValueError(f"Check upright {post} on transverse axle {axle}")
        for pin in pins:
            code, _, m = PARTS[pin]
            y = 40 if pin == 192 else 60
            ends = placed(lib.pin_axis(code + ".dat"), m)
            if (code != "6558" or not (required[pin] | {pin}) <= set(chassis)
                    or not np.allclose(ends, [[x, y, -190], [x, y, -250]], atol=1)):
                raise ValueError(f"Check long pin {pin} through both uprights and the beam")
    # Two low pins and one higher pin hold the motor at three separate points.
    for key, pos in ((184, [20, 40, -250]), (155, [40, 40, -250]), (183, [80, 20, -240])):
        code, _, m = PARTS[key]
        if not np.allclose(m[:3, 3], pos) or (key in (155, 183) and m[2, 0] != -1):
            raise ValueError(f"Check the position and end of motor pin {key}")
    if PARTS[155][0] != "43093" or PARTS[183][0] != "6558":
        raise ValueError("The motor needs one cross end and one long pin")


def check_insertion():
    """Check each separate drop and push, including the partially inserted axles."""
    import audit_geometry as geometry
    geometry.setup(ROOT / "ldraw" / "used-parts.zip")
    stages = {frame.step["id"]: frame for frame in FRAMES}

    def shape(key, offsets):
        code, _, pose = positioned(key, offsets)
        return code, pose

    def sweep(key, pose, fixed, motion):
        code, at = pose
        for target, other in fixed.items():
            overlap = geometry.shared((code, motion @ at), other)
            # Friction ridges compress during insertion. The LDraw rotor is
            # static even when turned to match the angled cross in the flag.
            # Allow those contacts only in their verified sockets. No such
            # allowance applies to the arm sweeping past the fixed bracket.
            contact = (key, target) in {(200, 106), (196, 200), (198, 106), (201, 196),
                                        (202, 198), (202, 201), (185, 198), (185, 201),
                                        (194, 106)}
            if overlap and (not contact or overlap[0] > 50):
                raise ValueError(f"Interference between {key} and {target} during {stage}")

    for stage, tip in (("caster-axles", 50), ("caster-frame", 10), ("caster-cup", -10),
                       ("caster-spacer", -30), ("caster-close", -120)):
        frame = stages[stage]
        if stage != "caster-axles":
            # Lower a single piece or an already pinned bracket before advancing the shafts.
            fixed = {k: shape(k, frame.start_offsets) for k in frame.before}
            (group, move), = frame.pull
            for offset in np.linspace(move, [0, 0, 0], 26):
                for key in group:
                    sweep(key, shape(key, {}), fixed, geometry.shift(*offset))
        fixed = {k: shape(k, {}) for k in frame.assembled if k not in (165, 166)}
        for key in (165, 166):
            code, at = shape(key, frame.end_offsets)
            end = placed(lib.pin_axis(code + ".dat"), at)[:, 0].min()
            if not np.isclose(end, tip, atol=1):
                raise ValueError(f"Check leading end of axle {key} at {stage}")
            start = frame.start_offsets.get(key, [190, 0, 0])[0]
            for x in np.linspace(start, at[0, 3], 11):
                sweep(key, shape(key, {}), fixed, geometry.shift(x, 0, 0))
        print(f"{stage} clears both shafts, tips at {tip} LDU", flush=True)

    # The hub turns with the keyed shaft. The moving beam, pole and pins must
    # clear the stationary motor casing, the whole chassis and either sensor.
    flag = stages["mount-flag"].step["join"]
    fixed = {k: shape(k, {}) for k in PARTS if k not in flag and k != 194}
    centre = PARTS[194][2][:3, 3]
    for stage in ("flag-anchor", "flag-link", "flag-axle", "mount-flag", "hub-beam"):
        frame = stages[stage]
        present = {key: shape(key, {}) for key in frame.before}
        for group, move in frame.pull:
            for offset in np.linspace(move, [0, 0, 0], 1 + int(np.linalg.norm(move) / 2)):
                for key in group:
                    sweep(key, shape(key, {}), present, geometry.shift(*offset))
            present.update({key: shape(key, {}) for key in group})
        print(f"{stage} insertion clear", flush=True)
    stage = "flag-cable"
    for angle in range(-30, 81):
        for key in flag:
            sweep(key, shape(key, {}), fixed, rotation(angle, "x", centre))
    print("Flag clears chassis from 80° back to 30° forward at 1° intervals", flush=True)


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
    flag = [key for key in stages["flag-cable"].before if key not in base and key not in PLAN["flagDrive"]["fixed"]]
    axle = PARTS[PLAN["flagDrive"]["axle"]][2][:3, 3]
    turning = [leads.scene([shape(key, rotation(angle, "x", axle)) for key in flag])
               for angle in range(-30, 81, 5)]
    for side in (28, 38):
        centre = PARTS[side][2][:3, 3]
        wheel = [key for key in stages["mount-wheels"].step["join"] if PARTS[key][2][0, 3] * centre[0] > 0]
        turning += [leads.scene([shape(key, rotation(angle, "x", centre)) for key in wheel])
                    for angle in range(0, 180, 15)]
    # The bracket and both arms are already on the robot when routing the leads.
    # Checking the cable in each moving part's frame avoids duplicating the motor mesh.
    sweeps = []
    for stage in ("flag-motor", "flag-anchor", "flag-link", "flag-axle", "mount-flag", "hub-beam"):
        for keys, move in stages[stage].pull:
            mesh = np.concatenate([shape(key) for key in keys])
            low, high = mesh.min(axis=(0, 1)), mesh.max(axis=(0, 1))
            sweeps.append((stage, leads.scene([mesh]), low, high, np.asarray(move)))
    fitted = {}
    for name, route in PLAN["routes"].items():
        rings, plugs = leads.check(name, route, PARTS, whole)
        for other in turning + list(fitted.values()):
            if leads.gap(other, rings) <= .5:
                raise ValueError(f"Cable {name} touches another cable, a wheel or the flag")
        if name in ("left", "right", "colour", "distance", "second"):
            for stage, view, low, high, move in sweeps:
                if stage == "flag-motor" and name not in ("left", "right"):
                    continue
                # A two-LDU margin includes the half-mm limit and the sampling interval.
                for delta in np.linspace(move, np.zeros(3), 1 + int(np.ceil(2 * np.linalg.norm(move)))):
                    local = rings - delta
                    near = np.flatnonzero(((local.max(1) >= low - 2) & (local.min(1) <= high + 2)).all(1))
                    if len(near) and leads.gap(view, local[max(0, near[0]-6):near[-1]+7]) <= .5:
                        raise ValueError(f"{stage} hits cable {name} at offset {delta}")
            print(f"Rear assembly clears {name} throughout insertion")
        fitted[name] = leads.scene(leads.solids(rings, plugs))


def replay_insertion(folder, frames, report):
    """Static LDraw puts shafts all the way in on their first appearance.
    Replay any affected insertions against the actual preceding assembly.
    The separate sweep above also checks the pushes after each piece goes in.
    """
    for result in report["checks"]:
        if result["status"] == "SKIP":
            raise ValueError(f"Missing routine check: {result['check']}")
        for finding in result["findings"]:
            number = finding["step"]
            if result["check"] == "insertion" and number and frames[number - 1].start_offsets:
                frame, previous = frames[number - 1], frames[number - 2]
                if set(frame.before) != set(previous.assembled):
                    raise ValueError("Staged insertion must continue the previous assembly")
                lines = list(assembly_lines(previous, ROWS, []))
                lines.append("0 STEP")
                lines.extend(ROWS[k] for k in frame.step["refs"] + frame.step.get("join", []))
                snapshot = folder / "snapshot"
                snapshot.mkdir(exist_ok=True)
                path = snapshot / f"stage-{number}.ldr"
                path.write_text("\n".join(lines) + "\n", encoding="utf8")
                # This is a motion snapshot. Only check the new movement here.
                # The complete model above supplies the final joints and trays.
                rerun = snapshot / "result.json"
                process = subprocess.run([sys.executable, str(TOOLS / "routine.py"), str(path),
                                          "--json", str(rerun)], stdout=subprocess.PIPE)
                if process.returncode not in (0, 1):
                    process.check_returncode()
                checks = json.loads(rerun.read_text(encoding="utf8"))["checks"]
                insertion = next(c for c in checks if c["check"] == "insertion")
                issues = [f for f in insertion["findings"] if f["step"] == 2]
                if insertion["status"] == "SKIP" or issues:
                    raise ValueError(f"Check staged insertion at {number}: {issues}")
                print(f"Rechecked step {number} with the axles at their previous depth: clear", flush=True)
            elif finding["level"] == "FAULT":
                raise ValueError(f"Routine check failed: {finding}")


def check_build(reader, options, routine):
    model, steps, frames = [], [], []
    used, leads = Counter(), Counter()
    for number, (frame, saved) in enumerate(zip(FRAMES, reader["steps"], strict=True), 1):
        if frame.step.get("optional", 0) not in options:
            continue
        frames.append(frame)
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
    if (sum(used.values()) != 114 + sensor * 6 + flag * 28
            or count_guide.short(used, [("45544", 1)]) != ({"95650": 1} if sensor else {})
            or leads != {35: 1 + sensor, 25: 3 + flag}):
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
            results = folder / "report.json"
            run = subprocess.run([sys.executable, str(TOOLS / "routine.py"), str(folder / "model.ldr"),
                                  "--json", str(results)])
            if run.returncode not in (0, 1):
                run.check_returncode()
            replay_insertion(folder, frames, json.loads(results.read_text(encoding="utf8")))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--routine", action="store_true")
    args = parser.parse_args()
    reader = json.loads((GUIDE / "model.json").read_text(encoding="utf8"))
    if generated != reader:
        raise ValueError("Regenerate the reader from plan.json")
    check_joints()
    check_insertion()
    check_cables()
    for choices in ([0], [0, 1], [0, 2], [0, 1, 2]):
        check_build(reader, choices, args.routine)
