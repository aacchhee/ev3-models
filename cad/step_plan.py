"""Read an editable LDraw assembly and resolve its JSON steps without rendering."""
from collections import Counter
from dataclasses import dataclass
import json
from math import isfinite
from pathlib import Path
import re


def part_rows(lines):
    """A part ID travels with the following type-1 line, independent of file order."""
    pending = None
    for line in lines:
        if pending is not None and not line.startswith("1 "):
            raise ValueError(f"Missing placement for part {pending}")
        if line.startswith("0 !BRICKSTUDIO ID "):
            pending = int(line.split()[3])
            if pending < 1:
                raise ValueError("Part IDs must be positive")
        elif line.startswith("1 "):
            fields = line.split()
            if pending is None or len(fields) != 15 or not fields[14].endswith(".dat"):
                raise ValueError(f"Expected an identified LDraw part: {line!r}")
            if not all(isfinite(float(x)) for x in fields[2:14]):
                raise ValueError(f"Invalid coordinates for part {pending}")
            yield pending, line
            pending = None
    if pending is not None:
        raise ValueError(f"Missing placement for part {pending}")


@dataclass
class Frame:
    step: dict
    before: list
    pull: list
    assembled: list


STEP_KEYS = {
    "id", "refs", "text", "eye", "pull", "only", "join", "away", "draw", "fixed",
    "optional", "detail", "routes", "tags", "arrows", "alone", "sourceOrder",
    "spread", "whole", "halves",
}


def resolve(plan, parts):
    """Build towards the finished assembly. A separate module stays loose until joined."""
    placed, loose, used, names, frames = [], set(), set(), set(), []
    for number, step in enumerate(plan["steps"], 1):
        name = step.get("id")
        if not isinstance(name, str):
            raise ValueError(f"Missing stable step ID at position {number}")

        def require(ok, message):
            if not ok:
                raise ValueError(f"Step {name!r}: {message}")

        require(not set(step) - STEP_KEYS, f"unknown fields {sorted(set(step) - STEP_KEYS)}")
        require({"refs", "text", "eye"} <= step.keys(), "expected refs, text and eye")
        require(not ("only" in step and "away" in step), "use only or away, not both")
        for field in ("refs", "only", "join", "away", "draw", "fixed"):
            values = step.get(field, [])
            require(isinstance(values, list) and all(type(i) is int and i in parts for i in values)
                    and len(values) == len(set(values)), f"bad or duplicate part ID in {field}")
        require(re.fullmatch(r"[a-z][a-z0-9-]*", name) and name not in names, "invalid or repeated ID")
        names.add(name)
        refs, join = step["refs"], step.get("join", [])
        new = set(refs)
        require(not new & used, f"already added parts {sorted(new & used)}")
        require(set(join) <= loose, "join requires a loose assembly")
        captions = step["text"]
        require(len(captions) == 4 and all(isinstance(t, list) and 1 <= len(t) <= 3
                and len(t) == len(captions[0]) and all(isinstance(x, str) and x.strip() for x in t)
                for t in captions), "check captions")
        eye = step["eye"]
        require(len(eye) == 3 and all(map(isfinite, eye)) and (eye[0] or eye[2]), "invalid camera")
        require(set(step.get("routes", [])) <= plan.get("routes", {}).keys(), "unknown cable route")
        if "only" in step:
            before = list(step["only"])
            require(set(before) <= loose and not set(before) & set(join), "invalid subassembly")
            loose.update(refs)
        else:
            away = set(step.get("away", []))
            require(away <= set(placed), "cannot hide a part that is not on the model")
            before = [i for i in placed if i not in away]
            loose.difference_update(join)
            placed.extend(refs + join)
        assembled = before + refs + join
        used.update(refs)
        if step.get("sourceOrder"):
            before.sort()
        fixed = step.get("fixed", [])
        require(set(fixed) <= new, "a stationary new part must be in refs")
        before.extend(fixed)
        moving = (new | set(join)) - set(fixed)
        if "draw" in step:
            shown = set(step["draw"])
            require(shown <= moving | set(before), "cannot draw a part from another step")
            before = [i for i in before if i in shown]
            moving &= shown
        pulls = step.get("pull", [])
        require(all(len(v) == 3 and all(map(isfinite, v)) for _, v in pulls), "invalid offset")
        pulled = [i for ids, _ in pulls for i in ids]
        require(len(before) == len(set(before)), "duplicate earlier part")
        require(set(pulled) == moving and len(pulled) == len(moving), "incomplete or repeated pull")
        detail = step.get("detail", {})
        visible = set(before) | moving
        if detail:
            require(detail["kind"] in {"cutaway", "orientation", "rim"}, "unknown detail")
            if detail["kind"] == "cutaway":
                require({"motor", "beam", "axle", "pins", "hub", "size", "offset", "scale", "eye"}
                        <= detail.keys(), "incomplete cutaway")
            ids = [detail[k] for k in ("beam", "motor", "axle", "rim") if k in detail]
            require(set(ids + detail.get("pins", []) + detail.get("parts", [])) <= visible,
                    "detail refers to a part outside the drawing")
        frames.append(Frame(step, before, pulls, assembled))
    if loose or parts != used:
        raise ValueError(f"Unjoined parts {sorted(loose)}, unused parts {sorted(parts - used)}")
    return frames


def load(folder):
    folder = Path(folder)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf8"))
    if "steps" not in plan or any("id" not in step for step in plan["steps"]):
        raise ValueError("Expected a plan with stable step IDs. Use the family generator for legacy plans.")
    parts = {}
    for filename in [plan["source"], *plan.get("additionalSources", [])]:
        if Path(filename).name != filename or not filename.endswith(".ldr"):
            raise ValueError("Expected a local LDraw filename")
        for key, line in part_rows((folder / filename).read_text(encoding="utf8").splitlines()):
            if key in parts:
                raise ValueError(f"Duplicate part ID {key}")
            parts[key] = line
    cover = plan.get("cover", {}).get("refs", [])
    if not set(cover) <= parts.keys() or len(cover) != len(set(cover)):
        raise ValueError("Invalid part IDs on cover")
    frames = resolve(plan, set(parts))
    return plan, parts, frames


def reader(plan, parts):
    """Project the same steps into the reader's existing four-language format."""
    rows = []
    for step in plan["steps"]:
        counts = Counter()
        for key in step["refs"]:
            fields = parts[key].split()
            counts[f"{fields[14][:-4]}-{fields[1]}"] += 1
        row = {"text": ["\n".join(actions) for actions in step["text"]],
               "parts": " ".join(f"{key}:{count}" for key, count in counts.items())}
        if "optional" in step:
            row["optional"] = step["optional"]
        rows.append(row)
    return {**plan["reader"], "steps": rows}


def assembly_lines(frame, parts, credits):
    """An assembled snapshot contains no pulls or viewing offsets."""
    yield f"0 Assembly after {frame.step['id']}"
    yield from credits
    for key in frame.assembled:
        yield f"0 !BRICKSTUDIO ID {key}"
        yield parts[key]


def main():
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="folder with plan.json and its LDraw sources")
    parser.add_argument("--step", help="export the assembly after this stable step ID")
    parser.add_argument("--output", type=Path, help="new .ldr file for --step")
    args = parser.parse_args()
    if bool(args.step) != bool(args.output):
        parser.error("Use --step and --output together")
    plan, parts, frames = load(args.folder)
    if not args.step:
        for number, frame in enumerate(frames, 1):
            print(number, frame.step["id"], frame.step["refs"])
        print(f"{len(frames)} steps, {len(parts)} parts")
        return
    frame = next((f for f in frames if f.step["id"] == args.step), None)
    if frame is None:
        parser.error(f"Unknown step ID {args.step!r}")
    if args.output.suffix.lower() != ".ldr":
        parser.error("Choose an LDraw output filename")
    credits = []
    for name in [plan["source"], *plan.get("additionalSources", [])]:
        for line in (args.folder / name).read_text(encoding="utf8").splitlines()[1:]:
            if line.startswith(("1 ", "0 !BRICKSTUDIO ID ")):
                break
            if line.startswith("0 ") and not line.startswith("0 Name:") and line not in credits:
                credits.append(line)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf8") as out:
        out.write("\n".join(assembly_lines(frame, parts, credits)) + "\n")


if __name__ == "__main__":
    main()
