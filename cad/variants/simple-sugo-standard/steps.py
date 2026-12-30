"""Use the same resolved part IDs for the CAD checks, the reader and the drawings."""
from pathlib import Path
import sys

import numpy as np
from connections import reference

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import keyed_leads as leads
from step_plan import load, reader


def placement(line):
    fields = line.split()
    name, transform = reference(fields)
    return Path(name).stem, int(fields[1]), transform


PLAN, ROWS, FRAMES = load(HERE)
PARTS = {key: placement(line) for key, line in ROWS.items()}
GUIDE = reader(PLAN, ROWS)


def pieces(ids):
    return [PARTS[key] for key in ids]


def positioned(key, offsets):
    name, colour, matrix = PARTS[key]
    if key in offsets:
        matrix = matrix.copy()
        matrix[:3, 3] += offsets[key]
    return name, colour, matrix


def scene(frame):
    step = frame.step
    spread = step.get("spread", 0)
    def part(key):
        name, colour, matrix = positioned(key, frame.end_offsets)
        if spread:
            matrix = matrix.copy()
            matrix[0, 3] += np.sign(matrix[0, 3]) * spread
        return name, colour, matrix

    groups = [([part(key) for key in keys], offset) for keys, offset in frame.pull]
    options = {"boxparts": [PARTS[key][:2] for key in step["refs"]]}
    routes = [PLAN["routes"][key] for key in step.get("routes", [])]
    if routes:
        active = {tag[-1] for tag in step.get("tags", [])}
        options["cables"] = [(leads.lead(r, PARTS), r["colour"], r["cm"] if r["colour"] in active else 0)
                             for r in routes]
    if step.get("tags"):
        options["tags"] = step["tags"]
    if groups:
        if frame.start_offsets:
            # Axles advance after the loose piece drops into place.
            options["seated"] = [positioned(key, frame.end_offsets) for key in frame.before]
        options.update(hand=step.get("arrows", []), halves=step.get("halves", False),
                       whole=step.get("whole", False), view=not step.get("alone", False))
        if "width" in step.get("detail", {}):
            options["W"] = step["detail"]["width"]
        settings = PLAN.get("drawing", {}).get(step["id"], {})
        options["reverse"] = settings.get("reverse")
        options["near_side_only"] = settings.get("nearSideOnly", False)
        options["arrow_gap"] = settings.get("arrowGap", 0)
        options["reserved"] = settings.get("section")
        if step.get("detail", {}).get("kind") == "cutaway":
            width, height = step["detail"]["size"]
            options["reserved"] = {"size": [width, height], "at": [1500 - width - 24, 24]}
        options["fixed_count"] = len(step.get("fixed", []))
    old = [positioned(key, frame.start_offsets) for key in frame.before]
    return old, groups, step["eye"], options
