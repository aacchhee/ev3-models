"""Draw SPIK3R with the bonus renderer, using stable IDs even for a loose unit."""
from collections import Counter
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
CAD = FAMILY.parents[2]
sys.path[:0] = [str(FAMILY), str(FAMILY.parent), str(CAD / "bonus"), str(CAD)]
import step_plan
import bonus
from pull import Library, pull

COPY = ("Original design by LEGO. LDraw model by Philippe Hurbain (Philo), adapted under CC BY 2.0. "
        "Redrawn by Brick Studio. Guide redesign and drawings by Andrey Chesnokov, CC BY-SA 4.0.")
COLOURS = {"A": 1, "B": 25, "D": 4, "4": 2}


class DrawingLibrary(Library):
    def holes(self, part):
        # The 42610 counterbore starts at Z = ±8. The visible lip ends at ±10.
        if part == "42610.dat":
            return [(np.array([0., 0., 10.]), np.array([0., 0., -10.]))]
        if part == "32009.dat":
            # The free pin of each claw block seats in the long slot between the bends.
            return [*super().holes(part), (np.array([15., 10., -25.]), np.array([15., -10., -25.]))]
        return super().holes(part)


def row(line):
    f = line.split()
    return [f[-1][:-4], int(f[1]), list(map(float, f[2:5])), list(map(float, f[5:14]))]


def pictures(plan, rows, frames):
    reader = plan["reader"].copy()
    reader["steps"] = []
    reader["cables"] = dict(sum((Counter(s.get("cables", {})) for s in plan["steps"]), Counter()))
    for n, frame in enumerate(frames, 1):
        s = frame.step
        plates = [f"steps/spik3r-{n:03}.png"]
        views = plan.get("views", {}).get(s["id"], [])
        count = len(views) + int("detail" in s) + int(s["id"] == "claw-test")
        plates += [f"steps/spik3r-{n:03}{chr(97+k)}.png" for k in range(count)]
        # The motor hub has its own angle but comes attached to the motor.
        parts = Counter("95658-15" if i == 4 else f"{rows[i][0]}-{rows[i][1]}" for i in s["refs"] if i != 5)
        reader["steps"].append(dict(text=[" ".join(actions) for actions in s["text"]],
                                    pages=[s["page"]]*2, pictures=plates, parts=dict(parts),
                                    **{key: s[key] for key in ("cables", "optional") if key in s}))
    return reader


def manual(plan, data):
    url = data["source"]
    extra = (
        " Step 397 and the battery instructions are new and have no booklet links.",
        " Trinn 397 og batteriveiledningen er nye og har ingen lenker til heftet.",
        " Шаг 397 и указания по замене батареек добавлены здесь, поэтому ссылок на буклет у них нет.",
        " Schritt 397 und die Anleitung zum Batteriewechsel sind neu und haben keine Links zum Heft.")
    intro = [text.format(more + note) for text, more, note in zip(bonus.SITE_INTRO, bonus.SMALLER, extra)]
    lines = ["# SPIK3R", f"LEGO MINDSTORMS EV3 · 31313 · [PDF]({url}) · "
             "[LDraw](model.ldr) · [Credits](CREDITS.md) · [Parts](PARTS.md)",
             "LDraw model by Philippe Hurbain (Philo), adapted under [CC BY 2.0]"
             "(https://creativecommons.org/licenses/by/2.0/).",
             bonus.captions(intro), "![SPIK3R](spik3r-reference.png)"]
    chapters = ["spik3r:"]
    built = sum(not s.get("optional") for s in data["steps"])
    for n, (step, shown) in enumerate(zip(plan["steps"], data["steps"]), 1):
        if "chapter" in step:
            lines.append("## " + " · ".join(step["chapter"]))
            chapters += ["  - title: " + json.dumps(step["chapter"], ensure_ascii=False), "    steps:"]
        page = step["page"]
        tray = {**shown["parts"], **shown.get("cables", {})}
        title = f"{n} / {built}" if n <= built else f"2.{n-built}"
        lines.append(f"### {title}")
        references = [f"[PDF {page}]({url}#page={page})"] if n <= built and step["id"] != "load" else []
        references.extend(f"{v} × `{k}`" for k, v in tray.items())
        if references:
            lines.append(" · ".join(references))
        lines.append(bonus.captions(shown["text"]))
        for filename in shown["pictures"]:
            lines.append(f"![SPIK3R · {Path(filename).stem[7:]}]({filename})")
        chapters += ["      - plate: " + Path(shown["pictures"][0]).stem,
                     "        text: " + json.dumps(shown["text"], ensure_ascii=False)]
    return "\n\n".join(lines)+"\n", "\n".join(chapters)+"\n"


def translated(item, delta):
    return [*item[:2], (np.array(item[2])+delta).tolist(), item[3]]


def claw_path(library, rows, dest, fields, source, page):
    """Project the two unloaded claws at equal scale from above."""
    from PIL import Image, ImageDraw, PngImagePlugin
    faces = {}
    for i in range(307, 331):
        part, _, xyz, basis = rows[i]
        mesh = np.asarray(library.triangles(part + '.dat')).reshape(-1, 3)
        faces[i] = (mesh @ np.reshape(basis, (3, 3)).T + xyz)[:, [0, 2]]
    pivots = [np.asarray(rows[i][2])[[0, 2]] for i in (332, 331)]

    def position(i, angle):
        side = int(i >= 319)
        c, s = np.cos(angle), np.sin(-angle if side else angle)
        return (faces[i] - pivots[side]) @ [[c, -s], [s, c]] + pivots[side]

    # Solve for first tooth contact on the plane of symmetry.
    lo, hi = 0., np.pi / 4
    for _ in range(32):
        angle = (lo + hi) / 2
        if position(317, angle)[:, 0].min() > 0:
            lo = angle
        else:
            hi = angle
    size = 1080
    path = Image.new('RGB', (size, 840), 'white')
    pen = ImageDraw.Draw(path)
    origin = np.array([size // 2, 1080])
    def paint(angle, cover=False):
        for i in faces:
            points = np.rint(position(i, angle)*1.86 + origin).astype(int)
            ink = '#bce2f5' if cover else ('#c52630' if rows[i][1] == 4 else '#223444')
            for triangle in points.reshape(-1, 6).tolist():
                pen.polygon(triangle, fill=ink)
    for angle in np.linspace(0, lo, 45):
        paint(angle, True)
    for x in range(0, size, 72):
        pen.line((x, 0, x, 840), '#d8e5ec', 2)
    for y in range(0, 840, 72):
        pen.line((0, y, size, y), '#d8e5ec', 2)
    result = Image.new('RGB', (size, 2556), 'white')
    for j, angle in enumerate((0., lo/2, lo)):
        panel = path.copy()
        pen = ImageDraw.Draw(panel)
        paint(angle)
        for pivot in pivots:
            x, y = pivot*1.86 + origin
            pen.ellipse((x-16, y-16, x+16, y+16), fill='#ffffff', outline='#098454', width=7)
        result.paste(panel, (0, j*858))
    info = PngImagePlugin.PngInfo()
    for k, v in {**fields, 'Source': source + '#page=' + str(page)}.items():
        info.add_text(k, v)
    result.save(dest, pnginfo=info)



def right_or_wrong(panels, dest, fields):
    """Join two finished drawings. The left one has a tick, the right one a cross."""
    from PIL import Image, ImageDraw, PngImagePlugin
    right, wrong = (Image.open(p).convert("RGB") for p in panels)
    w, h = right.size
    if wrong.size != (w, h):
        raise ValueError("Frame both drawings alike")
    result = Image.new("RGB", (2*w + 48, h + 104), "white")
    pen = ImageDraw.Draw(result)
    for x, panel, ink in ((0, right, "#00894f"), (w + 34, wrong, "#c93324")):
        result.paste(panel, (x + 7, 7))
        pen.rectangle((x, 0, x + w + 13, h + 103), outline=ink, width=5)
        middle = x + w//2 + 7
        if panel is right:
            pen.line([(middle - 32, h + 54), (middle - 10, h + 78), (middle + 32, h + 30)], fill=ink, width=14)
        else:
            for sign in (1, -1):
                pen.line([(middle - sign*24, h + 30), (middle + sign*24, h + 78)], fill=ink, width=14)
    info = PngImagePlugin.PngInfo()
    for k, v in fields.items():
        info.add_text(k, v)
    result.save(dest, pnginfo=info)


def rotate_group(rows, refs, centre, rotation):
    """Pose a movable group for just this illustration."""
    for i in refs:
        part, colour, location, axes = rows[i]
        rows[i] = [part, colour, (centre + rotation @ (location - centre)).tolist(),
                   (rotation @ np.reshape(axes, (3, 3))).ravel().tolist()]


def at_index(rows, spec):
    from scipy.spatial.transform import Rotation
    rows = rows.copy()
    hub = np.array(rows[spec["hub"]][2])
    joint = np.array(rows[spec["joint"]][2])
    angle = np.arctan2(*(joint-hub)[[2, 1]]) + np.pi
    rotate_group(rows, spec["refs"], hub, Rotation.from_euler("x", -angle).as_matrix())
    return rows


def swing_link(drawn, j, swing):
    """The inner socket is already on its ball. Rotate the outer socket about it."""
    from scipy.spatial.transform import Rotation
    pivot = np.array(drawn[j][2])
    arm = np.reshape(drawn[j][3], (3, 3))[:, 2] * swing["length"]
    axis = np.cross(arm, [0, -1, 0])
    rotation = Rotation.from_rotvec(axis / np.linalg.norm(axis) * np.deg2rad(swing["angle"]))
    rotate_group(drawn, [j], pivot, rotation.as_matrix())
    return [(pivot + (rotation ** t).apply(arm)).tolist() for t in (.73, .6, .46, .32, .2)]


def run(args, work):
    plan, lines, frames = step_plan.load(HERE)
    rows = {i: row(line) for i, line in lines.items()}
    data = pictures(plan, rows, frames)
    ordered = [i for f in frames for i in f.step["refs"]]
    if list(rows) != ordered:
        raise ValueError("Keep the LDraw rows in the order of the trays")
    destination = args.output or HERE
    destination.mkdir(parents=True, exist_ok=True)
    steps = {s["id"]: n for n, s in enumerate(plan["steps"], 1)}
    selected = set(args.only.split(",")) if args.only else set()
    issues = []
    def report(n, kind, value):
        issues.append((n, kind, value))
        print(n, kind, value, flush=True)

    def save(path, text):
        if args.check:
            if (destination/path).read_text(encoding="utf8") != text:
                raise ValueError(f"Regeneration differs for {path}")
        else:
            (destination/path).write_text(text, encoding="utf8")

    if not selected:
        book, chapters = manual(plan, data)
        save("BUILD.md", book)
        save("assemblies.yml", chapters)
        save("reader.json", json.dumps(data, indent=1, ensure_ascii=False)+"\n")
        save("pages.csv", "Step,ID,PDF page\n" + "".join(
            f"{n},{s['id']},{s['page']}\n" for n, s in enumerate(plan["steps"], 1)))
    if not args.render:
        if args.check:
            from PIL import Image
            for name in ["spik3r-reference.png", *(p for s in data["steps"] for p in s["pictures"])]:
                with Image.open(destination/name) as im:
                    if COPY not in im.text.get("Copyright", ""):
                        raise ValueError(f"Missing credit on {name}")
                with Image.open(destination/name) as im:
                    im.verify()
        return

    import holes
    import sections
    import cables
    import prepare
    library = DrawingLibrary(args.render / "ldraw-library.zip")
    class DrawingLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            # Leave a straight tail on a plug pulled back for an insertion drawing.
            if any(out):
                points = np.array(way["points"], float)
                for end, distance, sequence in zip(cables.ENDS, out, (points, points[::-1])):
                    if not distance:
                        continue
                    pose = self.seat(rows[self.table[name][end]], name if end == "brick" else None)
                    if name == "A" and end == "device":
                        for j, scale in enumerate([1, 1, 1, .8, .2], 1):
                            sequence[j] += distance*scale*pose[:3, 2]
                        continue
                    sequence[1] = pose[:3, 3] + (distance + 26)*pose[:3, 2]
                    sequence[2] += .75*distance*pose[:3, 2]
                way = dict(way, points=points)
            return super().curve(name, way, rows, out)

    leads = DrawingLeads(library, {
        port: {**lead, "ways": [(steps[name], way) for name, way in lead["ways"]]}
        for port, lead in plan.get("leads", {}).items()})
    fields = dict(Copyright=COPY, License="LDraw parts only: "+bonus.LIBRARY)
    jobs, labels, comparisons = [], {}, []

    def parts_at(shifts):
        return {i: translated(item, shifts[i]) if i in shifts else item for i,item in rows.items()}

    for n, frame in enumerate(frames, 1):
        s = frame.step
        name = s["id"]
        if selected and name not in selected and str(n) not in selected:
            continue
        media = data["steps"][n-1]["pictures"]
        shifts = {int(i): v for i, (start, stop, v) in plan.get("parked", {}).items()
                  if steps[start] <= n < steps[stop]}
        if name in ("lift", "lid"):
            shifts.update({i: plan["lift"]["vector"] for i in plan["lift"]["refs"]})
        seated = parts_at(shifts)
        if name in plan["tailIndex"]["steps"]:
            seated = at_index(seated, plan["tailIndex"])
        swing = plan["swings"].get(name)
        if swing and "lift" in swing:
            from scipy.spatial.transform import Rotation
            lift = swing["lift"]
            rotate_group(seated, lift["refs"], np.array(seated[lift["pivot"]][2]),
                         Rotation.from_euler("z", lift["angle"], degrees=True).as_matrix())
        if name == "claw-test":
            claw_path(library, rows, destination/media[-1], fields, data["source"], s["page"])
        if "detail" in s:
            detail = s["detail"]
            section = [seated.get(i) for i in range(1, max(rows)+1)]
            sections.draw(library, section, detail, destination/media[-1],
                          {**fields, "Source": data["source"]+f"#page={s['page']}"})
        base_moves = s.get("pull", []) + s.get("slide", []) + s.get("off", [])

        if name == "power-off":
            base_moves = plan["removeForCheck"]
        previous = list(dict.fromkeys(frame.before + s["refs"] + s.get("join", [])))
        expected, seen = set(), set()
        views = [{"eye":s["eye"], "zoom":s.get("closeup", 0)}, *plan.get("views", {}).get(name, [])]
        for k, v in enumerate(views):
            if "wrong" in v:  # The finished joint beside the same view with some parts in the wrong place.
                order = sorted(v["refs"], key=v["bright"].__contains__)
                panels = []
                for label, places in (("right", {}), ("wrong", v["wrong"])):
                    scene = [[*seated[i][:2], places.get(str(i), seated[i][2]), seated[i][3]] for i in order]
                    panels.append(work/f"{label}-{n}.png")
                    jobs.append([str(panels[-1]), v["eye"], scene, len(order)-len(v["bright"]), 700, s["page"],
                                 [], v["zoom"], [], False, 0, []])
                comparisons.append((panels, destination/media[k], {**fields, "Source": data["source"]+f"#page={s['page']}"}))
                continue
            moves = v.get("moves", base_moves)
            bright = set(s["refs"] + s.get("join", []) + [i for a, _ in moves for i in a])
            if name == "load":
                bright.update([5, 64, 334, 336, 338, 339])
            if name == "claw-test":
                bright.update([334, 336, 338, 339])
            bright.update({"seat-axles": [195, 212], "front-lock": [285, 288],
                           "rear-lock": [230, 234], "lift": plan["lift"]["refs"]}.get(name, []))
            eye = v["eye"]
            shown = v.get("refs", previous)
            if name == "lid":
                # The EV3 was lifted out in 401. Show only that separate assembly.
                shown = plan["views"]["lid"][0]["refs"]
            if name == "load":
                # The three loose kit balls stay in storage.
                shown = [i for i in shown if i not in s["join"]]
            if not set(shown) <= set(previous):
                raise ValueError((n, "not yet placed", set(shown)-set(previous)))
            order = sorted(shown, key=bright.__contains__)
            prior = len(set(order)-bright)
            rest = [seated[i] for i in order]
            pairs = [([order.index(i) for i in seq if i in order], delta) for seq, delta in moves]
            try:
                drawn, arrows = pull(library, rest, pairs, list(map(str, order)))
            except ValueError as exc:
                report(n, "pull", str(exc))
                continue
            if "path" in v:
                arrows = [v["path"]]
            if swing:
                arrows = [swing_link(drawn, order.index(s["refs"][0]), swing)]
            if s.get("off") or v.get("remove") or (name == "power-off" and not k):
                arrows = [line[::-1] for line in arrows]
            if not k or not v.get("moves"):
                arrows.extend(s.get("arrows", []))
            if name == "lid":
                j = order.index(76)
                _, colour, place, turn = drawn[j]
                def spot(x, y, z):
                    return (np.reshape(turn, (3, 3)) @ [x, y, z] + place).tolist()
                drawn[j] = ["99141c01", colour, place, turn]
                gap = plan["lift"]["lid"]
                drawn.append(["99143", 71, spot(0, 90+gap, 0), turn])
                # LDraw 99143, s/11142s01, latch grip centre x 86 and z ±50.
                arrows += [[spot(130, 85+gap, z), spot(88, 85+gap, z)] for z in (-50, 50)]
            # A lead on the moving unit shares the translation of the device.
            shifted = []
            for port, lead in leads.table.items():
                way, _ = leads.way(port, n)
                if way and lead["device"] in order:
                    j = order.index(lead["device"])
                    delta = np.subtract(drawn[j][2], seated[lead["device"]][2])
                    if delta.any():
                        shifted.append((way, way["points"]))
                        way["points"] = np.add(way["points"], delta).tolist()
            # Clear the horns beside port 4 before presenting the plug.
            cables.OUT = 32 if name == "plug-four" else 46
            cords = leads.picture(n, dict(zip(order, drawn)), bool(s.get("optional")), eye, seated=v.get("seated", False))
            for way, original in shifted:
                way["points"] = original
            if v.get("seated"):
                drawn, arrows = rest, []
            marks = []
            if moves and not s.get("optional") and not v.get("seated") and not v.get("remove"):
                marks, all_marks, hidden, better = holes.look(
                    library, rest, drawn, [order.index(i) for i in s["refs"] if i in order],
                    list(range(prior,len(order))), eye, args.suggest,
                    [order.index(i) for a,_ in s.get("slide", []) for i in a if i in order],
                    [solid for *_, solids in cords for solid in solids])
                def key(t):
                    return (t[0], order[t[1]], *t[2:])
                expected.update(key(t) for t in all_marks if t[0] != "part")
                seen.update(key(t) for t in all_marks-hidden)
                if better:
                    print(n,k,"other sides", [(lost,side) for lost,_,side,_ in better[:3]],flush=True)
            if name == "claw-bridge":
                import socket_marks
                for x, i in [(-60, 328), (60, 307)]:
                    ends = np.array([[x, -68, -220], [x, -48, -220]])
                    normal = np.array([0, -1, 0])
                    marks.append(socket_marks.renderer_mark(ends[0], normal,
                                 socket_marks.cross_arm(library, seated[i], ends)))
                    marks.append([[x, -178, -220], [0, -1, 0]])
            if name == "claw-test":
                marks.append([[0, -38, -286], [0, 0, -1]])
            if name == "load" and k:
                if k == 1:
                    marks.extend([[[x, -38, -292], [0, 0, -1]] for x in (-20, 20)])
                else:
                    for i in (5, 64):
                        marks.append([[84, *seated[i][2][1:]], [1, 0, 0]])
            if name == "lid":
                for z in (-50, 50):
                    marks.append([spot(87, 85+gap, z), list(np.reshape(turn, (3, 3))[:, 0])])
            faint, new, tags, devices, plugs = [], [], [], [], []
            for port, cable, fresh, lines_, tags_, _ in cords:
                (new if fresh else faint).append([cable[0], COLOURS[port], *cable[2:]])
                if name == "plug-four" and port == "4":
                    # Port 4 is outermost. Put its short insertion arrow beside the plug.
                    lines_ = (np.array(lines_) + [28, -18, -6]).tolist()
                devices.extend([port]*len(lines_))
                tags.extend((letter, at, arrow+len(plugs) if arrow>=0 else arrow) for letter,at,arrow in tags_)
                plugs.extend(lines_)
            labels[media[k]] = (n, devices, order[prior:])
            jobs.append([media[k], eye, drawn[:prior]+faint+drawn[prior:]+new, prior+len(faint),
                         1200 if not k else 900, s["page"], arrows+plugs, v.get("zoom", 0),
                         marks, v.get("close",False),len(plugs),tags])
        if expected-seen:
            report(n,"hidden",sorted(expected-seen))
        if args.suggest:
            print(n,"draw",name,flush=True)
    if not selected or "cover" in selected:
        cover = plan["cover"]
        indexed = at_index(rows, plan["tailIndex"])
        done = [indexed[i] for i in cover["refs"]]
        latest = max(n for n,s in enumerate(plan["steps"],1) if not s.get("optional"))
        done.extend([item[0],COLOURS[p],*item[2:]] for p,item,*_ in leads.picture(latest,rows,seated=True))
        jobs.append(["spik3r-reference.png",cover["eye"],done,0,1200,1])
    prepare.BUILD = work
    prepare.geometry({r[0] for r in rows.values()} | {"933c01", "99141c01", "99143"})
    mesh = work/"cad.json"
    mesh.write_text(json.dumps(json.loads(mesh.read_text()) | leads.shapes))
    if not selected or not args.check:
        authors = json.loads((work/"cad-credits.json").read_text())
        save("PARTS.md", "# LDraw credits for SPIK3R\n\n[Library terms]("+bonus.LIBRARY+")\n\n"+
             "".join(f"- {a} — "+", ".join(f"`{p}`" for p in authors[a])+"\n" for a in sorted(authors)))
    package = dict(mesh=str(mesh),dest=str(destination.resolve()),author="LEGO",url=data["source"],
                   jobs=jobs,details={},credit=COPY,outline=True,draft=True)
    result = subprocess.run(["node",str(FAMILY/"bonus.cjs")],input=json.dumps(package),
                            text=True,capture_output=True,check=False)
    if result.returncode:
        raise RuntimeError(result.stderr)
    for problem in result.stderr.splitlines():
        report("arrow","area",problem)
    for pair in comparisons:
        right_or_wrong(*pair)
    best, plugareas = Counter(), Counter()
    for path, counts in json.loads((destination/"visible.json").read_text()).items():
        if path in labels:
            n, _, changed = labels[path]
            for i, a in zip(changed, counts):
                if i in frames[n-1].step["refs"]:
                    best[n,i] = max(best[n,i],a)
    for path, (areas, tags) in json.loads((destination/"plugs.json").read_text()).items():
        if tags:
            cables.annotate(destination/path,tags)
        n, devices, _ = labels[path]
        for i,(port,a) in enumerate(zip(devices,areas)):
            plugareas[n,port,i] = max(plugareas[n,port,i],a)
    for key, area in best.items():
        if area < 300:report(key,"part",area)
    for key, area in plugareas.items():
        if area < 150:report(key,"plug",area)
    for f in ["visible.json","plugs.json"]:
        (destination/f).unlink()
    print(f"{len(jobs)} views plus sections, {len(issues)} findings")
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render",type=Path)
    cli.add_argument("--only",help="Comma-separated step names, numbers or cover")
    cli.add_argument("--check",action="store_true")
    cli.add_argument("--suggest",action="store_true")
    cli.add_argument("--output",type=Path)
    with TemporaryDirectory() as tmp:
        run(cli.parse_args(), Path(tmp))
