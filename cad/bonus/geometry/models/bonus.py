"""Build independent, static LEGO 31313 review manuals from local placements."""
from collections import Counter
from hashlib import sha256
import argparse
import json
import math
from pathlib import Path
import re
import runpy
from string import ascii_lowercase
import subprocess
import sys
from tempfile import TemporaryDirectory

from render import stages

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
import prepare
from pull import Library, joints as seated, outwards, pull

PAGES = dict(zip("rac3r robodoz3r bobb3e dinor3x ev3d4 ev3meg kraz3 mr-b3am plott3r wack3m".split(),
                 [32, 63, 72, 125, 128, 118, 124, 88, 59, 123]))
LANG = ("EN", "NB", "RU", "DE")
INTRO = (
    "Start with loose parts. Earlier parts appear pale. Open the linked pages for hidden joints and wiring. This reconstruction has not been physically tested.",
    "Start med løse deler. Tidligere monterte deler er blasse. Åpne de lenkede sidene for skjulte fester og kabler. Modellen er ikke fysisk testet.",
    "Начните с отдельных деталей. Ранее установленные детали показаны бледным цветом. Сверяйте скрытые соединения и проводку со страницами по ссылкам. Сборка не проверена на практике.",
    "Beginne mit losen Teilen. Bereits montierte Teile erscheinen blass. Prüfe verdeckte Verbindungen und Kabel auf den verlinkten Seiten. Der Aufbau wurde nicht praktisch getestet.")
# Site models outline light new parts, may show arrows and carry pictures of their hidden joints.
SITE_INTRO = (
    "Pale parts are already in place. New parts are in full colour, white and light grey ones with a thin dark line around them. Green arrows show where parts go.{} Each link opens the matching page of the LEGO booklet. This redrawn version has not been built with real bricks yet.",
    "Bleke deler sitter allerede på plass. Nye deler vises i full farge, hvite og lysegrå deler med en tynn mørk strek rundt. Grønne piler viser hvor delene skal.{} Hver lenke åpner riktig side i LEGO-heftet. Denne nytegnede versjonen er ikke bygd med ekte klosser ennå.",
    "Бледные детали уже установлены. Новые детали показаны в полном цвете, белые и светло-серые обведены тонкой тёмной линией. Зелёные стрелки показывают, куда вставлять детали.{} Каждая ссылка открывает нужную страницу инструкции LEGO. По этой перерисованной версии из настоящих деталей ещё не собирали.",
    "Blasse Teile sitzen schon. Neue Teile haben ihre volle Farbe, weiße und hellgraue zusätzlich eine dünne dunkle Linie. Grüne Pfeile zeigen, wohin die Teile kommen.{} Jeder Link öffnet die passende Seite im LEGO-Heft. Diese neu gezeichnete Fassung wurde noch nicht mit echten Steinen gebaut.")
SMALLER = (  # For models with DETAILS.
    " Smaller pictures show the same step from another side or in building order.",
    " Mindre bilder viser det samme trinnet fra en annen side eller i byggerekkefølge.",
    " Рисунки поменьше показывают тот же шаг с другой стороны или по порядку сборки.",
    " Kleinere Bilder zeigen denselben Schritt von einer anderen Seite oder in Baureihenfolge.")
CLEAR = 300  # Pixels of a new part that must show in one picture of its step.
LIBRARY = "https://library.ldraw.org/documentation/licenses-and-legal/legal-information"
COLLECTION = "https://robotsquare.com/2013/08/01/lego-mindstorms-ev3-bonus-models/"


def captions(texts):
    return "\n\n".join(f"**{k}** · {v}" for k,v in zip(LANG, texts))


def bill(parts, cables=()):
    counts = Counter((pid, color) for pid, color, *_ in parts)
    return " · ".join([f"{n} × `{pid}:{col}`" for (pid, col), n in sorted(counts.items())]
                      + [f"{n} × {length}" for length, n in dict(cables).items()])


def camera(eye):
    """[x, y, z] is the side the camera stands on. Three more numbers name the direction that is up."""
    a,b,c,x,y,z = eye if len(eye) == 6 else [*eye, 0, -1, 0]
    if not all(map(math.isfinite, (a,b,c,x,y,z))) or math.hypot(b*z-c*y, c*x-a*z, a*y-b*x) < .01:
        raise ValueError(("camera", eye))
    return eye


def offset(row, other):
    """Where the centre of the other part lies, seen from this one."""
    (_,_,at,m), (_,_,to,_) = row, other
    return [sum(m[3*k+i]*(to[k]-at[k]) for k in range(3)) for i in range(3)]


def turned(rings, sides=32):
    """LDraw quads of a round thing along Y. Each ring is (y, radius, colour of the face up to the next one)."""
    lines = []
    for (y,r,colour),(z,q,_) in zip(rings,rings[1:]):
        for i in range(sides):
            a, b = (2*math.pi*k/sides for k in (i,i+1))
            corners = [(r*math.cos(a),y,r*math.sin(a)),(r*math.cos(b),y,r*math.sin(b)),
                       (q*math.cos(b),z,q*math.sin(b)),(q*math.cos(a),z,q*math.sin(a))]
            lines.append(f"4 {colour} "+" ".join(f"{v:.4f}" for corner in corners for v in corner))
    return lines


def block(corners):
    """LDraw quads of a straight block between two corners, such as a strip of paper."""
    ends = list(zip(*corners))
    return ["4 16 "+" ".join(f"{v:g}" for a,b in ((0,0),(1,0),(1,1),(0,1))
                              for v in [dict([(axis,ends[axis][side]),((axis+1)%3,ends[(axis+1)%3][a]),((axis+2)%3,ends[(axis+2)%3][b])])[i] for i in range(3)])
            for axis in range(3) for side in (0,1)]


def generate(robot, tmp, library, check, draft=None, only=()):
    folder = HERE / robot
    catalogue = json.loads((HERE.parents[3] / "studio/guides/catalogue.json").read_text(encoding="utf8"))
    item = next(i for i in catalogue if i["id"] == robot and i["group"] == "Robotsquare")
    url, author, title = item["url"], item["author"], item["profiles"][0]["name"]
    source = runpy.run_path(str(folder / "assemble.py"))
    site, details, parked = source.get("SITE"), source.get("DETAILS", {}), source.get("PARKED", {})
    # PULL = {"05a": [([#n, ...], (x, y, z)), ...]} shows parts of that picture pulled out, with arrows.
    # They keep their full colour when an earlier step added them, such as a unit that goes in now.
    # ARROWS = {"05a": [(from, ..., to), ...]} adds arrows that pull.py can't find by itself.
    pulls, extra = source.get("PULL", {}), source.get("ARROWS", {})
    # ZOOM = {"05a": 80} frames the coloured parts and arrows of that picture with 80 LDU around them.
    # [80, 80, 80, 10] gives the left, right, top and bottom apart, where one side would stay empty paper.
    zoom = source.get("ZOOM", {})
    # CLOSE = {"05a": 80} does the same around the arrows and marks alone, for a unit too large to fit.
    close = source.get("CLOSE", {})
    # POSE = {"05a": [([#n, ...], move)]} draws parts of that picture in another place, such as a tray before it
    # swings down. move(position, matrix) returns both. PULL starts from there.
    poses = source.get("POSE", {})
    # PROPS = {"pen": (step, colour, (x, y, z), rings)} draws a thing that is no LEGO part from that step on,
    # a round one from its rings or a straight one, such as a strip of paper, from two corners,
    # wherever the part before that step shows. It is in no count and not in model.ldr. PULL can name it.
    props = source.get("PROPS", {})
    # GONE = [(112, 116, ids)] leaves parts and PROPS out of the pictures of these steps. OFF = {110} turns the arrows of PULL
    # around, away from the robot. Both are for steps at the end that take the model apart, such as to change the
    # batteries. BARE = {110} leaves out the second arrows on the far side of the parts that come off.
    # EXTRA = [(109, titles)] gives the steps from there on a section of their own on the website.
    gone, off, extras = source.get("GONE", []), source.get("OFF", ()), source.get("EXTRA", [])
    bare = source.get("BARE", ())
    # LID = {"124": (#n, 90)} opens EV3 brick #n in that picture. The lid for AA batteries is drawn this far below it.
    # A third number moves the two arrows from x = -90 to that x. The press tabs are at 90.
    lids = source.get("LID", {})
    cables = source.get("CABLES", {})  # {step: {length: count}}
    # MARKS = True puts a green ring or cross on every hole that takes a part. Each one has to show in a picture
    # of its step. UNSEEN = {step: {"hole": count}} accepts connections that no view can show.
    marked, unseen = source.get("MARKS"), source.get("UNSEEN", {})
    # A pin that sits in its part already in all pictures of the step gets one more small picture, pulled apart.
    # TURNS = {step: eye} sets the camera of that picture.
    # COVER = eye sets the camera of the finished robot, where the usual side hides its cables.
    turns = source.get("TURNS", {})
    # SECTIONS = {step: [{"axis": n, "show": [n, ...], "eye": [x, y, z]}]} adds a small side section as the last
    # pictures of a step. It shows how far shaft #n goes in. See cutaway.py of the lesson models for the options.
    sections = source.get("SECTIONS", {})
    # LEADS draws the cables, see cables.py. SWEEP(step) gives the triangles of moving parts in their other positions.
    leads = source.get("LEADS", {})
    joints = Library(library / "ldraw-library.zip") if library and (pulls or sections or leads) else None
    if leads and joints:
        import cables as wiring  # Needs Open3D, like holes.
        leads = wiring.Leads(joints, leads, pulls, poses)
    notice = source.get("COPYRIGHT_NOTICE")
    credit = notice or "Design rights retained by the original designer. LEGO instructions (c) The LEGO Group."
    if site:
        # Use the title and the copyright line on the cover of the booklet.
        author = site["designer"]
        notice = site.get("notice", f"design, building and programming instructions ©2013 {author}, made for The LEGO Group")
        credit = f"{site['title']} {notice}."
        if site["title"] != title:
            title += f" ({site['title']})"
    steps, eye, digest = source["STEPS"], camera(source["EYE"]), source["SHA256"].lower()
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Missing PDF digest")
    kind = "model" if "plan" in source else "review"
    lines = [f"0 {title} | LEGO MINDSTORMS EV3 31313 | static {kind}",
             "0 Name: model.ldr", f"0 // Design by {author}", f"0 // {url}",
             f"0 // PDF SHA256 {digest}", "0 // See CREDITS.md for scope and inferences."]
    covered = set()
    for n,(first,last,words,rows,*view) in enumerate(steps,1):
        # On the website a step may only move a finished unit or plug in a cable.
        if not 1 <= first <= last <= PAGES[robot] or not (rows or site) or len(view)>1:
            raise ValueError(("pages, view or parts", n))
        if len(words)!=4 or len(set(words))<3 or any(not w.strip() or "\n" in w for w in words):
            raise ValueError(("captions", n))
        covered.update(range(first,last+1))
        if n>1:
            lines.append("0 STEP")
        lines.extend([f"0 // {n} | PDF {first}-{last} | {words[0]}", *rows])
    if gaps := set(range(min(covered),max(covered)+1)) - covered:
        raise ValueError(("unmapped pages", sorted(gaps)))
    model = tmp / "model.ldr"
    model.write_bytes(("\n".join(lines)+"\n").encode())
    groups = stages(model, empty=bool(site))
    if len(groups) != len(steps):
        raise ValueError("LDraw step count")
    if cables and sum(map(Counter, cables.values()), Counter()) != Counter(site["cables"]):
        raise ValueError(("cables", cables, site["cables"]))
    jobs, parts, starts, fresh, selections, faults = [], [], [], {}, {}, []
    needed, covered_by = {}, {}  # Holes, pins and parts to see in each step, and those a picture shows.
    plugged = {}  # The plugs that go in or out in each picture.
    apart = set()  # The (pin, hole) pairs that some picture shows pulled apart.

    def scene(n, letter, pale, first, end):
        """Rows for a picture of step n, the number of pale ones among them and the #n of all.

        Parts first+1 to end are new. Parts that PULL moves have their full colour too. A pin in
        PARKED = {#n: (step, shift)} is drawn off its seat until the step that pushes it home.
        """
        bright = {i for ids,_ in pulls.get(f"{n:02}{letter}", []) for i in ids}
        bright |= {i for i,(step,_) in parked.items() if step == n}
        old, new = [], []
        absent = {i for since,until,ids in gone if since <= n <= until for i in ids}
        for i in (*pale, *range(first, end)):
            if i+1 in absent:
                continue
            pid, col, pos, m = parts[i]
            step, shift = parked.get(i+1, (0, ()))
            if n <= step:
                pos = [a+b for a,b in zip(pos,shift)]
            for ids,move in poses.get(f"{n:02}{letter}", []):
                if i+1 in ids:
                    pos, m = move(pos, m)
            row = [pid, col, list(pos), list(m)]
            (new if i >= first or i+1 in bright else old).append((i+1, row))
        return [row for _,row in old+new], len(old), [i for i,_ in old+new]

    def drawing(name, order, view, rows, prior, size, page, wired=True):
        """One job. Parts named in PULL move out along their way in and get arrows. wired is off for a unit on the table."""
        label = Path(name).stem.removeprefix(robot+"-")
        n = int(re.match(r"\d+",label)[0])
        faint, vivid = [], []
        for prop,(step,colour,pos,_) in props.items():
            if n >= step and source.get("PROP_ANCHOR", {}).get(prop, starts[step-1]) in order and not any(
                    prop in ids for since,until,ids in gone if since <= n <= until):
                ways = [way for ids,way in pulls.get(label,[]) if prop in ids]
                row = [prop,colour,[sum(v) for v in zip(pos,*ways)],[1,0,0,0,1,0,0,0,1]]
                (vivid if ways or n == step else faint).append(row)
        arrows = list(extra.get(label, []))
        flat = rows
        if joints and label in pulls:
            try:
                rows, found = pull(joints, rows, [([order.index(i) for i in ids if i not in props], way)
                                                  for ids, way in pulls[label]], [f"#{i}" for i in order])
                arrows = found+arrows
                if n in off:
                    moved = [row for i,row in zip(order,rows) if any(i in ids for ids,_ in pulls[label])]
                    lines = outwards(joints, moved, found)
                    arrows = (lines[::2] if n in bare else lines)+arrows[len(found):]
            except ValueError as fault:
                faults.append(f"{label}: {fault}")
        if marked and n < min([first for first,_ in extras], default=n+1):  # The way back in later does not count.
            shown = dict(zip(order,rows))
            apart.update((a,b) for a,b in pairs if a in shown and b in shown and
                         math.dist(offset(shown[a],shown[b]),offset(parts[a-1],parts[b-1])) > .1)
        if label in lids:
            brick, way, side = (*lids[label], -90)[:3]
            pid, colour, at, m = rows[order.index(brick)]
            spot = lambda x, y, z: [a+m[3*k]*x+m[3*k+1]*y+m[3*k+2]*z for k,a in enumerate(at)]
            rows = [["99141c01",*row[1:]] if i == brick else row for i,row in zip(order,rows)]
            if swing := source.get("LID_SWING", {}).get(label):
                # Pivot on the USB-side lugs. Positive opens the speaker side, negative closes it.
                theta = math.radians(abs(swing))
                c, s = math.cos(theta), math.sin(theta)
                pose = [v for a,b,d in zip(m[::3],m[1::3],m[2::3]) for v in (a*c+b*s,b*c-a*s,d)]
                vivid.append(["99143",71,spot(80*c-80,90+80*s,0),pose])
                for z in (-85,85):
                    arc = [spot(172*math.cos(theta*i/6)-80,90+172*math.sin(theta*i/6),z)
                           for i in range(1,6)]
                    arrows.append(arc if swing > 0 else arc[::-1])
            else:
                vivid.append(["99143",71,spot(0,90+way,0),m])
                arrows += [(spot(side,96,z),spot(side,70+way,z)) for z in (-90,90)]
        cords = leads.picture(n, dict(zip(order,rows)), n in off, view) if leads and joints and wired else []
        for _,row,new,*_ in cords:
            (vivid if new or not prior else faint).append(row)
        plugged[name] = [(n,lead,k) for lead,_,_,lines,*_ in cords for k in range(len(lines))]
        tagged = []
        for _,_,_,lines,tags,_ in cords:
            past = sum(tag[2] >= 0 for tag in tagged)
            # The finished robot in full colour stays free of letters. The small pictures beside it name the ports.
            tagged += [(*tag[:2], tag[2] if tag[2] < 0 else past+tag[2]) for tag in tags if prior or lines]
        tagged.extend(source.get("TAGS", {}).get(label, []))
        marks = []
        # A step that takes parts off needs no marks: nothing goes into the holes.
        if joints and marked and n not in off and (not only or label in only or not draft):
            import holes  # Needs Open3D, so only for models with MARKS.
            seats, first = [], starts[n-1]
            for i,row in zip(order,flat):
                step, away = parked.get(i, (0, ()))
                # A parked pin has its marks when it is put in and when it is pushed home, not in between.
                out = n == step or n < step and i > first
                seats.append([*row[:2], [a-b for a,b in zip(row[2],away)] if out else row[2], row[3]])
            marks, every, hidden, better = holes.look(
                joints, seats, rows, [k for k in range(prior,len(rows)) if order[k] > first],
                [k for k in range(prior,len(rows)) if order[k] <= first], view, bool(draft),
                [k for k,i in enumerate(order) if parked.get(i, (0,))[0] == n],
                [solid for *_,solids in cords for solid in solids])
            named = {what: (what[0], order[what[1]], *what[2:]) for what in every}
            needed.setdefault(n, set()).update(named.values())
            covered_by.setdefault(n, set()).update(named[what] for what in every-hidden)
            open_ = [what for what in hidden if what[0] != "part"]
            if open_ and draft:
                show = lambda some: ", ".join(sorted(f"{w[0]} #{order[w[1]]} {parts[order[w[1]]-1][0]}" for w in some if w[0] != "part"))
                print(label, "hides", show(hidden), *(f"\n    {angle}° {side} hides {show(rest) or 'nothing'}"
                                                      for _,angle,side,rest in better[:4]))
        return [name, camera(view), [*rows[:prior],*faint,*rows[prior:],*vivid], prior+len(faint), size, page,
                [*arrows,*(line for *_,lines,_,_ in cords for line in lines)],
                zoom.get(label, 0) or close.get(label, 0), marks, label in close,
                len(plugged[name]), tagged]

    def loose(n, stuck):
        """One more picture of step n: the parts that its other pictures show put together already, pulled apart."""
        import loose as table  # Needs Open3D, like holes.
        label = f"{n:02}"+ascii_lowercase[len(names[n])-1]
        view = turns.get(n) or (steps[n-1][4] if len(steps[n-1]) > 4 else eye)
        order = sorted({i for pair in stuck for i in pair})
        moves, stiff = table.apart(joints, [parts[i-1] for i in order])
        faults.extend(f"{label}: {parts[order[k]-1][0]} #{order[k]} does not come out of its hole" for k in stiff)
        sides = [view] if n in turns else table.sides(view, moves)
        rows = [parts[i-1] for i in order]
        best = None
        for side in sides:
            found = *table.layout(joints, rows, moves, side), side
            if best is None or found[0] < best[0]:
                best = found
            if not best[0]:
                break
        _, rows, moves, view = best
        pulls[label] = [([order[i] for i in ids],way) for ids,way in moves]
        fresh[n,label[2:]] = order
        jobs.append(drawing(f"steps/{robot}-{label}.png",order,view,rows,0,900,steps[n-1][0],False))
        names[n].append(jobs[-1][0])

    # Every pin with the hole it ends up in, to see that each one is shown on its way in.
    pairs = {(a+1,b+1) for a,b,*_ in seated(joints,[row for _,rows in groups for row in rows])} if marked and joints else set()
    for n,((_,rows),step) in enumerate(zip(groups,steps),1):
        starts.append(len(parts))
        parts.extend(rows)
        for pid,col,pos,m in rows:
            cols = [m[i::3] for i in range(3)]
            if any(abs(sum(a*b for a,b in zip(u,v)) - int(i==j)) > .00001
                   for i,u in enumerate(cols) for j,v in enumerate(cols)):
                raise ValueError(("non-rigid",n,pid))
        # Show a standalone accessory at its own scale, without the completed robot.
        start = source.get("FOCUS", {}).get(n, 1)
        if not 1 <= start <= n:
            raise ValueError(("first visible step", n, start))
        # ASIDE = range(28, 37) are the steps of a loose thing such as a mallet. Pictures of other steps leave it out.
        aside = source.get("ASIDE", ())
        pale = [i for s in range(start,n) if n in aside or s not in aside for i in range(starts[s-1],starts[s])]
        shown, prior, order = scene(n,"",pale,starts[-1],len(parts))
        fresh[n,""] = order[prior:]
        jobs.append(drawing(f"steps/{robot}-{n:02}.png",order,step[4] if len(step)>4 else eye,
                            shown,prior,1200 if site else 800,step[0]))
        # A completed subassembly can still hide an early addition. Use the
        # specified one-based rows of this step for its preassembly detail.
        if selected := source.get("DETAIL_PARTS", {}).get(n):
            if not all(1 <= i <= len(rows) for i in selected):
                raise ValueError(("detail parts", n, selected))
            selections[jobs[-1][0]] = [rows[i-1] for i in selected]
    names = {n: [job[0]] for n,job in enumerate(jobs,1)}
    for n,views in sorted(details.items()):
        for letter,(view,*span) in zip(ascii_lowercase,views):
            shown, prior, order = scene(n,letter,*span)
            fresh[n,letter] = order[prior:]
            jobs.append(drawing(f"steps/{robot}-{n:02}{letter}.png",order,view,shown,prior,900,steps[n-1][0]))
            names[n].append(jobs[-1][0])
    apiece = []
    for n,(_,rows) in enumerate(groups,1):
        first, last = starts[n-1], starts[n-1]+len(rows)
        stuck = {pair for pair in pairs if first < max(pair) <= last} - apart
        if ours := {pair for pair in stuck if min(pair) > first}:
            loose(n, ours)
        for a,b in sorted(stuck-apart):
            faults.append(f"step {n} or later: no picture shows how #{a} {parts[a-1][0]} goes into #{b} {parts[b-1][0]}")
        # Only the drawing itself finds out which steps need such a picture. A check without the library goes by the files.
        spare = f"steps/{robot}-{n:02}{ascii_lowercase[len(names[n])-1+len(sections.get(n,()))]}.png"
        if marked and not joints and (folder / spare).is_file():
            names[n].append(f"steps/{robot}-{n:02}{ascii_lowercase[len(names[n])-1]}.png")
            apiece.append((names[n][-1],steps[n-1][0]))
    cuts = []
    for n,views in sorted(sections.items()):
        for detail in views:
            if not all(0 < i <= starts[n-1]+len(groups[n-1][1]) for i in (detail["axis"],*detail["show"])):
                raise ValueError(("section of a part that comes later", n, detail))
            letter = ascii_lowercase[len(names[n])-1]
            cuts.append((f"steps/{robot}-{n:02}{letter}.png",detail,steps[n-1][0],n))
            names[n].append(cuts[-1][0])
    if unknown := {*pulls, *extra, *zoom, *close, *poses, *lids} - {Path(job[0]).stem.removeprefix(robot+"-") for job in jobs}:
        raise ValueError(("PULL, ARROWS, ZOOM, POSE or LID for no picture", sorted(unknown)))
    for n in sorted(needed):
        missing = Counter(what[0] for what in needed[n]-covered_by[n] if what[0] != "part")
        if missing != Counter(unseen.get(n, {})):
            faults.append(f"step {n}: no picture shows {dict(missing)}, UNSEEN allows {unseen.get(n, {})}")
    if leads and joints and not only:
        faults.extend(leads.check([(n,row) for n,(_,rows) in enumerate(groups,1) for row in rows],len(steps),gone,
                                  source.get("SWEEP")))
    if faults and not draft:
        raise ValueError("\n  ".join(["pictures", *faults]))
    x,y,z = source.get("COVER",eye)[:3]
    done = [*parts,*([prop,colour,pos,[1,0,0,0,1,0,0,0,1]] for prop,(_,colour,pos,_) in props.items())]
    if leads and joints:
        built = min([first for first,_ in extras], default=len(steps)+1)-1
        done += [row for _,row,*_ in leads.picture(built, dict(enumerate(parts,1)), seated=True)]
    for label,view in (("reference",[x,y,z]),("rear",[-x,y,-z]),("underside",[x,1.6,z])):
        jobs.append([f"{robot}-{label}.png",view,done,0,1200 if site else 1080,1])
    if draft:
        jobs = [[str(draft / Path(name).name),*job] for name,*job in jobs
                if not only or Path(name).stem.removeprefix(robot+"-") in only]
        cuts = [(str(draft / Path(name).name),*cut) for name,*cut in cuts
                if not only or Path(name).stem.removeprefix(robot+"-") in only]
        draft.mkdir(parents=True,exist_ok=True)
        print(*faults,sep="\n")
    images = tmp if library else folder
    if library:
        prepare.BUILD = tmp
        # Only read the pinned parts cache. All intermediate data is unique to this run.
        (tmp / "ldraw-library.zip").write_bytes((library / "ldraw-library.zip").read_bytes())
        prepare.geometry({r[0] for r in parts} | ({"933c01"} if leads else set()) | ({"99141c01","99143"} if lids else set()),prefix=robot+"-")
        mesh = tmp / (robot+"-cad.json")
        if props or leads:
            shapes = {f"{prop}.dat": block(rings) if isinstance(rings[0], tuple) and len(rings) == 2 else turned(rings) for prop,(*_,rings) in props.items()}
            shapes |= leads.shapes if leads else {}
            mesh.write_text(json.dumps(json.loads(mesh.read_text(encoding="utf8"))|shapes),encoding="utf8")
        data = dict(mesh=str(mesh),dest=str(tmp),author=author,url=url,jobs=jobs,
                    details=selections,credit=credit,outline=bool(site),draft=bool(draft))
        subprocess.run(["node",str(HERE / "bonus.cjs")],input=json.dumps(data),text=True,check=True)
        if leads:
            plugs = json.loads((tmp / "plugs.json").read_text(encoding="utf8"))
            for name,(_,tags) in plugs.items():
                if tags:
                    wiring.annotate(tmp / name,tags)
            best = Counter()
            for name,(areas,_) in plugs.items():
                for plug,area in zip(plugged[f"steps/{Path(name).name}"],areas,strict=True):
                    best[plug] = max(best[plug],area)
            if unseen := [f"step {n}, cable {lead}: {area}" for (n,lead,_),area in best.items() if area < 150]:
                print("No picture shows a plug go in or out:",*unseen,sep="\n  ")
                if not draft:
                    raise ValueError("hidden plugs")
        if cuts:
            import sections as section  # Needs Open3D, like holes.
            for name,detail,page,n in cuts:
                rows = parts
                if detail.get("parked"):  # The parts as they wait after this step, such as a pin that is only halfway in.
                    waits = {i: way for i,(until,way) in parked.items() if until > n}
                    rows = [[pid,col,[a+b for a,b in zip(at,waits.get(i,(0,0,0)))],m] for i,(pid,col,at,m) in enumerate(parts,1)]
                section.draw(joints,rows,detail,tmp / name,{
                    "Source": f"{url}#page={page}", "Copyright": credit,
                    "Description": f"Design by {author}. Independent static reconstruction using LDraw.org parts.",
                    "License": f"LDraw parts only: {LIBRARY}"})
        if site:
            seen = {Path(k).stem: v for k,v in json.loads((tmp / "visible.json").read_text(encoding="utf8")).items()}
            best = Counter()
            for (n,letter),ids in fresh.items():
                for i,area in zip(ids,seen.get(f"{robot}-{n:02}{letter}",())):
                    if i > starts[n-1]:
                        best[n,i] = max(best[n,i],area)
            hidden = [(f"step {n}",f"#{i}",parts[i-1][0],area) for (n,i),area in best.items() if area < CLEAR]
            if hidden and draft:
                print("small in these pictures:",*hidden,sep="\n  ")
            elif hidden:
                raise ValueError(("hidden in every picture of their step",*hidden))
        if draft:
            return
        authors = json.loads((tmp / (robot+"-cad-credits.json")).read_text(encoding="utf8"))
        (tmp / "PARTS.md").write_bytes(("# LDraw credits · "+title+"\n\n[Library terms]("+LIBRARY+
            ") · Original parts and primitives used in the drawings. Colours and world transforms come from the model.\n\n"+
            "\n".join(f"- {a} — "+", ".join(f"`{p}`" for p in authors[a]) for a in sorted(authors))+"\n").encode())
    if check or library:
        for name,page in [*((job[0],job[5]) for job in jobs),*((name,page) for name,_,page,_ in cuts),*apiece]:
            png = (images / name).read_bytes()
            if not all(key in png for key in [b"\x89PNG\r\n\x1a\n", (url+f"#page={page}").encode(),
                                               author.encode("latin1"), LIBRARY.encode()]):
                raise ValueError(("missing credit",name))
    intro = [text.format(more if details else "") for text,more in zip(SITE_INTRO,SMALLER)] if site else INTRO
    md = [f"# {title}", f"LEGO MINDSTORMS EV3 · 31313 · {author} · [PDF]({url}) · "
          "[LDraw](model.ldr) · [Notes](CREDITS.md) · [Parts](PARTS.md)", captions(intro),
          f"![{title}]({robot}-reference.png)",
          f"[Rear · Bakfra · Сзади · Rückseite]({robot}-rear.png) · "
          f"[Underside · Underside · Снизу · Unterseite]({robot}-underside.png)",
          f"**{len(parts)}** × LDraw · ID : [Colour / Farge / Цвет / Farbe](https://library.ldraw.org/colours)"]
    chapter = [f"{robot}:", "  - title: "+json.dumps([title]*4), "    steps:"]
    for n,((first,last,words,rows,*_),(_,refs),job) in enumerate(zip(steps,groups,jobs),1):
        name = job[0]
        detail = name.replace(".png","-detail.png")
        pages = str(first) if first==last else f"{first}–{last}"
        md.extend([f"## {n} / {len(steps)}",
                   " · ".join(filter(None, [f"[PDF {pages}]({url}#page={first})", bill(refs,cables.get(n,()))])),
                   captions(words),f"![{title} · {n}]({name})"])
        if (images / detail).is_file():
            names[n].append(detail)
            md.append(f"![+ {n}]({detail})")
        md.extend(f"![{title} · {n}{letter}]({picture})" for letter,picture in
                  zip(ascii_lowercase,names[n][1:]) if picture != detail)
        chapter.extend([f"      - plate: {Path(name).stem}", "        text: "+json.dumps(words,ensure_ascii=False)])
    rights = f"[Design]({COLLECTION}) © {author} · [Instructions]({url}) © The LEGO Group"
    if notice:
        rights = f"[Design]({COLLECTION}) · [Instructions]({url}) · {notice}"
    if site:
        rights = f"[{site['title']}]({url}) {notice} · [Collection]({COLLECTION})"
    md.extend(["## Inventory · Deleliste · Детали · Teileliste",bill(parts),f"{rights} · [LDraw]({LIBRARY})",
               f"PDF SHA-256 `{digest}` · [Reproduction](https://robotsquare.com/2013/08/01/lego-mindstorms-ev3-bonus-models/)"])
    (tmp / "BUILD.md").write_bytes(("\n\n".join(md)+"\n").encode())
    (tmp / "assemblies.yml").write_bytes(("\n".join(chapter)+"\n").encode())
    files = ["model.ldr","BUILD.md","assemblies.yml"]
    if site:
        reader = dict(name=title,designer=author,source=url,kit=item["profiles"][0]["kit"],
                      cables=site["cables"],ports=site["ports"],steps=[
                          dict(text=step[2],pages=step[:2],
                               parts={f"{pid}-{col}": k for (pid,col),k in
                                      sorted(Counter(r[:2] for r in map(tuple,rows)).items())},
                               **({"cables": cables[n]} if n in cables else {}),pictures=names[n],
                               **{"optional": k for k,(first,_) in enumerate(extras,1)
                                  if first <= n < [*extras,(len(steps)+1,)][k][0]})
                          for n,(step,(_,rows)) in enumerate(zip(steps,groups),1)])
        if "credit" in site:  # Names the changes to the design in four languages. Without it the site shows its usual line.
            reader["credit"] = site["credit"]
        if extras:
            reader["extra"] = [title for _,title in extras]
        (tmp / "reader.json").write_bytes((json.dumps(reader,ensure_ascii=False,indent=1)+"\n").encode())
        files.append("reader.json")
    if library:
        files.extend(["PARTS.md",*(f.relative_to(tmp) for f in tmp.rglob("*.png"))])
        stale = set((folder / "steps").glob(robot+"-*.png"))-{folder / f for f in files}
        if stale and check:
            raise ValueError(("stale drawings",stale))
        for path in stale:
            if re.fullmatch(re.escape(robot)+r"-\d+(-detail|[a-z]).png",path.name):
                path.unlink()
    if check and not (folder / "CREDITS.md").is_file():
        raise ValueError("Missing source notes")
    for file in files:
        target = folder / file
        if check:
            expected = (tmp / file).read_bytes()
            actual = target.read_bytes()
            if target.suffix in (".ldr", ".md", ".yml", ".json"):
                actual = actual.replace(b"\r\n", b"\n")
            if expected != actual:
                raise ValueError(("regeneration differs",target))
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes((tmp / file).read_bytes())
    print(robot,len(parts),"references,",len(steps),"stages,",len(jobs),"main views,",len(files),"files")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("robot",choices=PAGES)
    cli.add_argument("--render",type=Path,metavar="LIBRARY_DIR")
    cli.add_argument("--check",action="store_true")
    cli.add_argument("--draft",type=Path,metavar="DIR",help="With --render, draw only the named pictures to DIR")
    cli.add_argument("pictures",nargs="*",help="Such as 07 or 12a. All when left out")
    opt = cli.parse_args()
    with TemporaryDirectory(prefix="bonus-"+opt.robot+"-") as temp:
        generate(opt.robot,Path(temp),opt.render,opt.check,opt.draft,opt.pictures)
