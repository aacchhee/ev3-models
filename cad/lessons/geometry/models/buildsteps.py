"""Turn a finished author model and a written building order into drawings, texts and a staged LDraw file.

For stable plans (format "lessons") use model.ldr and a single plan.json.
Use --output to choose a scratch directory. Without --output, --check checks
the saved BUILD.md and public.yml. --only also accepts stable step IDs or cover.
Legacy plans keep their original behaviour.

Usage: python3 -B buildsteps.py MODEL [--draw FOLDER_WITH_LDRAW_ZIP] [--only 3,7-9] [--views] [--look]
--look checks that every hole and every new part of a step can be seen (geometry/sight.py) and keeps a better view, or a second one,
in sights.json. Run it after a change of the plan, before drawing. A step that it cannot solve is printed: split it or give it another eye.

MODEL/author.ldr   the author's placements, converted from the LXF. Part numbers below are its rows, from 1.
                   For a model that we rebuilt from the author's pages this is model.ldr. Then the plan has "source": "model.ldr",
                   and the building order goes into order.ldr and STEPS.md, so model.ldr and BUILD.md stay as they are.
MODEL/plan.json    {"fix": {"57": ["why", "1 1 170 ..."]}   optional: our correction of a row that cannot be built as the author placed it.
                                                          For another part the reason must say "instead of",
                   "without": {"19": "why"}              optional: parts of the author that our version leaves out,
                   "add": [["why", "1 1 170 ..."]]       optional: parts of ours that the author's file lacks. Their numbers go on after his,
                   "finished": 37                        optional: the last step of the author's robot. The steps after it swap parts
                                  for an option of ours. They go into option.ldr, and the author's picture stands at this step.
                                  Or they only show how to open the robot again,
                   "front": [1, 0, 0]                    optional: the way the robot looks, x, y, z. Then the site says in grey beside each drawing from
                                  which side the robot is seen, or that this part is built separately, and where its left side is when the text speaks of left and right,
                   "faces": 22                           optional: the last step for which "front" holds,
                   "steps": [{
    "chapter": [EN, NB, RU, DE]   only where a new chapter starts,
    "refs": [..]                  parts added in this step,
    "only": [..]                  optional: parts of the separate group on the table that was built earlier.
                                  The drawing then shows only these and the new ones. Use [] for the first step of a group,
    "join": [..]                  optional: parts built earlier as a separate group that move into place now. With "only" they go onto
                                  the other group and stay on the table,
    "away": [..]                  optional: earlier parts left out of the drawing because they hide the joint. Say so in the text,
    "draw": [..]                  optional: the drawing shows only these, because the other new parts make the same thing once more.
                                  Say in the text how many to make. All parts are in the tray,
    "cables": {"11146": 2}        optional: cables to take in this step, by part number (11145 25 cm, 11146 35 cm, 11147 50 cm,
                                  55804 20 cm). They are in the parts tray. Loose plugs are drawn but never listed,
    "eye": [x, y, z]              optional: camera direction, y negative = from above. Without it geometry/views.py picks one, kept in views.json,
    "below": true                 optional: pick it among the views from below,
    "pull": [[[refs], [x, y, z]]] optional: shift of new parts in the drawing where the automatic one is not good. [0, 0, 0] leaves them in place,
    "slide": [[[refs], [x, y, z]]] optional: the same for parts that no pin or axle guides, such as a tyre, a ball or a sensor between two beams.
                                  A third entry, a list of points in the model, says where the arrows end,
    "plugs": ["70", "1:A"]        optional: cable plugs that go in now, by the part they go into, for a brick with the port,
    "plugPull": {"70": 60}        optional: loose plug displacement in LDraw units along the cable axis,
    "unplug": ["1:A"]             optional: plugs that come out again, drawn with the arrow away from the socket,
    "turned": [..]                optional: a rim and its tyre, or another part on an axle, that also fit the wrong way round. Beside the drawing they are shown once
                                  the right way with a tick and once turned round with a cross,
    "off": [[[refs], [x, y, z]]]  optional: parts in place that come off again, drawn like new ones with the arrow away from the robot. Third entry as in slide,
    "back": [[[refs], [x, y, z]]] optional: parts that came off and go on again, drawn like new ones,
    "again": [..]                 optional: parts of this step that the reader has already, such as pins that just came out. Not in the tray,
    "arrows": [[[x,y,z], [x,y,z]]] optional: more arrows, from the part to its seat, for joints that geometry/pull.py does not know,
    "over": true                  optional: draw the arrows over the parts that are in place, where one of those would hide an arrow,
    "stay": [[[refs], [x, y, z]]] optional: parts that go only part of the way in. They are drawn this far from their place until a step has them under "back",
    "side": true                  optional, for a group on the table: its text speaks of the robot's left and right, so say from which side it is seen,
    "flip": true                  optional: the robot lies upside down in the drawing. Give an eye with y positive,
    "page": 7                     optional: the author's page that this step follows. The site shows it small beside our drawing,
    "own": false                  optional: the author's page alone is clear enough, so there is no drawing of ours,
    "text": [EN, NB, RU, DE]}]}   each a list of at most three short lines, one action a line
In a drawing the parts that are in place are pale. New ones have their full colour, are pulled back from their seat and have green arrows.
Green circles mark round holes and green crosses mark cross-shaped sockets. Small holes get a close-up, with the whole robot small in a corner.
"alone": true in a step keeps its view as it is, without a second one.
"secondFocus": [[x, y, z]] in a step names points that its second view must show too, such as the pins under a unit that comes down.
"rings": [[[x, y, z], [x, y, z]]] adds a ring, its centre and the way it faces, for an open hole that gets none by itself.
"secondCrop": [[x, y, z]] frames the second view on these points alone, "secondWhole": true shows the whole robot in it.
Writes model.ldr (staged), steps/MODEL-step-NN.png, BUILD.md and public.yml (chapters for ev3lessons.yml).
"""
import argparse, json, math, re, struct, subprocess, sys, zlib
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LANGS = ("EN", "NB", "RU", "DE")
EYE = [1, -.55, .6]
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
from views import choose, key, rate  # noqa: E402
# Two or three library parts that are one real part. The first one names it, the others are not counted.
WHOLE = {"99550c01": "95658", "99535c01": "99455", "99385c01": "95648", "54715c01": "53787", "53793c00": "53793"}
WITHIN = {"933c01", "99617c01", "99543", "99386", "54725c01", "55968"}


# Where the plug of a cable sits in each socket, in the frame of the part. The cable leaves along the plug's own z.
SENSOR, MOTOR = ((0, -46, 20), (-1, -1, 1)), ((0, -59, -230), (1, -1, -1))
SOCKETS = {**dict.fromkeys(("95650", "95648", "95652", "99380", "95654", "99385c01"), SENSOR), "95658": MOTOR, "99550c01": MOTOR,
           "99455": ((0, -2, 172), (-1, -1, 1)), "99535c01": ((0, -2, 172), (-1, -1, 1)),
           **dict.fromkeys(("53787", "54715c01"), ((0, 41, -232), (-1, 1, -1))),
           **dict.fromkeys(("53793", "53793c00", "55969", "53792", "64892"), ((0, -35.3, 21.5), (1, 1, 1)))}
PORTS = {"95646": {**{p: ((-57.3+27.9*i, 18, 130), (-1, -1, 1)) for i, p in enumerate("ABCD")},
                   **{p: ((-57+38.2*i, 18, -130), (1, -1, -1)) for i, p in enumerate("1234")}},
         "53788": {**{p: ((-57.3+38*i, -74, 131), (-1, -1, 1)) for i, p in enumerate("ABC")},
                   **{p: ((-56.2+38*i, -74, -131.5), (1, -1, -1)) for i, p in enumerate("1234")}}}
PORTS["95646c01"] = PORTS["95646"]  # with the rechargeable battery


def plug(parts, where):
    """A loose plug in the socket of a part, as another drawing row."""
    ref, _, port = str(where).partition(":")
    part, _, at, turn = parts[int(ref)-1]
    place, flip = PORTS[part][port] if port else SOCKETS[part]
    turn = np.reshape(turn, (3, 3))
    return ["933c01", 0, (np.array(at)+turn @ place).tolist(), (turn @ np.diag(flip)).ravel().tolist()]


def side(front, step, eye):
    """The words for the grey line beside a drawing (labels.yml): from where the robot is seen."""
    if not front or not step.get("own", True) or ("only" in step and not step.get("side")): return []  # a group on the table
    front, look = np.array(front, float), -np.array([eye[0], 0, eye[2]], float)
    front, look = front/np.linalg.norm(front), look/np.linalg.norm(look)
    up = np.array([0., 1, 0]) if step.get("flip") else np.array([0., -1, 0])
    left, right = np.cross([0., -1, 0], front), np.cross(look, up)  # the robot's own left, and what is right in the picture
    ahead, beside = -look @ front, -look @ left
    words = ["fromFront" if ahead > .36 else "fromBehind" if ahead < -.36 else "fromLeft" if beside > 0 else "fromRight"]
    if re.search(r"\b(left|right)\b(?! way| behind| in front| next| under| above| angle)", " ".join(step["text"][0])):
        if left @ right > .25: words.append("mirrored")
        elif step.get("flip") and ahead > .36: words.append("sameSide")  # upside down and from the front: left is left again
    return words + ["upsideDown"]*bool(step.get("flip"))


def other(front, eye, second):
    """The words for the small picture with the second view."""
    if second[1] > .2 > eye[1]: return "secondBelow"
    words = side(front, {"text": [[""]]}, second)
    return "second"+words[0][4:] if words else "secondView"


def rows(path):
    return [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.startswith("1 ")]


def piece(line):
    f = line.split()
    v = list(map(float, f[2:14]))
    return [f[14].lower().removesuffix(".dat"), int(f[1]), v[:3], v[3:]]


def tray(parts, cables={}):
    count = Counter(f"{WHOLE.get(p, p)}-{c}" for p, c, *_ in parts if p not in WITHIN)
    count.update({f"{p}-0": n for p, n in cables.items()})
    return " ".join(f"{k}:{n}" for k, n in count.items())


# Cables and sections of a legacy plan. The model's own script draws them.
LEADS = {"routes", "fixedRoutes", "tags", "sockets", "detail", "details", "lid", "carried", "pale", "tools"}


def check(plan, total, without=()):
    done, loose = [], set()
    for n, step in enumerate(plan, 1):
        refs, join, only = step["refs"], step.get("join", []), step.get("only")
        extra = set(step) - {"chapter", "refs", "only", "join", "away", "draw", "cables", "eye", "pull", "slide", "plugs", "plugPull", "arrows", "text", "note", "below", "unplug", "off", "back", "again", "turned", "page", "own", "stay", "flip", "side", "alone", "over", "secondFocus", "secondCrop", "secondWhole", "rings"} - LEADS
        assert not extra, (n, extra)
        assert not set(refs) & set(done) and len(set(refs)) == len(refs), (n, "part used twice", sorted(set(refs) & set(done)))
        assert set(join) <= loose, (n, "joins parts that are not in a separate group", sorted(set(join)-loose))
        assert set(step.get("away", [])) <= set(done), (n, "away")
        assert set(step.get("draw", refs)) <= {*(only or []), *refs, *(done if "off" in step else [])}, (n, "draw")
        assert {r for ids, *_ in step.get("off", [])+step.get("back", []) for r in ids} <= set(done), (n, "off, back")
        assert set(step.get("again", [])) <= set(refs), (n, "again")
        if only is not None:
            assert set(only) <= loose, (n, "only", sorted(set(only)-loose))
            loose |= set(refs)
        else:
            loose -= set(join)
        done += refs
        assert len(step["text"]) == 4 and len({len(t) for t in step["text"]}) == 1, (n, "text")
        assert 1 <= len(step["text"][0]) <= 3 and all(x.strip() == x and x for t in step["text"] for x in t), (n, "one to three lines", step["text"][0])
        assert step.get("own", True) or step.get("page"), (n, "neither a drawing nor a page")
        eye = step.get("eye", [1, 0, 1])
        assert len(eye) == 3 and (eye[0] or eye[2]) and all(map(math.isfinite, eye)), (n, "eye")
    assert not loose, ("separate groups that never join", sorted(loose))
    used = sorted(set(range(1, total+1))-set(without))
    assert sorted(done) == used, ("missing", sorted(set(used)-set(done)))
    assert "chapter" in plan[0]


def pictures(plan, parts, name):
    """What each drawing shows: earlier parts first, new and joining ones last."""
    jobs, built, loose, plugs, short = [], [], set(), [], {}
    saved = {}
    for n, step in enumerate(plan, 1):
        if "restore" in step:
            built = saved[step["restore"]].copy()
        new = step.get("join", []) + step["refs"]
        if step.get("only") is not None:
            before = step["only"]
            loose |= set(step["refs"])
        else:
            loose -= set(step.get("join", []))
            before = [r for r in built if r not in loose and r not in new]
        moved = [r for ids, *_ in step.get("off", [])+step.get("back", []) for r in ids]
        before, new = [r for r in before if r not in moved], new+moved
        before = [r for r in before if r not in step.get("away", [])]
        if draw := step.get("draw"):
            before, new = [r for r in before if r in draw], [r for r in new if r in draw]
        built += step["refs"]
        if "id" in step and "off" in step:
            built = [r for r in built if r not in moved]
        if "id" in step:
            saved[step["id"]] = [r for r in built if r not in loose]
        owner = lambda w: int(str(w).partition(":")[0])
        out = [w for w in step.get("unplug", []) if owner(w) in before]
        assert set(step.get("unplug", [])) <= set(plugs), (n, "unplug")
        plugs = [w for w in plugs if w not in step.get("unplug", [])]
        moving = [w for w in plugs if owner(w) in new] + step.get("plugs", []) + out  # A plug goes along with its motor or sensor.
        short.update({r: v for ids, v in step.get("stay", []) for r in ids})
        for ids, *_ in step.get("back", []):
            for r in ids: short.pop(r, None)
        def put(r):
            part, color, at, turn = parts[r-1]
            return [part, color, [a+b for a, b in zip(at, short.get(r, (0, 0, 0)))], turn]
        shown = [put(r) for r in before] + [plug(parts, w) for w in plugs if owner(w) in before]
        if "id" in step and step.get("lid"):
            shown = [put(step["lid"])]
        fresh = [plug(parts, w) for w in moving]
        plugs += step.get("plugs", [])
        if not step.get("own", True): continue
        dark = lambda rows: [[p, 0, at, m] if p == "933c01" else [p, c, at, m] for p, c, at, m in rows]  # Plugs are black.
        jobs.append((n, f"{name}-step-{n:02}.png", step.get("eye"), dark(shown+[put(r) for r in new]+fresh), len(shown), new+[f"plug {w}" for w in moving]))
    return jobs


def pulled(library, job, step):
    """Shift the new parts away from their seats and aim the arrows."""
    from moves import groups, pulls, slides  # noqa: PLC0415 - only for drawing
    from pull import pull, stopped  # noqa: PLC0415
    n, file, eye, rows, before, new = job
    place, home = {r: before+i for i, r in enumerate(new)}, rows
    if "id" in step and step.get("lid"):
        # The brick lies on its face with the catches released.
        _, _, at, turn = next(row for row in rows if row[0] in ("95646", "95646c01"))
        offset = np.reshape(turn, (3, 3)) @ [0, 150, 0]
        opened = [["99141c01", 71, at, turn], ["99143", 71, np.add(at, offset).tolist(), turn]]
        return n, file, eye, opened, 1, ["lid"], step.get("arrows", []), None
    if not new:  # Nothing goes on, the drawing shows the robot in full colour, or pale behind arrows that show the way of the cables.
        return n, file, eye, rows, len(rows) if step.get("arrows") else 0, new, step.get("arrows", []), None
    bodies = groups(library, rows, [place[r] for r in step["join"] if r in place], WITHIN-{"933c01"}, WHOLE) if step.get("join") else []
    for r in (r for r in step["refs"] if r in place):  # A motor or sensor moves together with the hub or button that belongs to it.
        part, at = rows[place[r]][0], np.array(rows[place[r]][2])
        if part in WITHIN and part != "933c01":
            near = min((b for b in bodies if rows[b[0]][0] in WHOLE), key=lambda b: np.linalg.norm(np.array(rows[b[0]][2])-at), default=None)
            if near and len(near) == 1:
                near.append(place[r])
                continue
        bodies.append([place[r]])
    cables = {place[r]: place[int(r[5:].partition(":")[0])] for r in place if str(r).startswith("plug ") and r[5:] not in map(str, step.get("plugs", [])+step.get("unplug", []))}
    with_plugs = lambda ids: ids + [i for i, owner in cables.items() if owner in ids]
    carried = {place[r] for ids, *_ in step.get("off", [])+step.get("back", []) for r in ids}
    bodies = [with_plugs(b) for b in bodies if not carried & set(b)]
    given = [(with_plugs([place[r] for r in refs]), vector) for refs, vector in step.get("pull", [])]
    away = [with_plugs([place[r] for r in refs]) for refs, *_ in step.get("off", [])]
    loose = [(with_plugs([place[r] for r in refs]), *rest) for refs, *rest in step.get("slide", [])+step.get("back", [])]
    loose += [(ids, *rest) for ids, (_, *rest) in zip(away, step.get("off", []), strict=True)]
    for where in step.get("unplug", []):  # A plug goes in and comes out along its own cable.
        if f"plug {where}" in place:
            row = place[f"plug {where}"]
            away.append([row])
            loose.append(([row], (np.reshape(rows[row][3], (3, 3)) @ [0, 0, 70]).tolist()))
    def seat(i, distance=80):  # The arrow of a plug ends at the mouth of the socket, so that it doesn't run past the port.
        turn = np.reshape(rows[i][3], (3, 3))
        return [i], (turn @ [0, 0, distance]).tolist(), [(np.array(rows[i][2], float) + turn @ [0, -2, -2]).tolist()]
    for where in step.get("plugs", []):
        loose.append(seat(place[f"plug {where}"], step.get("plugPull", {}).get(where, 80)))
    held = {i for ids, *_ in given+loose for i in ids}
    for i in place.values():  # So does a plug that is one of the parts.
        if rows[i][0] == "933c01" and i not in held and i not in cables:
            loose.append(seat(i))
    free = {i for ids, *_ in loose for i in ids}
    moves, notes = pulls(library, rows, before, [b for b in bodies if not free & set(b)], [*given, *((i, (0, 0, 0)) for i, *_ in loose)])
    try:
        rows, arrows = pull(library, rows, [(i, v) for i, v in moves if any(v)])
    except ValueError as problem:
        rows, arrows, notes = pull(library, rows, [])[0], [], [*notes, (str(problem), [])]
    out = [move for move in loose if move[0] in away]
    rows, more = slides(library, rows, [move for move in loose if move[0] not in away])
    rows, gone = slides(library, rows, out, off=True)
    arrows += more+gone
    apart = [np.array(row[2], float)-np.array(at[2], float) for row, at in zip(rows, home, strict=True)]
    notes += [("a collar cannot pass the hole on the drawn way", sorted(pair, reverse=True)) for pair in {tuple(sorted(p)) for p in stopped(library, home, apart)}]
    for problem, ids in notes:
        print(f"step {n}: {problem}: " + ", ".join(f"{new[i-before] if i >= before else 'placed'} {rows[i][0]}" for i in ids))
    # Parts of a unit that was built before may hide each other, and so may the inner parts of a motor.
    solo = [place[r] for r in [*step["refs"], *(f"plug {w}" for w in step.get("plugs", []))] if r in place]
    solo = [i for i in solo if rows[i][0] == "933c01" or rows[i][0] not in WITHIN]
    return n, file, eye, rows, before, new, arrows+step.get("arrows", []), [home, np.array(apart), solo]


def wished(step, known):
    return step.get("eye") or known.get(key(step)) or EYE


def label(step):
    """Name a step for sights.json, also one in which parts only come off or go on again."""
    return key(step)+"".join(f" {kind} {ids}" for kind in ("off", "back") for ids, *_ in step.get(kind, []))


def seen(sights, step, known):
    """The main view of a step and the second one or None, after geometry/sight.py."""
    if "id" in step:
        return step["eye"], step.get("second")
    found = sights.get(label(step))
    return (found["eye"], found["second"]) if found and found["wish"] == list(wished(step, known)) else (wished(step, known), None)


def ready(archive, plan, known):
    """Every worker opens the parts library for itself."""
    from connections import Library  # noqa: PLC0415
    global TASK
    if "id" in plan[0]:
        from lesson import LessonLibrary as Library
    TASK = Library(archive), plan, known


def look(archive, jobs, plan, known, folder):
    """Check the views of the jobs and keep the changed ones in sights.json."""
    from multiprocessing import Pool  # noqa: PLC0415
    with Pool(4, ready, (archive, plan, known)) as pool:
        found = [x for x in pool.imap_unordered(sight_of, sorted(jobs, key=lambda j: -len(j[3])), 1) if x]
    sights = {}
    for n, given, view in sorted(found, key=lambda x: x[0]):
        if view["eye"] != given or view["second"]:
            sights[label(plan[n-1])] = {"wish": given, "eye": np.round(view["eye"], 3).tolist() if view["eye"] != given else given,
                                      "second": np.round(view["second"], 3).tolist() if view["second"] else None}
        if view["left"]:
            print(f"step {n}: hidden in both views: {', '.join(view['left'])}")
    (folder/"sights.json").write_text("{\n"+",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in sights.items())+"\n}\n", encoding="utf8")
    seconds = sum(bool(v["second"]) for v in sights.values())
    print(f"{len(found)} steps looked at: {len(sights)-seconds} with another view, {seconds} with a second one")


def sight_of(job):
    from sight import look as check_view  # noqa: PLC0415
    library, plan, known = TASK
    n = job[0]
    step = plan[n-1]
    *_, arrows, more = pulled(library, job, step)
    if not more or step.get("alone"): return None
    home, apart, solo = more
    given = list(wished(step, known))
    view = check_view(library, home, apart, solo, arrows, [given])
    return n, given, view


def turned(rows):
    """The same parts turned round as one, half a turn about the upright line through the first one."""
    half, middle = np.diag([-1., 1, -1]), np.array(rows[0][2], float)
    return [[p, c, (half @ (np.array(at)-middle)+middle).tolist(), (half @ np.reshape(m, (3, 3))).ravel().tolist()] for p, c, at, m in rows]


def read(path):
    """The pixels of a drawing by renderer.cjs, and its other chunks."""
    data, at, chunks, pixels = path.read_bytes(), 8, [], b""
    while at < len(data):
        size, name = struct.unpack(">I4s", data[at:at+8])
        body, at = data[at+8:at+8+size], at+12+size
        if name == b"IDAT": pixels += body
        else: chunks.append((name, body))
    w, h = struct.unpack(">II", chunks[0][1][:8])
    lines = np.frombuffer(zlib.decompress(pixels), np.uint8).reshape(h, 1+3*w)
    assert not lines[:, 0].any(), path  # renderer.cjs writes the rows without a filter
    return lines[:, 1:].reshape(h, w, 3), chunks


def write(path, sheet, chunks):
    h, w = sheet.shape[:2]
    data = np.concatenate([np.zeros((h, 1), np.uint8), sheet.reshape(h, 3*w)], 1).tobytes()
    chunks = [(b"IHDR", struct.pack(">II", w, h)+chunks[0][1][8:]), *chunks[1:]]
    out = b"\x89PNG\r\n\x1a\n"
    for name, body in [*chunks[:-1], (b"IDAT", zlib.compress(data, 7)), chunks[-1]]:
        out += struct.pack(">I", len(body))+name+body+struct.pack(">I", zlib.crc32(name+body))
    path.write_bytes(out)


def mark(image, points, ink, thick=8.5):
    """Draw lines with round ends."""
    y, x = np.mgrid[:image.shape[0], :image.shape[1]]
    near = np.full(image.shape[:2], 1e9)
    for (ax, ay), (bx, by) in points:
        t = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2), 0, 1)
        near = np.minimum(near, np.hypot(x-ax-t*(bx-ax), y-ay-t*(by-ay)))
    cover = np.clip(thick-near, 0, 1)[..., None]
    image[:] = np.round(image*(1-cover)+np.array(ink)*cover)


TICK = [((22, 52), (44, 76)), ((44, 76), (88, 22))], (0, 150, 84)
CROSS = [((24, 24), (82, 82)), ((82, 24), (24, 82))], (214, 40, 40)
FRAME, GREY = np.array([0, 179, 104], np.uint8), np.array([190, 200, 210], np.uint8)


def framed(small, ink=FRAME):
    """A small picture with room and a frame round it. The second view has a green one, the whole robot a grey one."""
    panel = np.full((small.shape[0]+20, small.shape[1]+20, 3), 255, np.uint8)
    panel[10:-10, 10:-10] = small
    for edge in (panel[:4], panel[-4:], panel[:, :4], panel[:, -4:]): edge[:] = ink
    return panel


def compare(right, wrong):
    """The right and the wrong way with a tick and a cross, as two pictures. The files go."""
    panels = []
    for path, sign in ((right, TICK), (wrong, CROSS)):
        small, _ = read(path)
        path.unlink()
        panel = np.full((max(440, small.shape[0]+90), max(440, small.shape[1]+40), 3), 255, np.uint8)
        top, left = panel.shape[0]-small.shape[0]-10, (panel.shape[1]-small.shape[1])//2
        panel[top:top+small.shape[0], left:left+small.shape[1]] = small
        mark(panel, *sign)
        panels.append(panel)
    return panels


def beside(drawing, panels):
    """Put small pictures beside the drawing, or under it when it is wide, behind a thin line."""
    main, chunks = read(drawing)
    along = 1 if main.shape[1] >= main.shape[0] else 0  # They stand under a wide drawing and beside a tall one.
    side = max(p.shape[1-along] for p in panels)
    def middle(image, axis, size):
        gap, pads = size-image.shape[axis], [(0, 0)]*3
        pads[axis] = (gap//2, gap-gap//2)
        return np.pad(image, pads, constant_values=255)
    panels = [np.pad(middle(p, 1-along, side), [(14, 14) if i == along else (0, 0) for i in range(3)], constant_values=255) for p in panels]
    row = np.concatenate(panels, along)
    row = np.pad(row, [(18, 0) if i == 1-along else (0, 0) for i in range(3)], constant_values=255)
    (row if along else row.swapaxes(0, 1))[:3] = 200
    size = max(main.shape[along], row.shape[along])
    write(drawing, np.concatenate([middle(main, along, size), middle(row, along, size)], 1-along), chunks)


def corner(drawing, small, grid):
    """Put a small picture in a corner where nothing of this step is drawn. False when there is none."""
    main, chunks = read(drawing)
    main, panel = main.copy(), framed(small, GREY)
    h, w = panel.shape[:2]
    H, W = main.shape[:2]
    busy = np.array([[c == "#" for c in line] for line in grid])
    for y, x in ((H-h-6, W-w-6), (H-h-6, 6), (6, W-w-6), (6, 6)):
        if y < 0 or x < 0 or h > .5*H or w > .5*W: continue
        cells = busy[int(y*40/H):int(np.ceil((y+h)*40/H)), int(x*40/W):int(np.ceil((x+w)*40/W))]
        if not cells.any():
            main[y:y+h, x:x+w] = panel
            write(drawing, main, chunks)
            return True
    return False


def pick(plan, jobs, folder, source, known):
    """Choose the views of the steps without one and keep them in views.json."""
    given = {n: eye for n, step in enumerate(plan, 1) if (eye := step.get("eye") or known.get(key(step)))}
    free = [j for j in jobs if j[0] not in given]
    rated = rate([[j[3], j[4], j[6], plan[j[0]-1].get("below", False)] for j in free], source)
    rated = {j[0]: views for j, views in zip(free, rated, strict=True)}
    chains, group = [[]], {}
    for n, step in enumerate(plan, 1):
        if step.get("only") is None:
            chains[0].append(n)
        else:  # The steps of a group on the table follow each other through the parts they show.
            chain = next((group[r] for r in step["only"] if r in group), None)
            if chain is None:
                chains.append(chain := [])
            chain.append(n)
            group.update({r: chain for r in step["refs"]})
    views = choose(chains, given, rated)
    eyes = {n: eye for n, eye in given.items() if "eye" not in plan[n-1]} | {n: view[0] for n, view in views.items()}
    (folder/"views.json").write_text("{\n"+",\n".join(f"{json.dumps(key(plan[n-1]))}: {json.dumps(eye)}" for n, eye in sorted(eyes.items()))+"\n}\n", encoding="utf8")
    for n, (eye, score, part, arrow) in sorted(views.items()):
        if min(part, arrow) < .25:
            print(f"step {n}: poor view {eye}: a new part shows {part:.0%} and an arrow {arrow:.0%} of their best")
    print(f"{len(views)} views chosen")


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("model")
    cli.add_argument("--draw", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--only")
    cli.add_argument("--visibility", action="store_true", help="check planned cameras and connecting pins")
    cli.add_argument("--look", action="store_true", help="find a view for every step in which its holes can be seen, then stop")
    cli.add_argument("--check", action="store_true", help="only report steps whose parts cannot be drawn on a possible way")
    cli.add_argument("--keep", action="store_true", help="with --views: rate only the steps that views.json does not have")
    cli.add_argument("--views", action="store_true", help="choose the views of the steps that have none, then stop")
    a = cli.parse_args()
    folder = HERE / a.model
    book = json.loads((folder / "plan.json").read_text(encoding="utf8"))
    stable = book.get("format") == "lessons"
    if stable:
        WHOLE["95646c01"] = "95646"  # Count the EV3 brick under its own number with either battery.
        sys.path.insert(0, str(HERE.parents[2]))
        from step_plan import load
        # The combined reader includes mutually exclusive actions. Validate
        # every path, draw shared steps on the first path and export an order
        # and a countable reader per option, retaining the displayed numbers.
        options, indexed, steps = {}, {}, {}
        for option in book.get("choices", [None]):
            branch, pieces, _ = load(folder, option)
            indexed.update(pieces)
            options[option] = {s["id"] for s in branch["steps"]}
            for step in branch["steps"]:
                steps.setdefault(step["id"], step)
        book["steps"] = [steps[s["id"]] for s in book["steps"]]
        # The legacy picture functions access a placement as parts[ref-1].
        # Use a sparse keyed lookup, even if the file happens to be in ID order.
        lines = {ref-1: line for ref, line in indexed.items()}
        parts = {i: piece(line) for i, line in lines.items()}
        plan = book["steps"]
        names = {s["id"]: n for n, s in enumerate(plan, 1)}
        finished = names[book["finished"]] if "finished" in book else len(plan)
        ours, build_file, known = False, "BUILD.md", {}
        if a.views:
            cli.error("Choose cameras in plan.json, use --look to test them")
        if a.output:
            folder = a.output
            folder.mkdir(parents=True, exist_ok=True)
        if a.draw and not (a.output or a.check):
            cli.error("Use --output for rendering a stable plan")
    else:
        if a.output:
            cli.error("--output requires a stable lessons plan")
        source = folder / book.get("source", "author.ldr")
        lines = rows(source)
        plan, notes = book["steps"], [f"0 // Changed by Brick Studio: {x}" for x in book.get("notes", [])]
        for ref, (why, line) in book.get("fix", {}).items():
            assert (line.split()[14] == lines[int(ref)-1].split()[14] or "instead of" in why) and line != lines[int(ref)-1], ref
            lines[int(ref)-1] = line
            notes.append(f"0 // Changed by Brick Studio, part {ref} of the author's file: {why}")
        without = {int(ref): why for ref, why in book.get("without", {}).items()}
        notes += [f"0 // Left out by Brick Studio, part {ref} of the author's file: {why}" for ref, why in without.items()]
        for why, line in book.get("add", []):
            lines.append(line)
            notes.append(f"0 // Added by Brick Studio, part {len(lines)}: {why}")
        parts = [piece(line) for line in lines]
        check(plan, len(parts), without)
        ours = source.name == "model.ldr"
        model, build_file = ("order.ldr", "STEPS.md") if ours else ("model.ldr", "BUILD.md")
        head = [line for line in source.read_text(encoding="utf-8-sig").splitlines() if line.startswith("0") and not (ours and re.match(r"0 (STEP|//)", line))]
        head.append("0 // Building order by Brick Studio, not by the original designer. Not built with real parts.")
        finished = book.get("finished", len(plan))

        def stage(name, steps, notes, gone=()):
            staged = head + notes
            for n, step in enumerate(steps, 1):
                if refs := [r for r in step["refs"] if r not in gone]:
                    if n > 1: staged.append("0 STEP")
                    staged += [f"0 // Step {n}. {' '.join(step['text'][0])}", *(lines[r-1] for r in refs)]
            (folder / name).write_text("\n".join(staged)+"\n", encoding="utf8", newline="\n")

        if any(step["refs"] for step in plan[finished:]):
            changed = len(notes)-len(book.get("add", []))
            stage(model, plan[:finished], notes[:changed])
            stage("option.ldr", plan, [f"0 // The robot with the option of steps {finished+1} to {len(plan)}, without the parts that come off for it."]
                  + notes, {r for step in plan[finished:] for r in step.get("away", [])})
        else:
            stage(model, plan, notes)
        known = json.loads((folder/"views.json").read_text(encoding="utf8")) if (folder/"views.json").is_file() else {}
    def texts():
        views = {} if stable else json.loads((folder/"sights.json").read_text(encoding="utf8")) if (folder/"sights.json").is_file() else {}
        build, public = [f"# {a.model}: building order by Brick Studio", ""], ["  chapters:"]
        q = lambda t: json.dumps(t, ensure_ascii=False)
        if stable:
            from book import heading, box, load as read_json, GUIDES
            lengths = read_json(GUIDES / "lengths.json")
            build = heading(a.model, book["reader"])
            public[:0] = [f"  {k}: {q(v)}" for k, v in book["reader"].items()]
        orders, readers = ({o: [] for o in options}, {o: [] for o in options}) if stable else ({}, {})
        prefix = "../../../../../studio/guides/lessons/cad-tracked" if stable else "steps"
        for n, step in enumerate(plan, 1):
            got = tray([parts[r-1] for r in step["refs"] if r not in step.get("again", [])], step.get("cables", {}))
            if stable:
                for option, included in options.items():
                    if step["id"] not in included:
                        continue
                    order = orders[option]
                    if order:
                        order.append("0 STEP")
                    order.append(f"0 // {n} {step['id']}")
                    for ref in step["refs"]:
                        order.extend([f"0 !BRICKSTUDIO ID {ref}", lines[ref-1]])
                    readers[option].append({
                        "id": step["id"], "text": step["text"],
                        **({"optional": step["optional"]} if "optional" in step else {}),
                        "parts": {k: int(v) for k, v in (t.split(":") for t in got.split())},
                        "pictures": [f"steps/{a.model}-step-{n:02}.png"]})
            if "chapter" in step:
                build += [f"## {' · '.join(step['chapter'])}", ""]
                public += [f"    - title: [{', '.join(map(q, step['chapter']))}]", "      steps:"]
            build += [f"### {n} / {len(plan)}", ""]
            if stable:
                build.extend(box(got, lengths))
                build += [f"![{n}]({prefix}/{a.model}-step-{n:02}.png)", ""]
            build += [*(f"**{lang}**\n\n" + "".join(f"{i}. {x}\n" for i, x in enumerate(t, 1)) for lang, t in zip(LANGS, step["text"], strict=True)),
                      *([] if stable else [got.replace(":", " × "), ""]), *([f"Page {step['page']} of the author's guide.", ""] if "page" in step else []),
                      *([f"![{n}]({prefix}/{a.model}-step-{n:02}.png)", ""] if not stable and step.get("own", True) else [])]
            shows = step["refs"] or step.get("join") or step.get("plugs") or step.get("back")
            eye, second = seen(views, step, known)
            front = book.get("front") if n <= book.get("faces", len(plan)) else None
            view = side(front, step, eye)
            if book.get("front") and "only" in step: view = ["moduleView", *view]  # a group on the table
            if second and step.get("own", True): view += [other(front if view else None, eye, second)]
            what = ["takeOff"] if step.get("off") or step.get("unplug") else ["added"] if shows and (n == 1 or not book.get("front")) else []
            if n == 1: what = [] if a.model == "flipper-sumo" else [*what, "rings"]  # It starts with a motor on its own.
            hint = [] if view+what == ["added"] else [f"          hint: {' '.join(view+what)}" if view+what else "          hint: ''"]
            page = step.get("page") or (1 if n == finished and not ours else None)
            if step.get("own", True):
                public += [f"        - plate: {a.model}-step-{n:02}", *([f"          page: {page}"] if page else []), *([f"          tray: {got}"] if got else []), *hint]
            else:
                public += [f"        - page: {page}"]
            if stable and "optional" in step:
                public += [f"          optional: {q(step['optional'])}"]
            public += [f"          text: [{', '.join(q(chr(10).join(t)) for t in step['text'])}]"]
        outputs = {build_file: "\n".join(build), "public.yml": "\n".join(public)+"\n"}
        for target, value in outputs.items():
            if stable and a.check:
                if (folder / target).read_text(encoding="utf8") != value:
                    raise SystemExit(f"Stale {folder / target}")
            else:
                (folder / target).write_text(value, encoding="utf8", newline="\n")
        if stable and a.output and not a.check:
            for option in options:
                suffix = "-" + option if option else ""
                (folder / f"order{suffix}.ldr").write_text("\n".join(orders[option])+"\n", encoding="utf8")
                extra = {"extra": book["reader"]["extra"]} if "extra" in book["reader"] else {}
                data = json.dumps({**extra, "steps": readers[option]}, ensure_ascii=False)
                (folder / f"reader{suffix}.json").write_text(data, encoding="utf8")
        return views

    sights = texts()
    print(f"{a.model}: {len(plan)} steps, {len(parts)-(0 if stable else len(without))} parts, all used once")
    if not a.draw: return
    wanted = None
    if a.only:
        wanted = set()
        for token in a.only.split(","):
            if stable and token in names:
                wanted.add(names[token])
            elif stable and token == "cover":
                wanted.add(0)
            elif re.fullmatch(r"\d+(-\d+)?", token):
                start, end = int(token.split("-")[0]), int(token.split("-")[-1])
                if not 1 <= start <= end <= len(plan):
                    cli.error(f"Bad range {token}")
                wanted.update(range(start, end+1))
            else:
                cli.error(f"Unknown step {token}")
    jobs = [j for j in pictures(plan, parts, a.model) if not wanted or j[0] in wanted]
    from connections import Library  # noqa: PLC0415 - only for drawing
    import prepare  # noqa: PLC0415
    if stable:
        from lesson import LessonLibrary as Library, add_routes, routed
        if a.model == "im-possible-too":
            from lesson import WalkerLibrary as Library
    library = Library(a.draw / "ldraw-library.zip")
    prepare.BUILD = a.draw.resolve()
    if a.views or a.look:
        jobs = pictures(plan, parts, a.model)
    if a.look:
        look(a.draw / "ldraw-library.zip", [j for j in jobs if not wanted or j[0] in wanted], plan, known, folder)
        texts()
        return
    jobs = [pulled(library, j, plan[j[0]-1]) for j in jobs]
    if a.visibility:
        from lesson import visibility
        return visibility(library, jobs, plan)
    if a.check: return
    cover = book.get("cover") if stable and (not wanted or 0 in wanted) else None
    full = [parts[r-1] for r in cover["refs"]] if cover else []
    required = {p[0] for j in jobs for p in j[3]} | {p[0] for p in full}
    if stable and book.get("sockets"):
        required.update(parts[int(owner.split(":")[0])-1][0]
                        for pair in book["sockets"].values() for owner in pair)
        required.add("933c01")
    prepare.geometry(required, prefix=a.model+"-")
    source = prepare.BUILD / f"{a.model}-cad.json"
    if stable:
        add_routes(source, book.get("routes", {}), book.get("routeEnds"), {ref+1: row for ref, row in parts.items()}, book.get("flat"))
    if cover:
        full = routed(full, cover.get("routes", []), book.get("routes"))
        render([[str(folder / f"{a.model}.png"), cover["eye"], full, 0, False, [], False, [], None, 720]], source)
    if a.views:
        return pick(plan, [j[:7] for j in jobs], folder, prepare.BUILD / f"{a.model}-cad.json", known if a.keep else {})
    (folder / "steps").mkdir(exist_ok=True)
    if jobs:
        if stable and book.get("sockets"):
            from lead_views import socket_panels
            socket_panels(book, parts, source, folder / "steps", {job[0] for job in jobs})
        draw(jobs, plan, parts, sights, known, library, folder/"steps", source, book.get("routes", {}))


def render(tasks, source):
    """tasks: [file, eye, rows, before, new parts there?, arrows, upside down?, rings, focus, size] for renderer.cjs."""
    script = ("process.env.EV3_CAD_SOURCE=process.argv[1];const{render}=require(process.argv[2]);"
              "for(const [file,eye,rows,before,fresh,arrows,down,rings,focus,size,tags,over] of JSON.parse(require('fs').readFileSync(0,'utf8')))"
              "{const s=render(rows,eye,size,file,2,[0,down?1:-1,0],before,{outline:fresh?'all':false,seams:true,arrows,rings,focus,tags,...(over?{over}:{})});"
              "console.log(JSON.stringify({parts:[...s],heads:s.heads,grid:s.grid,size:s.size,scale:s.scale,labels:s.labels}))}")
    out = subprocess.run(["node", "-e", script, str(source), str(HERE.parents[1] / "renderer.cjs")], input=json.dumps(tasks), text=True, check=True, capture_output=True)
    return [json.loads(line) for line in out.stdout.splitlines()]


def span(points, eye):
    """Width and height of points in the picture."""
    f = np.array(eye, float)/np.linalg.norm(eye)
    r = np.cross([0, -1, 0], f)
    r /= np.linalg.norm(r)
    return np.ptp(np.array(points, float).reshape(-1, 3) @ np.stack([r, np.cross(r, f)]).T, 0)


def box(library, rows):
    """The corners of each part."""
    out = []
    for part, _, at, m in rows:
        p = library.triangles(part+".dat").reshape(-1, 3)
        low, high = p.min(0), p.max(0)
        corners = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
        out.append(corners @ np.reshape(m, (3, 3)).T+np.array(at))
    return np.concatenate(out)


SMALL = 45  # A ring that is less than this many pixels wide in a picture of 1200 gets a close-up.


def draw(jobs, plan, parts, sights, known, library, folder, source, routes=None):
    from sight import look as check_view  # noqa: PLC0415
    tasks, extra = [], {}
    for n, file, _, rows, before, new, arrows, more in jobs:
        step = plan[n-1]
        eye, second = seen(sights, step, known)
        down, rings, focus = bool(step.get("flip")), [], None
        if more:
            view = check_view(library, more[0], more[1], more[2], arrows, [eye, second], search=False)
            for name in ("rings", "rings2"):
                view[name] = [*view[name], *step.get("rings", [])]
            rings = view["rings"]
            points = [r[0] for r in rings]+[p for arrow in arrows for p in arrow]
            if new and rings and before and not step.get("turned") and step.get("closeup", True):
                points = [*points, *box(library, rows[before:]).tolist()]
                whole, near = 1188/max(span(box(library, rows), eye)), 1188/max(160, *(span(points, eye)+60))
                if 18*whole < SMALL and near > 1.3*whole:
                    focus = points
            if second:
                about = view["need"]+[p for arrow in arrows for p in arrow
                                      if not view["need"] or min(np.linalg.norm(np.array(arrow[1])-q) for q in np.array(view["need"])) < 60] + step.get("secondFocus", [])
                middle = np.mean(about, 0)
                about += (middle+130*np.concatenate([np.eye(3), -np.eye(3)])).tolist()  # Enough of the robot to know the place.
                if step.get("secondWhole"):
                    about = None
                elif step.get("secondCrop"):
                    about = step["secondCrop"]
                extra.setdefault(n, []).append(("second", [str(folder/file.replace(".png", "-second.png")), second, rows, before, bool(new), arrows, down, view["rings2"], about, 560]))
            if focus:
                extra.setdefault(n, []).append(("whole", [str(folder/file.replace(".png", "-whole.png")), eye, rows, before, bool(new), [], down, [], None, 300]))
        if step.get("turned"):
            wheel = [parts[r-1] for r in step["turned"]]
            axle, toward = np.reshape(wheel[0][3], (3, 3))[:, 2], np.array(eye)/np.linalg.norm(eye)
            along = (toward+1.2*axle*(1 if axle @ toward > 0 else -1)).tolist()  # Look nearly along the axle, from the side that the drawing shows.
            for way, shown in (("right", wheel), ("wrong", turned(wheel))):
                extra.setdefault(n, []).append((way, [str(folder/file.replace(".png", f"-{way}.png")), along, shown, 0, True, [], False, [], None, 400]))
        if step.get("routes"):
            from lesson import routed
            # Fade cables that stay as they are in this step.
            fixed = step.get("fixedRoutes", [])
            rows = routed(rows[:before], fixed, routes) + rows[before:]
            before += len(fixed)
            rows = routed(rows, [route for route in step["routes"] if route not in fixed], routes)
            if not new and step.get("away"):
                before = len(rows) - len(step["routes"]) + len(fixed)
            # Keep the same cable poses and fading in a second view or a locator.
            for kind, panel in extra.get(n, []):
                if kind in ("second", "whole"):
                    panel[2:4] = rows, before
            # A second camera can show the offset catch on a single loose plug.
            # Include the lead in the crop and keep the arrow and socket in view.
            if second and not step.get("secondWhole") and len(new) == 1 and rows[before][0] == "933c01":
                ends = [rows[before][2], *[arrow[1] for arrow in arrows]]
                reach = 40 * np.concatenate([np.eye(3), -np.eye(3)])
                for kind, panel in extra[n]:
                    if kind == "second":
                        panel[8] = (np.array(ends)[:, None, :] + reach).reshape(-1, 3).tolist()
        tasks.append([str(folder/file), eye, rows, before, bool(new), arrows, down, rings, focus, 1200, step.get("tags"), step.get("over", False)])
    out = render(tasks, source)
    if extra: render([task for step in extra.values() for _, task in step], source)
    for (n, file, _, _, _, new, arrows, _), task, found in zip(jobs, tasks, out, strict=True):
        small = {kind: Path(job[0]) for kind, job in extra.get(n, [])}
        if found.get("labels"):
            from lesson import annotate
            pixels, chunks = read(folder/file)
            write(folder/file, annotate(pixels, found["labels"]), chunks)
        said = ""
        if "whole" in small:
            picture = read(small["whole"])[0]
            said = ", close-up"+("" if corner(folder/file, picture, found["grid"]) else " without room for the whole robot")
        panels = [framed(read(small["second"])[0])] if "second" in small else []
        if "right" in small: panels += compare(small["right"], small["wrong"])
        step = plan[n-1]
        for detail in ([step["detail"]] if step.get("detail") else []) + step.get("details", []):
            from cutaway import cutaway
            # A partly inserted shaft must stop at the same depth in both pictures.
            section = parts
            if step.get("stay"):
                section = parts.copy()
                for ids, vector in step["stay"]:
                    for ref in ids:
                        name, colour, at, turn = parts[ref-1]
                        section[ref-1] = [name, colour, np.add(at, vector).tolist(), turn]
            panels.append(framed(cutaway(library, section, detail)))
        panels += [framed(p) for p in plan[n-1].get("panels", [])]
        if panels: beside(folder/file, panels)
        for path in small.values(): path.unlink(missing_ok=True)
        own = {*plan[n-1]["refs"], *(f"plug {w}" for w in plan[n-1].get("plugs", []))} if len(plan[n-1]["refs"]) < 20 else ()
        hidden = [f"{r} {parts[r-1][0] if isinstance(r, int) else ''} ({s} px)" for r, s in zip(new, found["parts"][:len(new)]) if s < 150 and r in own]
        print(f"step {n}: {len(new)} new, {len(arrows)} arrows, {len(task[7])} rings"+said+(", second view" if "second" in small else "")+(", barely visible: " + ", ".join(hidden) if hidden else "")
              + "".join(f", arrow {i} hides its head" for i, (share, _) in enumerate(found["heads"], 1) if share < .5 and not task[7] and "second" not in small)
              + "".join(f", arrow {i} is seen end-on" for i, (_, long) in enumerate(found["heads"], 1) if long < 45))


if __name__ == "__main__":
    main()
