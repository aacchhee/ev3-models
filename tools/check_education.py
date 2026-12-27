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
            if sid in names or step.get("optional", 0) != option:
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
            if tray != expected:
                raise ValueError((key, number, sid, "tray", tray - expected, expected - tray))
        print(label, len(frames), "steps,", len(parts), "pieces,", seats, "stop contacts")
    if number != len(guide["steps"]):
        raise ValueError((key, "extra steps"))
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
