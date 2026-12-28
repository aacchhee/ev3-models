"""Resolve each Educator option against the same bare base. See BUILD.md."""
import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import re
import sys

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[3]
ROOT = CAD.parent
SAVED = ROOT / "robots" / HERE.name / "guide"
VARIANTS = CAD / "variants"
sys.path[:0] = [str(CAD), str(VARIANTS), str(VARIANTS / "simple-sugo-standard"),
                str(ROOT / "tools" / "hole-marks"), str(ROOT / "tools" / "routine-check")]
from lead_tray import add_leads
import step_plan
from count_guide import norm, short
from variants.generate import select_steps


def batteries(groups):
    """Read the last section. It takes the finished base apart and adds no part, so no count includes it."""
    section = json.loads((HERE / "batteries.json").read_text(encoding="utf8"))
    _, _, rows, frames = groups[0]
    ids = [s["id"] for _, plan, _, _ in groups for s in plan["steps"]] + [s["id"] for s in section["steps"]]
    if len(set(ids)) != len(ids):
        raise ValueError("Repeated step ID in the battery section")
    numbers = {name: str(n) for n, name in enumerate(ids, 1)}
    fitted = list(frames[-1].assembled)
    for step in section["steps"]:
        moved = [i for units, _ in step.get("off", []) + step.get("back", []) for i in units]
        extra = [i for i in moved if i not in rows]
        if len(set(moved)) != len(moved):
            raise ValueError(f"Check the parts taken off at {step['id']}")
        if step.get("off") and not (set(moved) <= set(fitted) or extra == moved or step.get("show")):
            raise ValueError(f"Part already taken off at {step['id']}")
        step["before"] = fitted = [i for i in fitted if i not in moved]
        lines = {len(caption) for caption in step["text"]}
        if len(step["text"]) != 4 or len(lines) != 1 or max(lines) > 3:
            raise ValueError(f"Check the captions at {step['id']}")
        step["text"] = [[re.sub(r"\{([a-z0-9-]+)\}", lambda m: numbers[m[1]], line) for line in caption]
                        for caption in step["text"]]
    return section


def builds():
    base, rows, frames = step_plan.load(HERE)
    guide = step_plan.reader(base, rows)
    builds = [(HERE.name, base, rows, frames)]
    for n, key in enumerate(base["options"], 1):
        plan, parts, stages = step_plan.load(HERE / key)
        if set(parts) & set(rows):
            raise ValueError(f"Duplicate reference in {key}")
        if any(s.get("optional") != n for s in plan["steps"]):
            raise ValueError(f"Check option numbers in {key}")
        if plan["reader"]["title"] != guide["extra"][n-1]:
            raise ValueError(f"Check chapter heading for {key}")
        guide["steps"].extend(step_plan.reader(plan, parts)["steps"])
        if key != "cuboid":
            # A loose accessory has its own plan, starting at the table. The
            # assembled chassis enters its frames only at the mounting action.
            combined = {"steps": base["steps"] + plan["steps"],
                        "routes": {**base["routes"], **plan["routes"]}}
            stages = step_plan.resolve(combined, set(builds[0][2]) | set(parts))[len(frames):]
        rows = {**rows, **parts}
        builds.append((key, plan, parts, stages))
    for item, source in zip(guide["steps"], (plan["sourcePages"][s["id"]] for _, plan, _, _ in builds for s in plan["steps"]), strict=True):
        item["page"] = source[0] if isinstance(source, list) else source
        if isinstance(source, list) and len(source) > 1:
            item["extraPages"] = source[1:]
    section = batteries(builds)
    guide["extra"].append(section["title"])
    guide["steps"] += [{"text": ["\n".join(caption) for caption in step["text"]], "parts": "",
                        "optional": len(guide["extra"])} for step in section["steps"]]
    return builds, guide, rows


def check_inventory(groups, guide):
    import itertools
    counts = {}
    page_counts = {"driving-base": 46, "color-down": 7, "color-front": 7, "touch": 7,
                   "gyro": 10, "ultrasonic": 9, "medium": 21, "cuboid": 7}
    index = 0
    for key, plan, parts, frames in groups:
        counts[key] = Counter(norm(row.split()[14]) for row in parts.values())
        if set(plan["sourcePages"]) != {s["id"] for s in plan["steps"]}:
            raise ValueError(f"Missing manual reference in {key}")
        pages = {number for p in plan["sourcePages"].values()
                 for number in (p if isinstance(p, list) else [p])}
        if pages != set(range(2, page_counts[key]+1)):
            raise ValueError(f"Missing or extra page in {key}")
        for f in frames:
            tray = Counter()
            for slot in guide["steps"][index]["parts"].split():
                element, n = slot.split(":")
                tray[element] += int(n)
            expected = Counter(f"{Path(parts[i].split()[14]).stem}-{parts[i].split()[1]}"
                               for i in f.step["refs"])
            if tray != expected:
                raise ValueError(f"Check tray {index + 1}")
            index += 1
        print(f"{key}: {len(frames)} steps, {len(parts)} pieces")
    sensors = itertools.product([None, "touch"], [None, "color-down", "color-front"],
                                [None, "ultrasonic"])
    variants = [tuple(k for k in v if k) for v in sensors] + [("medium",)]
    for variant, gyro, target in itertools.product(variants, ((), ("gyro",)), ((), ("cuboid",))):
        choices = (HERE.name,) + variant + gyro + target
        total = sum((counts[k] for k in choices), Counter())
        missing = short(total, [("45544", 1)])
        if missing:
            raise ValueError(f"{choices} exceeds 45544 by {missing}")
    print(f"45544 covers all {4*len(variants)} selections including the separate target.")


def section(draw, detail, parts):
    """Project the installed shaft over a side view of its actual supports."""
    import numpy as np
    from PIL import Image, ImageFilter
    name, colour, matrix = parts[detail["axle"]]
    axis = matrix[:3, 0]
    eye = (0, 0, 1) if abs(axis[2]) < .5 else (1, 0, 0)
    up = (0, -1, 0)
    if view := detail.get("sectionView"):
        eye, up = view["eye"], view["up"]
    support = [(*parts[key], detail.get("colourSleeves", False) or key in detail.get("highlight", []))
               for key in detail["parts"]]
    shaft = [(*parts[i], True) for i in detail.get("shaftPair", [detail["axle"]])]
    w, h = detail["size"]
    lo, hi = draw.frame(shaft + [(*parts[i], True) for i in detail.get("include", [])], eye, up=up)
    centre = (lo + hi) / 2
    scale = min((w - 106)/(hi[0] - lo[0]), (h - 80)/(hi[1] - lo[1]), 4.3)
    box = (*list(centre - np.array([w,h])/(2*scale)), scale)
    def raster(items):
        data, mask = draw.raster(items, eye, w, h, box, 2, up)
        return Image.fromarray(data.astype("uint8")), Image.fromarray(mask.astype("uint8") * 255)
    image, _ = raster(support)
    layer, mask = raster(shaft)
    image.paste(layer, mask=mask.resize((w,h), Image.Resampling.LANCZOS))
    inner = np.asarray(mask.filter(ImageFilter.MinFilter(11)))
    edge = Image.fromarray(np.asarray(mask) - inner).resize((w,h), Image.Resampling.LANCZOS)
    image.paste((57,69,78), (0,0,w,h), edge)
    return image


def connections_view(draw, dest, n, old, pulls, frame, spec, opts):
    """Moulded pins and assemblies with several collinear but unrelated holes."""
    import numpy as np
    import socket_marks
    import pull
    import assembly
    from sight import Sight, plan, tips
    step = frame.step
    ids = list(frame.before)
    new, moves = [], []
    for (group, offset), (refs, _) in zip(pulls, frame.pull, strict=True):
        if any(offset):
            moves.append((list(range(len(ids), len(ids)+len(group))), offset))
        ids.extend(refs)
        new.extend((*item, np.asarray(offset, float)) for item in group)
    items = old + [(p, c, m) for p, c, m, _ in new]
    rows = [[p, c, m[:3, 3], m[:3, :3]] for p, c, m in items]
    shifts = np.zeros((len(items), 3))
    for indices, offset in moves:
        shifts[indices] = offset
    _, arrows = pull.pull(assembly.lib, rows, moves)
    if spec.get("manual"):
        # Aim at the mating faces only. Pulling two complete units apart can
        # align other pins by chance, for instance the blue pins under the lid.
        arrows = []
    rings = draw.marks(rows, shifts)
    for receiver, point, normal in spec.get("mouths", []):
        i = ids.index(receiver)
        centre = np.array(point)
        target = next((ends for ends in assembly.lib.holes(rows[i][0]+".dat")
                       if np.linalg.norm(assembly.placed(np.array(ends), items[i][2]).mean(0)-centre) < 1), None)
        if target is None:
            raise ValueError(f"Step {n}, no receiving hole at {point}")
        socket = socket_marks.Socket(i, rows[i][0], tuple(point), None)
        rings.append((shifts[i] + centre + 10*np.array(normal), normal, socket))
    meshes = [assembly.placed(draw.coloured(p+".dat")[0], m) + d
              for (p, c, m), d in zip(items, shifts)]
    whole = step.get("whole")
    ends = tips(pull.joints(assembly.lib, rows), shifts, range(len(ids) if whole else len(old)))
    if "reverse" in spec:
        # Grey moulded pegs mate with the rear frame below the black motor pins.
        # Check all six tips looking back at the loose unit, and all six
        # mouths on the chassis in the main view.
        from PIL import ImageDraw
        for peg, (receiver, point, normal) in zip(spec["spigots"], spec["mouths"], strict=True):
            i = ids.index(peg)
            centre = shifts[i] + np.array(point)
            ends.append((i, centre - 9*np.array(normal), centre + 9*np.array(normal)))
        loose = [(i-len(old), a, b) for i, a, b in ends]
        back = Sight(meshes[len(old):], [], [], tips=loose)
        reverse, _, _ = plan(back, spec["reverse"], turn=True)
        if len(back.P) != len(loose) or any(back.look(reverse)):
            raise ValueError(f"Step {n}, show all mating pins")
        front = Sight(meshes, [], rings)
        eye, _, _ = plan(front, step["eye"], turn=True)
        if any(front.look(eye)):
            raise ValueError(f"Step {n}, show all receiving holes")
        page = draw.step(dest, n, old, new, eye, arrows=arrows+step["arrows"], rings=rings,
                         focus="new", **opts)
        moved = [(p, c, assembly.shift(*off) @ mat, True) for p, c, mat, off in new]
        detail = draw.straight(moved, reverse, 460, 330)
        ink = ImageDraw.Draw(detail)
        ink.text((8, 4), "↻", font=draw.F(48), fill=draw.DARK)
        if not draw.inset(page, detail, draw.step.busy):
            raise ValueError(f"Step {n}, no room for the mating face")
        return page
    if "opposite" in spec:
        # The 6L shaft fills the two inner openings. Look into the outer
        # sockets in turn, keeping both new axles in each projection.
        from PIL import Image, ImageDraw
        opening = [(p, v, h) for p, v, h in rings if p[0]*v[0] > 0]
        if len(opening) != 2 or any(h.arm is None for _, _, h in opening):
            raise ValueError("Check both crossbar ends")
        page = Image.new("RGB", (1500, 1200), "white")
        for j, eye in enumerate(spec["opposite"]):
            targets = [m for m in opening if np.dot(m[1], eye) > 0]
            view = Sight(meshes, range(len(old), len(ids)), targets)
            if len(targets) != 1 or any(view.look(eye)):
                raise ValueError(f"Step {n}, check the crossbar opening in view {j+1}")
            plate = draw.step(dest, None if j else n, old, new, eye, arrows=arrows,
                              W=1444 if j else 1500, H=460 if j else 690, rings=targets,
                              boxparts=[] if j else opts["boxparts"])
            page.paste(plate, (28, 710) if j else (0, 0))
        pen = ImageDraw.Draw(page)
        pen.rounded_rectangle((24, 706, 1476, 1174), 14, outline=(120, 200, 165), width=4)
        pen.text((50, 716), "↻", font=draw.F(56), fill=draw.DARK)
        return page
    sight = Sight(meshes, [] if whole else range(len(old), len(ids)), rings, tips=ends)
    eye, _, hidden = plan(sight, spec.get("close", step["eye"]), turn=True)
    if hidden or any(sight.look(eye)):
        raise ValueError(f"Step {n}, check the connection angle: {sight.look(eye)}")
    arrows += step.get("arrows", [])
    if "close" in spec:
        # Centre on the mating faces, leaving space around the pin tips.
        moved = [(p, c, assembly.shift(*off) @ mat, True) for p, c, mat, off in new]
        points = [p for p, _, _ in rings] + [p for line in arrows for p in line]
        q = np.array(points) @ draw.camera(eye).T
        lo, hi = q[:, :2].min(0) - 37, q[:, :2].max(0) + 37
        if spec.get("wide"):
            a, b = draw.frame(moved, eye, pad=17)
            lo, hi = np.minimum(lo, a), np.maximum(hi, b)
        page = draw.step(dest, n, old, new, eye, arrows=arrows, rings=rings,
                         focus=(lo, hi), **opts)
        if spec.get("manual"):
            # The drive halves extend past both sides of this close-up.
            # Keep the edge filter's wrapped pixels outside the plate.
            page.paste("white", (0, 0, 14, page.height))
            page.paste("white", (page.width-14, 0, page.width, page.height))
        busy = draw.step.busy
        busy[:236, -550:] = True  # Reserve the side section.
        orientation = draw.straight([(*p, False) for p in old]+moved, eye, 404, 305)
        if not draw.inset(page, orientation, busy):
            raise ValueError(f"Step {n}, no space for the overall orientation")
        return page
    return draw.step(dest, n, old, new, eye, arrows=arrows, rings=rings, **opts)


def compare_rims(draw, rim):
    """Show the outer and inner faces at the same angle."""
    from PIL import Image
    import assembly
    name, colour, mat = rim
    s = 1 if mat[0,3] > 0 else -1
    other = mat @ assembly.rotation(180, "y", (0, 0, 0))
    panel = Image.new("RGB", (574, 242), "white")
    for i, transform in enumerate((mat, other)):
        face = draw.straight([(name, colour, transform, True)], (s, -.26, .55), 245, 242)
        panel.paste(face, (40+i*287, 0))
        draw.tick(panel, not i, (8+i*287, 8))
    return panel


def connector(draw, name, end, route, parts, eye=(1.15, 1.05, 1.)):
    """The keyed plug before and after it clicks in, seen from the side of its latch.

    The eye is measured from the plug, with its cable towards +Z and the catch on +Y.
    """
    from PIL import Image, ImageDraw
    import numpy as np
    import leads
    from assembly import shift
    from flat_cable import surface
    ends = {i: (part + ".dat", matrix) for i, (part, _, matrix) in parts.items()}
    _, rings, poses = leads.geometry(route, ends)
    pose = poses[end == "port"]
    if end == "port":
        rings = rings[::-1]
    body = draw.TUBE[draw.tube(name + end, route) + ".dat"]
    plug = len(draw.coloured(leads.PLUG)[0])
    shell = slice(len(body[0]) - plug, None) if end == "port" else slice(-2*plug, -plug)
    host = leads.BRICK if end == "port" else route["device"]
    side = np.sign(eye[0])
    eye = pose[:3, :3] @ eye
    camera = draw.camera(eye)
    w, h, scale = 300, 262, 3.1
    panel = Image.new("RGB", (2*w, h), "white")
    for k, pull in enumerate((46, 0)):
        middle = camera @ (pose[:3, 3] + pose[:3, 2]*(8 + pull/2))
        x, y = middle[:2] - np.array([w, h])/(2*scale)
        # Follow the lead until it has left the picture, so that no cut end shows.
        seen = ((rings + pose[:3, 2]*pull) @ camera.T)[..., :2] - [x, y]
        inside = ((seen > -4) & (seen < np.array([w, h])/scale + 4)).all(-1).any(-1)
        shown = rings[:len(rings) if inside.all() else np.argmin(inside) + 2]
        neck = surface(shown[::-1] if end == "port" else shown)
        label = f"plug{name}{end}{pull}-{len(draw.TUBE)}"
        draw.TUBE[label + ".dat"] = (np.concatenate([neck, body[0][shell]]),
                                     np.concatenate([np.full(len(neck), 16), body[1][shell]]))
        items = [(*parts[host], False), (label, route["colour"], shift(*pose[:3, 2]*pull), True)]
        data, _ = draw.raster(items, eye, w, h, (x, y, scale), 2)
        tile = Image.fromarray(data.astype("uint8"))
        if pull:
            # Run the arrow beside the plug, clear of the latch and the ribbon.
            pen = ImageDraw.Draw(tile)
            line = [pose[:3, 3] + pose[:3, :3] @ [-19*side, 0, z] for z in (pull + 8, 4)]
            a, b = [((camera @ p)[:2] - [x, y])*scale for p in line]
            u = (b - a)/np.linalg.norm(b - a)
            n = np.array([-u[1], u[0]])
            pen.line((*a, *(b - 16*u)), fill=draw.GREEN, width=7)
            pen.polygon([tuple(b), tuple(b - 22*u + 11*n), tuple(b - 22*u - 11*n)], fill=draw.GREEN)
        panel.paste(tile, (k*w, 0))
    ImageDraw.Draw(panel).line((w, 14, w, h-14), fill=(193, 215, 209), width=3)
    if end == "port":
        pen = ImageDraw.Draw(panel)
        pen.rounded_rectangle((8, 8, 60, 60), 11, fill="#" + draw.PAL[route["colour"]])
        pen.text((34, 34), route["port"], font=draw.F(36), fill="white", anchor="mm")
    return panel


def connectors(page, panels):
    """The connected ends of a lead in a row below the drawing."""
    from PIL import Image, ImageDraw
    import draw
    row = Image.new("RGB", (sum(p.width for p in panels) + 24, panels[0].height + 12), "white")
    x = 6
    for panel in panels:
        row.paste(panel, (x, 6))
        x += panel.width + 12
    pen = ImageDraw.Draw(row)
    if panels[1:]:
        pen.line((row.width//2, 6, row.width//2, row.height-6), fill=draw.DARK, width=4)
    pen.rounded_rectangle((0, 0, row.width-1, row.height-1), 14, outline=(120, 200, 165), width=4)
    tall = Image.new("RGB", (page.width, page.height + row.height + 24), "white")
    tall.paste(page)
    tall.paste(row, ((page.width-row.width)//2, page.height))
    return tall


def render(groups, rows, output, selection, cover):
    from PIL import Image, ImageDraw
    from connections import reference
    import numpy as np
    import draw
    import leads
    parts = {}
    for i, line in rows.items():
        fields = line.split()
        name, mat = reference(fields)
        parts[i] = (name[:-4], int(fields[1]), mat)
    ends = {i: (name + ".dat", mat) for i, (name, _, mat) in parts.items()}

    def flat_lead(name, route):
        """Take the place of the round tube in the shared renderer."""
        # The renderer remembers a mesh by name, and repeats names for its insets.
        name = f"{name}-{len(draw.TUBE)}"
        wire, shells = leads.mesh(route, ends)
        # Clear housings, with the short cable stub in the colour of this lead.
        inks = draw.coloured(leads.PLUG)[1]
        housing = np.select([inks == 16, inks == 0], [47, 16], inks)
        offset = np.array(route.get("offset", (0, 0, 0)))
        draw.TUBE[name + ".dat"] = (np.concatenate([wire, *shells]) + offset,
                                     np.concatenate([np.full(len(wire), 16), housing, housing]))
        if route.get("fitted"):
            fitted.add(name)
        return name
    draw.tube = flat_lead

    fitted = set()
    shaded, small = draw.raster, draw.straight

    def raster(items, *args, **kw):
        """Draw a lead that is already connected as pale as the other fitted parts."""
        return shaded([(*item[:3], item[3] and item[0] not in fitted) for item in items], *args, **kw)
    draw.raster = raster

    def cables(plan, routes, pulls=(), before=()):
        routes_by_name = {**groups[0][1]["routes"], **plan.get("routes", {})}
        for name in before:
            route = routes_by_name[name]
            yield {**route, "fitted": True}, route["colour"]
        for name in routes:
            route = routes_by_name[name]
            if route.get("loose") == "port" and "moved" not in route:
                # A lead that hangs from a loose device travels with it.
                for ids, offset in pulls:
                    if route["device"] in ids:
                        route = {**route, "offset": offset}
            yield route, route["colour"]
    def place(page, inset):
        # Some finished views consist entirely of previously fitted parts.
        # Preserve those too when looking for a blank corner.
        busy = np.asarray(page.convert("L")) < 248
        if draw.inset(page, inset, busy):
            return page
        wide = Image.new("RGB", (page.width + inset.width + 48, page.height), "white")
        wide.paste(page)
        if not draw.inset(wide, inset, np.asarray(wide.convert("L")) < 248):
            raise ValueError("No space for the detail")
        return wide

    def save(image, filename):
        image.save(output / filename, quality=91, method=4)
    with TemporaryDirectory(dir=output) as tmp:
        dest = Path(tmp) / "step.png"
        if cover:
            plan = groups[0][1]
            spec = plan["cover"]
            items = [(*parts[i], np.zeros(3)) for i in spec["refs"]]
            save(draw.step(dest, None, [], items, spec["eye"], boxparts=[],
                           cables=list(cables(plan, spec.get("routes", [])))), "cover.webp")
        n = 0
        for key, plan, _, frames in groups:
            for f in frames:
                n += 1
                if n not in selection:
                    continue
                step = f.step
                old = [parts[i] for i in f.before]
                pulls = [([parts[i] for i in ids], offset) for ids, offset in f.pull]
                spec = plan.get("illustrations", {}).get(step["id"], {})
                ready = step["id"].endswith("-ready")
                # The two motor leads stay on once the base is finished. The finished
                # models show them in colour, the other views of the whole base pale.
                drive = [] if key in (HERE.name, "cuboid") else ["B", "C"]
                if step["id"] == "right-cable":
                    drive = ["B"]
                shown = "only" not in step and "without" not in spec and not ready
                leads_before = list(cables(plan, [], before=drive if shown else []))
                opts = dict(boxparts=[parts[i][:2] for i in step["refs"]],
                            cables=leads_before + list(cables(plan, (drive if ready else []) + step.get("routes", []), f.pull)),
                            tags=step.get("tags", []))
                # The small view of the whole robot shows the same leads.
                draw.straight = lambda items, *args, leads_before=leads_before, **kw: small(
                    items + [(draw.tube(f"small{n}{i}", route), colour, np.eye(4), False)
                             for i, (route, colour) in enumerate(leads_before)], *args, **kw)
                draw.SMALL = 100 if step["id"] in ("gyro-02", "gyro-left-seat", "gyro-right-seat") else 56
                if "boxEye" in spec:
                    opts["box_eye"] = spec["boxEye"]
                if "roll" in spec:
                    # Rotate the projection in its own plane. The eye, sockets
                    # and verified line of sight stay together.
                    right, down, _ = draw.camera(step["eye"])
                    a = np.radians(spec["roll"])
                    opts["up"] = np.sin(a)*right - np.cos(a)*down
                if "width" in spec:
                    opts["W"] = spec["width"]
                if "without" in spec:
                    # Leave out the parts that cover the subject of a view from above.
                    old = [parts[i] for i in f.before if i not in spec["without"]]
                    opts.update(up=spec["up"], focus=spec["window"])
                if spec.get("manual") or spec.get("mouths") or spec.get("wide") or spec.get("opposite"):
                    page = connections_view(draw, dest, n, old, pulls, f, spec, opts)
                elif ready:
                    # A finished model is a reference. Show its real colours.
                    finished = [(*item, np.zeros(3)) for item in old]
                    page = draw.step(dest, n, [], finished, step["eye"], **opts)
                elif pulls:
                    page = draw.auto(dest, n, old, pulls, step["eye"], hand=step.get("arrows", []),
                                     whole=step.get("whole", False), view=not step.get("alone", False),
                                     halves=step.get("halves", False),
                                     full_inset=spec.get("fullInset", False), **opts)
                else:
                    page = draw.step(dest, n, old, [], step["eye"], **opts)
                if detail := step.get("detail") or spec.get("mountedDepth"):
                    if "rim" in detail:
                        inset = compare_rims(draw, parts[detail["rim"]])
                        inset.thumbnail(detail["size"], Image.Resampling.LANCZOS)
                    else:
                        inset = section(draw, {**detail, **spec}, parts)
                    x = page.width - inset.width - 20 - detail.get("rightMargin", 0)
                    y = 20
                    page.paste(inset, (x,y))
                    ImageDraw.Draw(page).rounded_rectangle((x-4,y-4,x+inset.width+4,y+inset.height+4),
                                                           12, outline=(120,200,165), width=4)
                if spec.get("plugs"):
                    route, _ = opts["cables"][-1]
                    eyes = spec.get("plugEyes", {})
                    panels = [connector(draw, f"lead{n}", end, route, parts, *[eyes[end]] if end in eyes else [])
                              for end in spec["plugs"]]
                    page = connectors(page, panels)
                if step["id"] == "driving-base-13":
                    # Pivot the open pack about the two fixed tabs.
                    name, colour, seat = parts[86]
                    pivot = np.array([-77., -19., 0.])
                    tilt = np.eye(4)
                    angle = np.radians(42)
                    c, s = np.cos(angle), np.sin(angle)
                    tilt[:2, :2] = [[c, -s], [s, c]]
                    tilt[:3, 3] = pivot - tilt[:3, :3] @ pivot
                    opened = [(*parts[73], False), (name, colour, seat @ tilt, True)]
                    panel = draw.straight(opened, (.27, .34, -1), 464, 434)
                    if not draw.inset(page, panel, draw.step.busy):
                        raise ValueError("Check the pack inset")
                if step["id"] == "medium-ready":
                    # Draw the two actual arm poses, including the offset
                    # between the pivot and the long section of each fork.
                    items = [(*parts[i], i in (633, 636)) for i in f.assembled if i >= 601]
                    pivot = parts[620][2][:3, 3]
                    c = np.sqrt(.5)
                    raised = np.eye(4)
                    raised[1:3, 1:3] = [[c, -c], [c, c]]
                    raised[:3, 3] = pivot - raised[:3, :3] @ pivot
                    name, colour, seat = parts[636]
                    items.append((name, colour, raised @ seat, True))
                    data, _ = draw.raster(items, (-1, 0, 0), 540, 360, (-399, -256, 1.27), 2, (0, -1, -.028923))
                    inset = Image.fromarray(data.astype("uint8"))
                    ink = ImageDraw.Draw(inset)
                    for x, y, label in ((79, 318, "0°"), (108, 80, "45°")):
                        ink.text((x, y), label, fill=draw.DARK, font=draw.F(36), anchor="rm")
                    page = place(page, inset)
                if spec.get("turned"):
                    turn_mark(draw, page, n)
                if spec.get("sample"):
                    finished = [(*parts[i], True) for i in frames[-1].assembled]
                    sample = draw.straight(finished, (.55, -1, .73), 470, 315)
                    page = place(page, sample)
                if ready and key != "cuboid":
                    ink = ImageDraw.Draw(page)
                    for j, (_, colour) in enumerate(opts["cables"]):
                        label = ["B", "C", plan["routes"][step["routes"][0]]["port"]][j]
                        x = (275 if n > 99 else 215) + j * 92
                        ink.rounded_rectangle((x-37, 22, x+37, 96), 15, fill="#" + draw.PAL[colour])
                        ink.text((x, 59), label, font=draw.F(50), fill="white", anchor="mm")
                save(add_leads(page, n, plan, step), f"{n}.webp")
                print(n, step["id"], *draw.REPORT.get(n, ()), flush=True)

        def leads_at(step):
            """The leads that stay in their ports are pale. One that is held or pulled out gets its colour."""
            routes = {name: route for _, plan, _, _ in groups for name, route in plan.get("routes", {}).items()}
            found = [({**route, "fitted": name not in step.get("handled", [])}, route["colour"])
                     for name, route in leads.battery_leads(step, routes).items()]
            return found + [(leads.unplugged(port, ends[leads.BRICK]), colour)
                            for port, colour in step.get("unplug", {}).items()]
        draw.straight = small
        battery_views(draw, batteries(groups), parts, leads_at, dest, n+1, selection, save)


def turn_mark(draw, page, n):
    """Show beside the number that a loose unit is turned over in this step."""
    from PIL import ImageDraw
    pen = ImageDraw.Draw(page)
    x = 36 + pen.textlength(str(n), font=draw.F(84)) + 70
    pen.ellipse((x-42, 25, x+42, 109), outline=(120, 200, 165), width=4)
    pen.text((x, 66), "\u21bb", font=draw.F(66), fill=draw.DARK, anchor="mm")


def battery_views(draw, section, parts, leads_at, dest, first, selection, save):
    """Draw each unit that comes off in full colour, with arrows that lead away from the robot."""
    import numpy as np
    import leads
    import pull
    import assembly
    from sight import Sight
    # The section is for AA cells, so the brick has its lid in place of the pack.
    pack = 86
    parts = {**parts, pack: (section["lid"], parts[pack][1], parts[pack][2])}
    for n, step in enumerate(section["steps"], first):
        if n not in selection:
            continue
        pose = step.get("ev3")
        motion = leads.held(parts[leads.BRICK][2], **pose) if pose else np.eye(4)
        at = {i: motion @ m if i in (leads.BRICK, pack) else m for i, (_, _, m) in parts.items()}
        old = [(*parts[i][:2], at[i]) for i in step["before"] if i not in step.get("show", [])]
        units = step.get("off", []) + step.get("back", [])
        cables = leads_at(step)
        pulls = [([(*parts[i][:2], at[i]) for i in ids], offset) for ids, offset in units]
        if "back" in step:
            draw.SMALL = 0
            page = draw.auto(dest, n, old, pulls, step["eye"], whole=True, boxparts=[], cables=cables)
        else:
            still = old + [(*parts[i][:2], at[i]) for i in step.get("show", [])]
            rows = [[p, c, m[:3, 3], m[:3, :3]] for p, c, m in still]
            moves, new = [], [(*parts[i][:2], at[i], np.zeros(3)) for i in step.get("show", [])]
            for unit, offset in pulls:
                moves.append((list(range(len(rows), len(rows)+len(unit))), offset))
                rows += [[p, c, m[:3, 3], m[:3, :3]] for p, c, m in unit]
                new += [(*item, np.array(offset, float)) for item in unit]
            # The arrows start at the hole. `past` carries them through a unit that would cover their heads.
            arrows = [(b, a + step.get("past", 0)*(a-b)/np.linalg.norm(a-b))
                      for a, b in np.array(pull.pull(assembly.lib, rows, moves)[1], float)]
            arrows += step.get("arrows", [])
            focus = None
            for port in step.get("unplug", {}):
                # An arrow beside each plug, from its socket outwards.
                plug = leads.seated(parts[leads.BRICK][0] + ".dat", at[leads.BRICK], port)
                arrows.append([(plug @ [24, 0, z, 1])[:3] for z in (4, 105)])
                # Stay near the brick, so that the cables leave the picture.
                focus = draw.frame([(*parts[leads.BRICK][:2], at[leads.BRICK], True)], step["eye"], pad=75)
            page = draw.step(dest, n, old, new, step["eye"], arrows=arrows, boxparts=[], cables=cables,
                             tags=step.get("tags", []), focus=focus)
        if step.get("turned"):
            turn_mark(draw, page, n)
        save(page, f"{n}.webp")
        print(n, step["id"], *draw.REPORT.get(n, ()), flush=True)


def bill(groups):
    """Recount raw placements by design, colour and chapter."""
    from zipfile import ZipFile
    from lengths import length
    from count_guide import D
    columns = []
    for key, _, rows, _ in groups:
        column = Counter((Path(row.split()[14]).stem, int(row.split()[1]))
                         for row in rows.values())
        if key == "color-front":
            if column != columns[-1]:
                raise ValueError("The colour sensor mountings must use the same four pieces")
            continue
        columns.append(column)
    labels = ["Base", "Colour sensor", "Touch", "Gyro", "Ultrasonic", "Lift", "Cuboid"]
    text = ["# Parts for Robot Educator", "",
            "Use the Base column and add each chosen module once. The colour sensor column covers either "
            "position of the same sensor. Use the lift with a bare base or with the rear "
            "gyro. The cuboid can accompany any build.", "",
            "The final column gives the quantity in one 45544 set by shape across all colours. "
            "Design numbers and colours follow [LDraw](../../../../../ldraw/AUTHORS.md). "
            "Length matches the blue number in the parts box.", "",
            "| Part | Colour | Description | Length | " + " | ".join(labels) + " | Set |",
            "| --- | ---: | --- | ---: |" + " ---: |"*(len(labels)+1)]
    with ZipFile(ROOT / "ldraw/used-parts.zip") as lib:
        for part, colour in sorted(set().union(*columns)):
            line = lib.read(f"ldraw/parts/{part}.dat").decode().splitlines()[0]
            title = " ".join(line[2:].strip().split())
            qty = " | ".join(str(c[part, colour] or "·") for c in columns)
            stock = D["sets"]["45544"][norm(part)]
            text.append(f"| {part} | {colour} | {title} | {length(line) or '·'} | {qty} | {stock} |")
    totals = " | ".join(str(sum(c.values())) for c in columns)
    text += [f"| **Total** | | | | {totals} | |", "",
             "Use two 35 cm cables for the base. Add a 50 cm cable for the gyro "
             "and one 25 cm cable for each other mounted device. The four-sensor "
             "build uses six leads, leaving one 25 cm lead spare. "
             "Cables are separate from the piece totals.", "",
             "[Building guide](BUILD.md) · [Source and drawing credits](CREDITS.md)", ""]
    return "\n".join(text)


def pages(groups, guide):
    """Share the reader artwork with the English CAD pages."""
    import os
    profile = json.loads((SAVED.parent / "profile.json").read_text())
    if set(profile["modules"]) != set(guide["modules"]):
        raise ValueError("A module does not match the LEGO source list")
    yield HERE / "PARTS.md", bill(groups)
    number = 0
    for key, plan, rows, frames in groups:
        base = key == HERE.name
        book = HERE if base else HERE / key
        title = guide["name"] if base else plan["reader"]["title"][0]
        root = os.path.relpath(ROOT, book).replace(os.sep, "/")
        images = f"{root}/robots/{HERE.name}/guide"
        url = profile["url"] if base else profile["modules"][key]
        if url not in (book / "model.ldr").read_text():
            raise ValueError(f"Check the LEGO manual URL for {key}")
        source = f"[LEGO Education]({url})"
        text = [f"# {title}", "", f"{len(rows)} pieces · {len(frames)} steps · "
                f"[LDraw](model.ldr) · [Step plan](plan.json) · [Credits](CREDITS.md)", ""]
        if base:
            text.extend([f"![Robot Educator]({images}/cover.webp)", ""])
            text.extend([item[0] + "\n" for item in guide["use"]])
            text.extend(["The piece counts include the rechargeable battery and exclude cables. "
                         "Use two 35 cm leads for the drive. Keep the loose loops above the tyres.", "",
                         "## Modules", "",
                         "| Build | Extra pieces | Connection |",
                         "| --- | ---: | --- |"])
            for option, part_plan, part_rows, _ in groups[1:]:
                lead = next((route for name, route in part_plan.get("routes", {}).items()
                             if name != "start"), None)
                wire = f"{lead['port']} · {lead['mm']//10} cm" if lead else "Separate target"
                text.append(f"| [{part_plan['reader']['title'][0]}]({option}/BUILD.md) "
                            f"| {len(part_rows)} | {wire} |")
            text += ["", "The base with four sensors takes 116 pieces. The lift configuration "
                     "takes 129 pieces, or 141 with the gyro. Add 34 for the cuboid.",
                     "", "Use 56 mm as the wheel diameter and 120 mm as the distance between tyre centres. "
                     "Left drive uses B and right drive uses C.", "",
                     "[Parts by module](PARTS.md) · [Rebuild and check the drawings](README.md)", ""]
        else:
            text.extend(["[Return to the driving base](../BUILD.md)", ""])
            if key != "cuboid":
                text.extend(["Start with the wired base. The drawings show this module on its own "
                             "until the mounting step. Other accessories are omitted for clarity.", ""])
        text.extend([f"Original design by {source}. Redrawn by Brick Studio with parts from "
                     f"[LDraw.org]({root}/ldraw/AUTHORS.md). Brick Studio split and reordered some "
                     "steps and changed the cable routes in this guide.", "", "## Assembly", ""])
        for frame in frames:
            number += 1
            step = frame.step
            pages = plan["sourcePages"][step["id"]]
            if isinstance(pages, int):
                pages = [pages]
            links = " · ".join(f"[PDF page {page}]({url}#page={page})" for page in pages)
            text.extend([f"### {number} · {links}", ""])
            text.extend(f"{i}. {line}" for i, line in enumerate(step["text"][0], 1))
            text.extend(["", f"![{title} step {number}]({images}/{number}.webp)", ""])
        if base:
            section = batteries(groups)
            text.extend([f"## {section['title'][0]}", "",
                         "These steps are our own and come after the last module. They use no new parts.", ""])
            for n, step in enumerate(section["steps"], sum(len(g[3]) for g in groups) + 1):
                text.extend([f"### {n}", ""])
                text.extend(f"{i}. {line}" for i, line in enumerate(step["text"][0], 1))
                text.extend(["", f"![{title} step {n}]({images}/{n}.webp)", ""])
        credits = [f"# {title}", "", "Author: Brick Studio", "",
                   f"Original design and manual by {source} for Education Core Set 45544. "
                   "The original publication and design retain their own terms.", "",
                   "Redrawn by Brick Studio from independent LDraw placements. "
                   "The instructions divide several assemblies into smaller steps, "
                   "with new views, piece boxes, cable routes and captions. "
                   f"See the [source pages](BUILD.md) and [editable plan](plan.json).", "",
                   f"Original drawings by Brick Studio are licensed under [CC BY-SA 4.0]({guide['license']}). "
                   f"Parts from LDraw.org under CC BY 2.0 and 4.0. See [individual authors "
                   f"and licences]({root}/ldraw/AUTHORS.md) and [drawing terms]({root}/DRAWINGS.md).", "",
                   f"LEGO PDF SHA-256 · `{plan['pdfSha256']}`", ""]
        yield book / "BUILD.md", "\n".join(text)
        yield book / "CREDITS.md", "\n".join(credits)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=ROOT / "build" / HERE.name)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--books", action="store_true", help="Update PARTS.md and the build pages and credits beside each plan")
    ap.add_argument("--snapshot", help="Export the assembled view of a step ID to the output folder")
    args = ap.parse_args()
    groups, guide, rows = builds()
    check_inventory(groups, guide)
    for book, content in pages(groups, guide):
        if args.books:
            book.write_text(content)
        if args.check and book.read_text() != content:
            raise ValueError(f"Outdated build page {book}")
    if args.snapshot:
        frame = next((f for _, _, _, frames in groups for f in frames
                      if f.step["id"] == args.snapshot), None)
        if not frame:
            raise ValueError(f"Unknown step {args.snapshot}")
        args.output.mkdir(parents=True, exist_ok=True)
        path = args.output / f"{args.snapshot}.ldr"
        labels = ["0 Author: Brick Studio", "0 // Original design by LEGO Education, see CREDITS.md"]
        path.write_text("\n".join(step_plan.assembly_lines(frame, rows, labels))+"\n")
        return
    if args.check:
        expected = {"cover.webp"} | {f"{k+1}.webp" for k in range(len(guide["steps"]))}
        actual = {p.name for p in SAVED.glob("*.webp") if p.stat().st_size}
        if actual != expected:
            raise ValueError(f"Check numbered pictures: {sorted(expected ^ actual)}")
        if json.loads((SAVED / "model.json").read_text()) != guide:
            raise ValueError("The saved reader does not match the plans")
    if not args.check or args.images or args.only:
        args.output.mkdir(parents=True, exist_ok=True)
    if not args.check and not args.only:
        (args.output / "model.json").write_text(json.dumps(guide, ensure_ascii=False, indent=2)+"\n")
    if args.images or args.only:
        ids = [s["id"] for _, plan, _, _ in groups for s in plan["steps"]] + [s["id"] for s in batteries(groups)["steps"]]
        selection = select_steps(args.only, len(ids), {v:k+1 for k,v in enumerate(ids)}) if args.only else range(1,len(ids)+1)
        render(groups, rows, args.output, selection, not args.only)


if __name__ == "__main__":
    main()
