"""Cross-check the 45544 reader against identified LDraw placements, one step at a time.

Run python tools/check_education.py [driving-base color-sorter gyro-boy].
Runs each model's fit and reader checks. Follow the CAD notes for full mesh,
insertion and rendering checks.
"""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "cad"), str(ROOT / "tools/routine-check")]
import step_plan
from count_guide import norm, short

MODELS = ("driving-base", "color-sorter", "gyro-boy")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def collar_check(rows, frames):
    """Compare the drawn motion of each pin with the side of the bore it seats against."""
    import numpy as np
    sys.path.insert(0, str(ROOT / "cad/variants"))
    import assembly
    from pull import joints
    from connections import reference

    # Local X of the shoulder that cannot pass through a beam.
    stops = {"2780": 0, "3673": 0, "3749": -1, "43093": -1,
             "55013": 79, "87083": 39, "6587": 29,
             "32054": -10, "87082": 0, "6558": -10, "32556": -10, "32556a": -10}
    ids = list(rows)
    parts = []
    for line in rows.values():
        f = line.split()
        name, m = reference(f)
        parts.append((name[:-4], int(f[1]), m[:3, 3], m[:3, :3]))
    seats = []
    for i, j, _, _, hole in joints(assembly.lib, parts):
        part, _, centre, rotation = parts[i]
        if part in stops:
            axis = rotation[:, 0]
            collar = centre + axis * stops[part]
            seats.append((ids[i], ids[j], axis, (np.mean(hole, axis=0) - collar) @ axis))
    n = 0
    for frame in frames:
        offsets = {ref: np.array(delta) for group, delta in frame.pull for ref in group}
        groups = {ref: n for n, (group, _) in enumerate(frame.pull) for ref in group}
        present = set(frame.assembled)
        for pin, socket, axis, side in seats:
            if pin not in present or socket not in present:
                continue
            delta = offsets.get(pin, 0) - offsets.get(socket, 0)
            if not np.any(delta):
                if groups.get(pin) != groups.get(socket):
                    raise ValueError((frame.step["id"], pin, socket, "zero insertion"))
                continue
            advance = delta @ axis
            if abs(advance) < .9998 * np.linalg.norm(delta):
                raise ValueError((frame.step['id'], pin, socket, 'off-axis insertion'))
            n += 1
            if side * advance > 0:
                raise ValueError((frame.step['id'], pin, socket, 'pin collar crosses the receiver'))
    return n


def check_leads(label, plan):
    # First use, length in centimetres and quantity. Equal totals can
    # conceal a swap between the short sensor and long drive leads.
    needed = {
        "driving-base": {"left-cable": [35, 1], "right-cable": [35, 1]},
        "color-down": {"color-down-plug": [25, 1]},
        "color-front": {"color-front-plug": [25, 1]},
        "touch": {"touch-plug": [25, 1]},
        "ultrasonic": {"ultrasonic-under": [25, 1]},
        "gyro": {"gyro-plug": [50, 1]},
        "medium": {"medium-plug": [25, 1]},
        "cuboid": {},
        "color-sorter": {"socket-one": [35, 1], "socket-three": [25, 1],
                         "drive-wire": [50, 1], "feeder-wire": [35, 1]},
        "gyro-boy": {"gyro-lead": [25, 1], "touch-lead": [25, 1],
                     "right-drive": [25, 1], "left-drive": [25, 1],
                     "sensor-leads": [35, 2], "arm-lead": [50, 1]},
    }
    steps = {s["id"]: s for s in plan["steps"]}
    actual = plan.get("leadTrays", {})
    if actual != needed[label] or any(steps[name]["refs"] for name in actual):
        raise ValueError((label, actual, "check lead steps, lengths and quantities"))


def check(key, checks):
    robot = ROOT / "robots" / key
    folder = (ROOT / read(robot / "robot.json")["model"]).parent
    profile = read(robot / "profile.json")
    guide = read(robot / "guide/model.json")
    spec, = profile["profiles"]
    if any(guide[k] != spec[k] for k in ("ports", "optional", "lesson")) or int(guide["kit"]) != 45544:
        raise ValueError((key, "wiring or kit"))
    modules = guide.get("modules", [])
    if set(modules) != set(profile.get("modules", {})):
        raise ValueError((key, "module sources"))
    number, seen, names, base = 0, set(), set(), []
    for option, label in enumerate([key, *modules]):
        plan, parts, frames = step_plan.load(folder / label if option else folder)
        check_leads(label, plan)
        if not option:
            chassis, chassis_parts = plan, parts
        if option and label != "cuboid":
            # Include the seated drive base only when the module reaches it.
            combined = {**chassis_parts, **parts}
            full = {"steps": chassis["steps"] + plan["steps"],
                    "routes": {**chassis["routes"], **plan["routes"]}}
            mounted = step_plan.resolve(full, set(combined))[len(chassis["steps"]):]
            collars = collar_check(combined, mounted)
        else:
            collars = collar_check(parts, frames)
        if seen.intersection(parts):
            raise ValueError((label, "reused part IDs"))
        seen.update(parts)
        rows, inventory = [], Counter()
        for raw in parts.values():
            fields = raw.split()
            xyz = list(map(float, fields[2:14]))
            rows.append([fields[14][:-4], int(fields[1]), xyz[:3], xyz[3:]])
            inventory[norm(fields[14])] += 1
        missing = short(inventory, [("45544", 1)])
        if missing:
            raise ValueError((label, "kit shortage", missing))
        if not option:
            base = rows
        scene = base + rows if option and label != "cuboid" else rows
        if len({(p, *xyz, *rot) for p, _, xyz, rot in scene}) != len(scene):
            raise ValueError((label, "duplicate placement"))
        _, seats, hits = checks.check_samples(scene)
        if hits or seats != {"gyro-boy": 8, "color-sorter": 10}.get(label, 0):
            raise ValueError((label, "check shafts", seats, hits))
        checks.check_sleeves(scene)
        pages = plan.get("sourcePages") or plan["pages"]
        for frame in frames:
            action = frame.step
            sid = action["id"]
            step = guide["steps"][number]
            number += 1
            # The base of a guide can end with an optional section of its own, such as changing the batteries.
            if sid in names or step.get("optional", 0) != (option or action.get("optional", 0)):
                raise ValueError((key, number, sid, "ID or branch"))
            names.add(sid)
            page = int(re.search(r"\d+", str(pages[sid]))[0])
            if step["page"] != page or step["text"] != ["\n".join(t) for t in action["text"]]:
                raise ValueError((key, number, sid, "caption or manual page"))
            tray = Counter()
            for entry in step["parts"].split():
                code, quantity = entry.split(":")
                tray[code] += int(quantity)
            expected = Counter()
            for ref in action["refs"]:
                fields = parts[ref].split()
                expected[f"{fields[14][:-4]}-{fields[1]}"] += 1
            # A pack inside the EV3 part and the loose leads belong in the tray but are not separate model parts.
            for entry in plan.get("trayExtras", {}).get(sid, "").split():
                code, quantity = entry.split(":")
                expected[code] += int(quantity)
            if tray != expected:
                raise ValueError((key, number, sid, "tray", tray - expected, expected - tray))
        print(label, len(frames), "steps,", len(parts), "pieces,", seats, "stop contacts,", collars, "pin approaches")
    # A last section, such as Change the batteries, takes the base apart. It adds no part.
    rest = guide["steps"][number:]
    if any(step["parts"] or step.get("optional") != len(modules) + 1 for step in rest):
        raise ValueError((key, "extra steps"))
    if modules and len(guide["extra"]) != len(modules) + bool(rest):
        raise ValueError((key, "section headings"))
    recipes = {
        "driving-base": [("generate.py", "--check"), ("fit.py",)],
        "color-sorter": [("verify.py",)],
        "gyro-boy": [("build.py", "--check", "--routine-inputs")],
    }
    for script, *args in recipes[key]:
        subprocess.run([sys.executable, "-B", str(folder / script), *args], cwd=ROOT, check=True)


def main(args):
    import importlib.util
    path = ROOT / "cad/education/geometry/models"
    sys.path.insert(0, str(path))
    spec = importlib.util.spec_from_file_location("check_lego", path / "check_lego.py")
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    for model in args or MODELS:
        if model not in MODELS:
            raise SystemExit(f"Choose from {MODELS}")
        check(model, checks)


if __name__ == "__main__":
    main(sys.argv[1:])
