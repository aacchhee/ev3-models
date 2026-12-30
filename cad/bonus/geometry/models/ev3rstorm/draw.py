"""Render EV3RSTORM from the numbered placements and editable plan."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent
GEOMETRY = MODELS.parent
BONUS = GEOMETRY.parent
CAD = BONUS.parent
sys.path[:0] = list(map(str, (MODELS, GEOMETRY, BONUS, CAD)))
import step_plan
import prepare
from pull import Library, pull

CREDIT = "Original design by LEGO. Redrawn by Brick Studio, with parts from LDraw.org (CC BY 2.0 and 4.0). Guide redesign and drawings: Andrey Chesnokov (CC BY-SA 4.0)."
TERMS = "https://library.ldraw.org/documentation/licenses-and-legal/legal-information"


class Mouths:
    """Display the small wheel ring on the rim face, 2 LDU above the recessed bore."""
    def __init__(self, lib):
        self.library = lib

    def __getattr__(self, key):
        return getattr(self.library, key)

    def holes(self, name):
        if name == "42610.dat":
            return [((0, 0, -10), (0, 0, 10))]
        return self.library.holes(name)


def part(line):
    fields = line.split()
    return [fields[14][:-4], int(fields[1]), list(map(float, fields[2:5])), list(map(float, fields[5:14]))]


def axle_faces(draw, lib, assembly, spec, path, fields):
    """Project the eccentric through the gear in both directions."""
    from PIL import Image, ImageDraw, PngImagePlugin
    views = []
    for shift in (0, -40):
        parts = list(assembly)
        k = spec["axis"]-1
        name, colour, (x, y, z), turn = parts[k]
        parts[k] = [name, colour, [x+shift, y, z], turn]
        draw(lib, parts, spec, path, fields)
        with Image.open(path) as picture:
            views.append(picture.copy())
    w, h = views[0].size
    page = Image.new("RGB", (2*w+24, h+64), "white")
    pen = ImageDraw.Draw(page)
    for i, view in enumerate(views):
        page.paste(view, (i*(w+24), 64))
        x = w//2+i*(w+24)
        if i:
            for sign in (-1, 1):
                pen.line((x-20, 31+20*sign, x+20, 31-20*sign), "#c33238", 10)
        else:
            pen.line((x-26, 28, x-7, 47, x+25, 12), "#008257", 10, joint="curve")
    data = PngImagePlugin.PngInfo()
    for k, value in fields.items():
        data.add_text(k, value)
    page.save(path, pnginfo=data)


def run(dest, selected, check, draft):
    import holes
    import sections
    import cables

    plan, lines, frames = step_plan.load(HERE)
    rows = {key: part(line) for key, line in lines.items()}
    numbers = list(rows)
    lib = Library(prepare.source("ldraw-library.zip"))
    shapes = {}
    if 377 in rows:
        from elastic import loop
        shapes["85544.dat"] = loop(abs(rows[376][2][0] - rows[369][2][0])/2)
    mouths = Mouths(lib)
    url = plan["reader"]["source"]
    jobs, cuts, steps, hidden = [], [], [], []
    if selected:
        selected = {int(t) if t.isdigit() else next(i for i,f in enumerate(frames,1) if f.step["id"] == t)
                    for t in selected}
        if not selected <= set(range(1,len(frames)+1)):
            raise ValueError("Unknown step")
    for n, frame in enumerate(frames, 1):
        step = frame.step
        name = f"steps/ev3rstorm-{n:03}.png"
        detail = name.replace(".png", "a.png")
        page = step["page"]
        tray = Counter(f"{rows[i][0]}-{rows[i][1]}" for i in step["refs"])
        if tray == {"53992k01-256":24,"53992k02-256":12}:
            tray = Counter({"53992-256":1})
        pics = [name] + ([detail] if "detail" in step else [])
        second = name.replace(".png", "b.png")
        if "second" in step:
            pics.append(second)
        steps.append(dict(text=["\n".join(t) for t in step["text"]], pages=[page,page],
                          parts=dict(tray), pictures=pics))
        if "optional" in step:
            steps[-1]["optional"] = step["optional"]
        if "cables" in step:
            steps[-1]["cables"] = step["cables"]
        if selected and n not in selected:
            continue
        # Subassemblies can be built from smaller groups on the table.
        before, moved, pulls = frame.before, step.get("join", []), frame.pull
        before = [*before, *plan.get("also", {}).get(step["id"], [])]
        if step["id"] in plan.get("joins", {}):
            moved, vector = plan["joins"][step["id"]]
            if not set(moved) <= set(before):
                raise ValueError("Unknown loose group in "+step["id"])
            before = [i for i in before if i not in moved]
            pulls = [*pulls, [moved,vector]]
        ids = before + moved + step["refs"]
        import numpy as np
        from math import radians, sin, cos
        pose = plan.get("poses", {}).get(step["id"], {})
        angle = radians(pose.get("tilt",0))
        tilt = np.array([[1,0,0],[0,cos(angle),-sin(angle)],[0,sin(angle),cos(angle)]])
        pivot = np.asarray(pose.get("pivot",[0,0,0]))
        def transform(i, row):
            part, color, at, axes = row
            if i in pose.get("rotate", []):
                at = pivot + tilt @ (at-pivot)
                axes = (tilt @ np.reshape(axes,(3,3))).reshape(-1).tolist()
            return [part, color, np.add(at,pose.get("positions", {}).get(str(i),[0,0,0])).tolist(), axes]
        seated = [transform(i,rows[i]) for i in ids]
        moves = [([ids.index(i) for i in group], vector) for group,vector in pulls]
        posed, arrows = pull(lib, seated, moves, [f"#{i}" for i in ids])
        if step.get("off"):
            arrows = [line[::-1] for line in arrows]
        start = len(before)
        new = range(start+len(moved),len(ids))
        joined = range(start, new.start)
        eye = step["eye"]
        marks, _, missed, better = ([],set(),set(),[]) if n == plan.get("coverStep") else holes.look(mouths, seated, posed, list(new), list(joined), eye, draft)
        # One rubber loop is sampled at 36 stations. Its far side lies behind the beams.
        if all(rows[i][0] in ("53992k01","53992k02") for i in step["refs"]) and len(step["refs"])==36:
            missed = {item for item in missed if item[0] != "part"}
        extra = []
        if "second" in step:
            angle = step["second"]
            marks2, _, occluded, _ = holes.look(mouths,seated,posed,list(new),list(joined),angle)
            extra.append([second, angle, marks2])
            missed &= occluded
        if missed:
            print(n, "hidden", missed, "candidates", better[:3], flush=True)
            hidden.append(n)
        faint, vivid, cord_arrows, labels = [], [], [], []
        for route in step.get("routes", []):
            way = plan["routes"][route].copy()
            device, port = way.get("by", way["device"]), way["port"]
            at = ids.index(device)
            shift = [b-a for a,b in zip(seated[at][2],posed[at][2])]
            if device in pose.get("rotate", []):
                way["points"] = [(pivot + tilt @ (pt-pivot)).tolist() for pt in way["points"]]
                way["level"] = (tilt @ way["level"]).tolist()
            way["points"] = [[a+b for a,b in zip(pt,shift)] for pt in way["points"]]
            first = n if step["id"]==way["first"] else 0
            previous = [(0,plan["routes"][way["previous"]])] if first and way.get("previous") else []
            if first and "plugDistance" in way:
                # Carry the curve beside the plug out with it. The free length
                # shown here illustrates the direction of unplugging.
                shown = previous[0][1] if step["id"].startswith("unplug-") else way
                points = [p.copy() for p in shown["points"]]
                axis = 1 if port in "ABC" else 2
                for j in range(6):
                    i = -1-j if port in "ABC" else j
                    points[i][axis] -= way["plugDistance"] * min(1, (6-j)/3)
                if shown is way:
                    way["points"] = points
                else:
                    previous = [(0, dict(shown, points=points))]
            lead = cables.Leads(lib, {port: dict(way, ways=[*previous,(first,way)])})
            off = step["id"].startswith("unplug-")
            # Give the service arrows space between the plug and the socket.
            distance = cables.OUT
            try:
                cables.OUT = way.get("plugDistance", distance)
                cord, = lead.picture(n, dict(zip(ids, posed)), eye=eye, off=off)
            finally:
                cables.OUT = distance
            _, model, fresh, lines, tags, _ = cord
            if first and port in "ABC" and way.get("plugDistance"):
                # Show the short motion beside the socket, where the head
                # and the connector body do not hide the arrow.
                seat = lead.seat(rows[244], port)
                base = seat[:3, 3] + np.array([0., 0., 27.])
                lifted = base + way["plugDistance"]*seat[:3, 2]
                line = [base.tolist(), lifted.tolist()]
                lines = [line if off else line[::-1]]
            elif off and way.get("plugDistance"):
                lines = [(a, tuple(x + .72*(y-x) for x, y in zip(a,b))) for a,b in lines]
            model[1] = {"A":25, "B":1, "C":4, "1":2, "3":14, "4":0}[port]
            (vivid if fresh else faint).append(model)
            for letter, point, index in tags:
                labels.append((letter,point,index+len(cord_arrows) if index>=0 else index))
            cord_arrows.extend(lines)
            if route == "mount-tail":
                # The lead continues out of this local view to port A.
                lead.shapes[model[0]+".dat"].pop()
            shapes.update(lead.shapes)
        # Keep the EV3 as a single counted unit. Display its case and battery separately.
        if 244 in ids:
            idx = ids.index(244)
            _, color, at, rot = posed[idx]
            posed[idx] = ["99141c01", color, at, rot]
            def local(x,y,z):
                return (np.array(at)+np.reshape(rot,(3,3))@[x,y,z]).tolist()
            battery = "99143" if step["id"].startswith("lid-") else "95656"
            distance = 92 if step["id"] in ("pack","pack-in","pack-out","lid-in","lid-out") else 0
            if distance:
                for z in (-75,75):
                    pair = (local(-91,90+distance,z),local(-91,95,z))
                    arrows.append(pair[::-1] if step["id"].endswith("-out") else pair)
            (faint if idx < start and not distance else vivid).append([battery,71,local(0,90+distance,0),rot])
        assembly = [*posed[:start], *faint, *posed[start:], *vivid]
        jobs.append([name,eye,assembly,0 if n==plan.get("coverStep") else start+len(faint),1200,page,
                     [*arrows,*step.get("arrows", []),*cord_arrows],0,marks,
                     False,len(cord_arrows),labels])
        for other, side, circles in extra:
            if step["id"] in ("unplug-a", "replug-a"):
                # The connector first clears the catch, then passes below the head.
                # Use the actual port frame. This close-up omits the flexible ribbon.
                ev = rows[244]
                seat = lead.seat(ev, "A")
                up = seat[:3, 2]
                front = -np.reshape(ev[3], (3, 3))[:, 1]
                lifted = seat[:3, 3] + 25*up
                connectors = [rows[k] for k in (244, 383, 404)]
                plug = ["933c01", 47, lifted.tolist(), seat[:3, :3].ravel().tolist()]
                offset = np.array([19., 0., 0.])
                corner = lifted + offset
                path = [[corner-25*up, corner], [corner, corner+80*front]]
                if step["id"] == "replug-a":
                    path = [pair[::-1] for pair in path[::-1]]
                jobs.append([other, side, [*connectors, plug], len(connectors), 1200,
                             page, [[v.tolist() for v in line] for line in path], 72, [],
                             True, 0, []])
                continue
            jobs.append([other,side,assembly,0 if n==plan.get("coverStep") else start+len(faint),1200,page,arrows,0,circles,False,0,[]])
        if "detail" in step:
            spec = step["detail"].copy()
            spec["axis"] = numbers.index(spec["axis"])+1
            spec["show"] = [numbers.index(k)+1 for k in spec["show"]]
            for i in step["detail"]["show"]:
                if rows[i][0] == "56145":
                    spec["hub"] = numbers.index(i)+1
            cuts.append((detail,spec,page,[v if k in moved and not pose.get("seated") else transform(k,v) for k,v in rows.items()]))
    if hidden and not draft:
        raise ValueError(f"Hidden connections in {hidden}")
    dest.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as work:
        work = Path(work)
        prepare.BUILD = work
        prepare.geometry({row[0] for row in rows.values()} | ({"99141c01","95656","99143"} if 244 in rows else set()) | ({"933c01"} if shapes else set()))
        if shapes:
            mesh = work/"cad.json"
            mesh.write_text(json.dumps(json.loads(mesh.read_text()) | shapes))
        data = dict(mesh=str(work/"cad.json"),dest=str(work),author="LEGO",url=url,jobs=jobs,details={},
                    credit=CREDIT,outline=True,draft=draft)
        subprocess.run(["node",str(MODELS/"bonus.cjs")],input=json.dumps(data),text=True,check=True)
        for name,(areas,tags) in json.loads((work/"plugs.json").read_text()).items():
            if tags:
                cables.annotate(work/name,tags)
            if any(area<150 for area in areas):
                if not draft:
                    raise ValueError(("Hidden cable",name,areas))
                print(name,"small cable arrows",areas)
        for path,spec,page,assembly in cuts:
            fields = {"Source":url+f"#page={page}", "Copyright":CREDIT,
                      "License":"LDraw parts only: "+TERMS}
            if path.endswith("-337a.png"):
                axle_faces(sections.draw, lib, assembly, spec, work/path, fields)
            else:
                sections.draw(lib, assembly, spec, work/path, fields)
        visible = json.loads((work/"visible.json").read_text())
        for name, areas in visible.items():
            current = frames[int(Path(name).stem.split("-")[-1].rstrip("b"))-1].step
            if current["id"] == "complete":
                continue
            ids = current["refs"]
            # The joined module is a single addition. Its individual pieces are
            # checked when they are first drawn, before the two sides meet.
            group = current.get("join", []) or plan.get("joins", {}).get(current["id"], [[]])[0]
            if group:
                areas = [sum(areas[:len(group)]), *areas[len(group):]]
            if ids and len(ids)==36 and all(rows[i][0] in ("53992k01","53992k02") for i in ids):
                areas = [sum(areas)]
            if any(v<300 for v in areas):
                if not draft:
                    raise ValueError(("Small parts", name, areas))
                print(name, "small parts", areas)
        outputs = [j[0] for j in jobs] + [cut[0] for cut in cuts]
        if not selected or not check:
            reader = dict(plan["reader"],steps=steps)
            (work/"reader.json").write_text(json.dumps(reader,ensure_ascii=False,indent=1)+"\n")
            outputs.append("reader.json")
        for name in outputs:
            target = dest/name
            if check:
                if target.read_bytes() != (work/name).read_bytes():
                    raise ValueError("Regeneration differs: "+name)
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes((work/name).read_bytes())
    print(len(jobs),"steps,",len(cuts),"sections")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--only",nargs="+")
    parser.add_argument("--output",type=Path,default=HERE)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--draft",action="store_true")
    args = parser.parse_args()
    run(args.output.resolve(),args.only,args.check,args.draft)
