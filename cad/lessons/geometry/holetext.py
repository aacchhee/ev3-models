"""Check the hole numbers in the English step texts against the joints that each step closes.

Usage: python3 -B holetext.py LDRAW_ZIP MODEL...   MODEL is a folder under models/ with author.ldr and plan.json.
A beam counts its holes from either end. "Holes 3 and 5" is right when one beam of the step gets a joint in just these holes.
Prints the lines that fit no part, and with --all the ones that fit too. Bricks, motors and frames count in groups, so look at those by eye.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

from connections import Library, placed
from pull import joints

sys.path.insert(0, str(Path(__file__).resolve().parent/"models"))
WORDS = {w: i for i, w in enumerate(("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth"), 1)}
NUMBER = r"(?:\d+|" + "|".join(WORDS) + "|last)"
LIST = NUMBER + r"(?:(?:, | and |, and | or | to )(?:the )?" + NUMBER + ")*"


def claims(line):
    """Lists of hole numbers in a line: 'holes 3, 5 and 7', 'the first and third holes'."""
    line = re.sub(r"\d+[- ](?:hole|long|by)\S*|\d+L\b|\d+ cm", "", line.lower())
    for found in re.finditer(rf"\bholes? ({LIST})\b|\b({LIST})(?: \w+){{0,2}} holes?\b", line):
        words = re.findall(NUMBER, found[1] or found[2])
        yield found[0], [WORDS.get(w) or (0 if w == "last" else int(w)) for w in words]


def rowsets(library, part):
    """Holes of a part that stand side by side on a straight line, as lists of (start, end)."""
    holes = [np.array(h, float) for h in library.holes(part)]
    lines = []
    for hole in holes:
        middle, axis = hole.mean(0), (hole[1]-hole[0])/np.linalg.norm(hole[1]-hole[0])
        for line in lines:
            if abs(line["axis"] @ axis) > .999 and abs((middle-line["at"]) @ axis) < 1:
                line["all"].append(middle)
                break
        else:
            lines.append({"axis": axis, "at": middle, "all": [middle]})
    result = []
    for line in lines:
        points = np.unique(np.round(line["all"], 1), axis=0)
        used = set()
        for i, a in enumerate(points):  # Every direction with four holes or more 20 LDU apart, bent beams have two.
            for b in points[i+1:]:
                step = b-a
                if abs(np.linalg.norm(step)-20) > .6 or (i, tuple(np.round(step/20, 1))) in used: continue
                run = [a]
                while (d := np.linalg.norm(points-(run[-1]+step), axis=1)).min() < 1: run.append(points[d.argmin()])
                back = a-step
                if np.linalg.norm(points-back, axis=1).min() < 1: continue
                used.add((i, tuple(np.round(step/20, 1))))
                if len(run) > 2: result.append(run)
    return result


def check(library, folder, show):
    from buildsteps import pictures  # noqa: PLC0415
    plan = json.loads((folder/"plan.json").read_text(encoding="utf8"))
    fixed = plan.get("fix", {})
    lines = [line for line in (folder/("author.ldr" if (folder/"author.ldr").is_file() else "model.ldr")).read_text(encoding="utf-8-sig").splitlines() if line.startswith("1 ")]
    for r, (_, line) in fixed.items(): lines[int(r)-1] = line
    lines += [line for _, line in plan.get("add", [])]
    parts = [[(f := line.split())[-1][:-4], int(f[1]), [float(v) for v in f[2:5]], [float(v) for v in f[5:14]]] for line in lines]
    steps = [{k: v for k, v in step.items() if k not in ("draw", "own")} for step in plan["steps"]]
    wrong = right = 0
    for (n, _, _, rows, before, _), step in zip(pictures(steps, parts, folder.name), steps, strict=True):
        text = step["text"][0] if isinstance(step["text"][0], list) else [step["text"][0]]
        wanted = [c for line in text for c in claims(line)]
        if not wanted: continue
        used = {}
        for male, hole, axis, _, socket in joints(library, rows):
            if max(male, hole) >= before: used.setdefault(hole, []).append(np.mean(socket, 0))
        sets = []
        for i, points in used.items():
            frame = np.eye(4); frame[:3, :3], frame[:3, 3] = np.reshape(rows[i][3], (3, 3)), rows[i][2]
            for run in rowsets(library, rows[i][0]+".dat"):
                world = placed(np.array(run), frame)
                hit = sorted({int(d.argmin())+1 for p in points if (d := np.linalg.norm(world-p, axis=1)).min() < 11})
                if hit: sets += [(rows[i][0], len(run), hit), (rows[i][0], len(run), sorted(len(run)+1-h for h in hit))]
        for phrase, numbers in wanted:
            fits = [s for s in sets if {x or s[1] for x in numbers} <= set(s[2])]
            exact = [s for s in fits if {x or s[1] for x in numbers} == set(s[2])]
            if exact: right += 1
            else: wrong += 1
            if show or not exact:
                near = sorted({f"{p} of {size}: {hit}" for p, size, hit in (fits or sets)})
                print(f"  step {n}: {phrase!r} {'ok' if exact else 'part of' if fits else 'NOT FOUND'}" + ("" if exact else " | " + "; ".join(near[:6])))
    print(f"{folder.name}: {right} hole texts fit, {wrong} to look at")


if __name__ == "__main__":
    library = Library(Path(sys.argv[1]))
    for name in (a for a in sys.argv[2:] if a != "--all"):
        check(library, Path(__file__).resolve().parent/"models"/name, "--all" in sys.argv)
