"""Translate the guitar plan's stable IDs to the row numbers of the bonus renderer."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
import step_plan

plan, parts, frames = step_plan.load(HERE)
SHA256, SITE = plan["sha256"], plan["reader"]
EYE = COVER = plan["cover"]["eye"]
MARKS = True
STEPS, GONE, EXTRA, OFF = [], [], [], set()
PULL, POSE, ARROWS, DETAILS, SECTIONS, ZOOM, CLOSE, LID, CABLES = ({} for _ in range(9))
placed = [i for frame in frames for i in frame.step["refs"]]
index = {i: n for n, i in enumerate(placed, 1)}
numbers = {route: n for n, frame in enumerate(frames, 1) for route in frame.step.get("routes", [])}


def ids(group):
    return [index[i] for i in group]


def transform(move):
    """A change of pose for a view only."""
    import numpy as np
    basis = np.array(move["basis"])
    def pose(at, matrix):
        return (basis @ at + move["offset"]).tolist(), (basis @ np.reshape(matrix,(3,3))).ravel().tolist()
    return pose


prior = []
for n, frame in enumerate(frames, 1):
    step = frame.step
    label, key = f"{n:02}", step["id"]
    views = plan["views"].get(key, {})
    start, end = step["page"]
    rows = [f"0 !BRICKSTUDIO ID {i}\n{parts[i]}" for i in step["refs"]]
    caption = [" ".join(text) for text in step["text"]]
    STEPS.append((start, end, caption, rows, step["eye"] + views.get("up", [])))
    hidden = sorted(set(prior) - set(frame.before) - set(step.get("join", [])))
    if hidden:
        GONE.append((n, n, ids(hidden)))
    groups = step.get("off") or step.get("pull", [])
    if step.get("off") or views.get("unplug"):
        OFF.add(n)
    if step.get("cables"):
        CABLES[n] = step["cables"]
    if key == plan.get("service"):
        EXTRA.append((n, step["chapter"]))
    if views.get("lid"):
        LID[label] = (index[36], *views["lid"])
    if views.get("sections"):
        SECTIONS[n] = [cut | {"axis": index[cut["axis"]], "show": ids(cut["show"])} for cut in views["sections"]]
    for k, view in enumerate([views] + views.get("details", [])):
        name = label + (chr(96 + k) if k else "")
        shown = view.get("show")
        if k:
            earlier = sorted(q-1 for q in ids(shown) if q <= len(prior))
            DETAILS.setdefault(n, []).append((view["eye"], earlier, len(prior), len(prior)+len(rows)))
        pulls = [(ids([i for i in group if not shown or i in shown]), way) for group, way in groups if any(way)]
        if view.get("all"):
            pulls = [(ids(frame.before + step.get("join", [])), [0, 0, 0])]
        if view.get("highlight"):
            pulls = [(ids(view["highlight"]), [0, 0, 0])]
        if pulls:
            PULL[name] = [(group, way) for group, way in pulls if group]
        for field, table in (("zoom", ZOOM), ("close", CLOSE), ("arrows", ARROWS)):
            if field in view:
                table[name] = view[field]
        if "pose" in view:
            POSE[name] = [(ids(move["ids"]), transform(move)) for move in view["pose"]]
    prior.extend(step["refs"])

BARE = OFF
LEADS = {port: lead | {"brick": index[36], "device": index[lead["device"]],
                        "ways": [(numbers[name], plan["routes"][name]) for name in lead["ways"]]}
         for port, lead in plan["leads"].items()}
