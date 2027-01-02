"""Read an editable LDraw assembly and resolve its JSON steps without rendering."""
from collections import Counter
from dataclasses import dataclass, field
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
    start_offsets: dict = field(default_factory=dict)
    end_offsets: dict = field(default_factory=dict)


STEP_KEYS = {
    "id", "refs", "text", "eye", "pull", "only", "join", "away", "draw", "fixed",
    "optional", "detail", "routes", "tags", "arrows", "alone", "sourceOrder",
    "spread", "whole", "halves", "fixedRoutes", "offsets",
}


# LXF-derived guides also have chapters, plugs, removable groups, and automatic
# pulls derived from the actual joints. Keep the original strict format intact.
LESSON_KEYS = {
    "id", "refs", "text", "eye", "pull", "only", "join", "away", "draw",
    "detail", "routes", "tags", "arrows", "optional", "chapter", "sourceStep", "second",
    "secondWhole", "fixedRoutes", "restore", "closeup", "flip", "slide", "turned", "off", "side", "cables", "page",
    "stay", "back", "offsets", "secondFocus", "over", "lid", "sockets",
}


def resolve(plan, parts):
    """Build towards the finished assembly. A separate module stays loose until joined."""
    lessons = plan.get("format") == "lessons"
    keys = LESSON_KEYS if lessons else STEP_KEYS
    placed, loose, used, names, frames, waiting = [], set(), set(), set(), [], set()
    for number, step in enumerate(plan["steps"], 1):
        name = step.get("id")
        if not isinstance(name, str):
            raise ValueError(f"Missing stable step ID at position {number}")

        def require(ok, message):
            if not ok:
                raise ValueError(f"Step {name!r}: {message}")

        require(not set(step) - keys, f"unknown fields {sorted(set(step) - keys)}")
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
        if lessons:
            if number == 1 or "chapter" in step:
                require(len(step.get("chapter", [])) == 4, "expected a chapter in four languages")
            if "second" in step:
                second = step["second"]
                require(len(second) == 3 and all(map(isfinite, second)) and (second[0] or second[2]),
                        "invalid second camera")
            for tag, point in step.get("tags", {}).items():
                require(tag and len(point) == 3 and all(map(isfinite, point)), "invalid plug tag")
            fixed = step.get("fixedRoutes", [])
            require(set(fixed) <= set(step.get("routes", [])), "faded cables must be among the routes of the step")
            if not step.get("off"):
                for route in fixed:
                    if route in plan.get("flat", {}):
                        plugs = plan["flat"][route]["plugs"]
                        require(len(plugs) == 2 and plugs[0] in placed and not set(plugs) & (new | set(join)),
                                "a faded cable must already be in place")
            for route in step.get("routes", []):
                points = plan["routes"][route]
                points = points["points"] if isinstance(points, dict) else points
                require(len(points) > 1 and all(len(p) == 3 and all(map(isfinite, p)) for p in points),
                        "invalid cable route")
            require(all(type(n) is int and n > 0 for n in step.get("cables", {}).values()),
                    "invalid cable count")
        if "restore" in step:
            # Refit only previously removed pieces, without counting a second kit.
            prior = next((f for f in frames if f.step["id"] == step["restore"]), None)
            require(prior is not None and not (refs or join or loose or step.get("off"))
                    and "only" not in step and set(placed) < set(prior.assembled),
                    "expected an earlier assembly containing the current build")
            placed = prior.assembled.copy()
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
        removed = [i for ids, *_ in step.get("off", []) for i in ids]
        require(set(removed) <= set(before) and len(set(removed)) == len(removed),
                "cannot remove an absent or repeated part")
        assembled = [i for i in before if i not in removed] + refs + join
        if lessons and "only" not in step:
            # A cropped view does not remove hidden pieces from a snapshot.
            placed = [i for i in placed if i not in removed]
            assembled = placed.copy()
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
        if lessons:
            for key in ("slide", "off", "stay", "back"):
                for ids, vector, *extra in step.get(key, []):
                    require(len(vector) == 3 and all(map(isfinite, vector)), "invalid slide")
                    require(len(extra) <= 1 and all(len(v) == 3 and all(map(isfinite, v))
                                                  for targets in extra for v in targets), "invalid targets")
                    if key == "slide":
                        pulled.extend(ids)
            # An axle under "stay" goes in part of the way. A later step pushes it home under "back".
            partial = {i for ids, _ in step.get("stay", []) for i in ids}
            require(partial <= moving, "only moving parts can stay halfway")
            home = {i for ids, *_ in step.get("back", []) for i in ids}
            require(waiting <= used and home <= waiting & set(before), "only a part that stayed out can go home")
            waiting = (waiting - home) | partial
            require(set(pulled) <= moving and len(pulled) == len(set(pulled)), "invalid pull")
            require(set(step.get("turned", [])) <= (moving | set(before)), "unknown comparison part")
        else:
            require(set(pulled) == moving and len(pulled) == len(moving), "incomplete or repeated pull")
        detail = step.get("detail", {})
        visible = set(before) | moving
        if detail and lessons:
            require(detail["kind"] == "cutaway" and {detail["axis"], *detail["show"]} <= visible,
                    "section must use visible parts")
            require(len(detail["eye"]) == 3 and all(map(isfinite, detail["eye"])), "invalid section eye")
        elif detail:
            require(detail["kind"] in {"cutaway", "orientation", "rim"}, "unknown detail")
            if detail["kind"] == "cutaway":
                require({"motor", "beam", "axle", "pins", "hub", "size", "offset", "scale", "eye"}
                        <= detail.keys(), "incomplete cutaway")
            ids = [detail[k] for k in ("beam", "motor", "axle", "rim") if k in detail]
            require(set(ids + detail.get("pins", []) + detail.get("parts", [])) <= visible,
                    "detail refers to a part outside the drawing")
        # Real positions after a partial insertion, independent of exploded views.
        # Continue from the previous tips and seat them when the offsets stop.
        start = frames[-1].end_offsets if frames else {}
        require(start.keys() <= set(before), "finish partial insertions before changing assemblies")
        end = {}
        for ids, delta in step.get("offsets", []):
            require(len(delta) == 3 and all(map(isfinite, delta)) and ids, "invalid insertion offset")
            for key in ids:
                require(type(key) is int and key in assembled and key not in end,
                        "unknown or repeated partially inserted part")
                end[key] = delta
        frames.append(Frame(step, before, pulls, assembled, start, end))
    if frames:
        waiting.update(frames[-1].end_offsets)
    if loose or waiting or parts != used:
        raise ValueError(f"Unjoined parts {sorted(loose)}, parts left halfway {sorted(waiting)}, unused parts {sorted(parts - used)}")
    return frames


def choose(plan, parts, option):
    """Project an exclusive option. Shared steps retain their stable IDs."""
    from copy import deepcopy
    plan = deepcopy(plan)
    choices = plan["choices"]
    if option not in choices:
        raise ValueError(f"Unknown choice {option!r}, choose from {list(choices)}")
    members = [name for names in choices.values() for name in names]
    if len(members) != len(set(members)) or set(members) - {s["id"] for s in plan["steps"]}:
        raise ValueError("Unknown or repeated choice step")
    # A module common to all powered options can be omitted on a bare chassis.
    exclude = plan.get("exclude", {})
    shared = {s["id"] for s in plan["steps"]} - set(members)
    if set(exclude) - set(choices) or any(
            len(names) != len(set(names)) or set(names) - shared for names in exclude.values()):
        raise ValueError("Expected shared step IDs for each excluded group")
    skipped = (set(members) - set(choices[option])) | set(exclude.get(option, []))
    omitted = {r for s in plan["steps"] if s["id"] in skipped for r in s["refs"]}
    plan["steps"] = [s for s in plan["steps"] if s["id"] not in skipped]
    for step in plan["steps"]:
        for field in ("only", "join", "away", "draw"):
            if field in step:
                step[field] = [r for r in step[field] if r not in omitted]
        for field in ("slide", "pull", "off", "offsets"):
            for move in step.get(field, []):
                move[0] = [r for r in move[0] if r not in omitted]
    # A cable can appear in several poses after its optional plugs are fitted.
    # Keep both the service views and the cover consistent with this build.
    hidden = set()
    for route, refs in list(plan.get("routeParts", {}).items()):
        if route not in plan["routes"] or not refs or not set(refs) <= parts.keys():
            raise ValueError("Unknown cable route or endpoint")
        if omitted.intersection(refs):
            hidden.add(route)
            del plan["routes"][route]
            del plan["routeParts"][route]
            plan.get("routeEnds", {}).pop(route, None)
            plan.get("flat", {}).pop(route, None)
    for view in [*plan["steps"], plan.get("cover", {})]:
        for key in ("routes", "fixedRoutes"):
            if key in view:
                view[key] = [route for route in view[key] if route not in hidden]
    if "cover" in plan:
        cover = plan["cover"]
        extra = cover.pop("additionalRefs", {}).get(option, [])
        cover["refs"] = [r for r in cover["refs"] if r not in omitted] + extra
        if not set(extra) <= parts.keys() - omitted or len(cover["refs"]) != len(set(cover["refs"])):
            raise ValueError("Invalid cover for selected option")
    return plan, {k: v for k, v in parts.items() if k not in omitted}


def load(folder, option=None):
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
    choices = plan.get("choices")
    if choices or option:
        if not choices:
            raise ValueError("No alternative builds in this plan")
        plan, parts = choose(plan, parts, option or next(iter(choices)))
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
        line = parts[key]
        if key in frame.end_offsets:
            row = line.split()
            for axis, delta in enumerate(frame.end_offsets[key], 2):
                row[axis] = f"{float(row[axis]) + delta:.12g}"
            line = " ".join(row)
        yield line


def main():
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="folder with plan.json and its LDraw sources")
    parser.add_argument("--option", help="select one alternative build")
    parser.add_argument("--step", help="export the assembly after this stable step ID")
    parser.add_argument("--output", type=Path, help="new .ldr file for --step")
    args = parser.parse_args()
    if bool(args.step) != bool(args.output):
        parser.error("Use --step and --output together")
    plan, parts, frames = load(args.folder, args.option)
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
