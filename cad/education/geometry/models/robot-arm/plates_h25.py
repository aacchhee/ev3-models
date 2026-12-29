"""Use the shared tray, projection, socket, sight and arrow helpers for H25."""
from pathlib import Path
import ctypes
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from PIL.PngImagePlugin import PngInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
VARIANTS = ROOT / "cad/variants"
sys.path[:0] = [str(ROOT / "tools/routine-check"), str(VARIANTS), str(ROOT / "tools/hole-marks"),
                str(VARIANTS / "simple-sugo-standard"), str(ROOT / "cad")]
import assembly
import draw
import leads
import pull
from generate import select_steps

from connections import Library
from functools import cache


class Parts(Library):
    @cache
    def holes(self, part):
        # One socket uses a full-depth primitive in a 10 LDU thin liftarm.
        # Trim the inferred sockets to the two physical faces.
        sockets = super().holes(part)
        if part == "32449.dat":
            limits = np.array([np.inf, 5., np.inf])
            sockets = [(np.clip(a, -limits, limits), np.clip(b, -limits, limits)) for a, b in sockets]
        if part == "64179.dat":
            # The central holes in the end bars have 2 LDU of counterbore.
            # Mark the rim at the inner face, not the recessed cylinder.
            def rim(point):
                x, y, z = point
                if x == y == 0 and abs(z) == 52:
                    return np.array([x, y, np.copysign(50., z)])
                return point
            sockets = [(rim(a), rim(b)) for a, b in sockets]
        return sockets


assembly.lib = Parts(ROOT / "ldraw/used-parts.zip")
draw.PAL[28] = "ab9069"
draw.PAL[334] = "daae47"
draw.tube = leads.register


def compile_renderer():
    """Build the local CPU rasterizer in scratch space, never the source tree."""
    with TemporaryDirectory() as tmp:
        lib = Path(tmp) / "h25.so"
        subprocess.run(["c++", "-std=c++17", "-O3", "-shared", "-fPIC", str(HERE/"raster.cpp"),
                        "-o", str(lib)], check=True)
        paint = ctypes.CDLL(str(lib)).raster
    paint.restype = None
    paint.argtypes = [ctypes.c_int] * 3 + [ctypes.c_void_p, ctypes.c_int] + [ctypes.c_void_p] * 8
    return paint


paint = compile_renderer()


def raster(items, eye, w, h, box, ss, up=(0, -1, 0)):
    camera = draw.camera(eye, up)
    x, y, scale = box
    triangles, colours, owners = [], [], []
    for i, (name, colour, matrix, _) in enumerate(items):
        faces, inks = draw.coloured(name + ".dat")
        transform = camera @ matrix[:3, :3]
        shift = camera @ matrix[:3, 3] - [x, y, 0]
        triangles.append(faces.reshape(-1, 3) @ transform.T + shift)
        colours.append(np.where((inks == 16) | (inks == 24), colour, inks))
        owners.append(np.full(len(inks), i, dtype=np.int32))
    coords = np.concatenate(triangles).astype(np.float32)
    coords *= scale * ss
    indices = np.concatenate(owners)
    ink = np.concatenate(colours)
    unique, inv = np.unique(ink, return_inverse=True)
    rgb = np.array([draw.rgb(int(i)) for i in unique], dtype=np.uint8)[inv]
    light = np.isin(ink, (15, 71, 7, 151, 135, 179, 383, 494))
    fresh = np.array([i[-1] for i in items], dtype=np.uint8)[indices]
    out = np.empty((h, w, 3), dtype=np.uint8)
    depth = np.empty((h, w), dtype=np.float32)
    mask = np.empty((h, w), dtype=bool)
    coverage = np.empty((h * ss, w * ss), dtype=bool)
    arrays = [rgb, indices, fresh, light, out, depth, mask, coverage]
    paint(w, h, ss, coords.ctypes.data, len(ink), *(a.ctypes.data for a in arrays))
    raster.z = depth / (scale * ss)
    raster.new = mask
    return out, coverage


draw.raster = raster
small_view = draw.inset


def protect_header(image, inset, busy, size=None):
    # The zoom helper knows the assembly bounds. Reserve the step and tray too.
    busy = busy | (np.asarray(image) != 255).any(axis=2)
    if small_view(image, inset, busy, size):
        return True
    return False


draw.inset = protect_header


def faded(plate, cables):
    """Draw the leads that nobody touches in a step pale, like the parts in place."""
    def view(file, number, old, new, eye, **options):
        return plate(file, number, [*old, *((cable, 906, np.eye(4)) for cable in cables)], new, eye, **options)
    return view


def tray(step, pieces):
    """A complete large motor comes from the kit with its rotating hub."""
    result = []
    for key in step["refs"]:
        part, colour, _ = pieces[key]
        if part == "99617c01":
            continue
        result.append(("95658" if part == "99550c01" else part, colour))
    return result


def section(ids, pieces, *, fit_support=False):
    """See the keyed shaft through its support. Project both at the same scale."""
    key = next(i for i in ids if assembly.lib.male(pieces[i][0] + ".dat"))
    t = pieces[key][2]
    axis = t[:3, 0]
    up = np.array([0, -1, 0] if abs(axis[1]) < .8 else [0, 0, 1])
    eye = np.cross(axis, up)
    width, height = 430, 172
    m = draw.camera(eye, up)
    shaft = assembly.placed(assembly.lib.pin_axis(pieces[key][0]+".dat"), t) @ m.T
    lo, hi = sorted(shaft[:, 0])
    scale = min(3.4, (width-32) / (hi-lo+20))
    box = ((lo+hi-width/scale)/2, shaft[0, 1]-height/(2*scale), scale)
    scene = [(*pieces[i], True) for i in ids if i != key]
    if not scene:
        raise ValueError("A cutaway needs a housing")
    # Frame the full double-ended sleeve, including the opposite axle.
    if fit_support:
        start, end = draw.frame(scene + [(*pieces[key], True)], eye, 0, up)
        centre = (start + end) / 2
        scale = min(3.4, (width-24)/(end-start)[0], (height-20)/(end-start)[1])
        box = centre[0]-width/(2*scale), centre[1]-height/(2*scale), scale
    image = Image.fromarray(raster(scene, eye, width, height, box, 2, up)[0])
    shaft, mask = raster([(*pieces[key], True)], eye, width, height, box, 2, up)
    from PIL import ImageFilter
    shape = Image.fromarray(mask.astype(np.uint8)*255).resize((width,height), Image.Resampling.LANCZOS)
    image.paste((50, 65, 75), (0, 0, width, height), shape.filter(ImageFilter.MaxFilter(5)))
    image.paste(Image.fromarray(shaft), mask=shape)
    return image


def pointer_view(pieces, w, h):
    """The seated pointer just touching the switch button."""
    items = [(*pieces[i], True) for i in (36, 37, 39, 40, 41, 42)]
    return draw.straight(items, [.36, -1, -.73], w, h)


def orientation(pieces, n):
    im = Image.new("RGB", (1420, 720), "white")
    ImageDraw.Draw(im).text((36, 22), str(n), font=draw.F(84), fill=draw.DARK)
    for x, good in ((0, False), (710, True)):
        items = []
        for i in (36, 37, 39, 40, 41, 42):
            name, colour, at = pieces[i]
            if not good and i == 41:
                at = at.copy()
                a = np.deg2rad(40)
                c, s = np.cos(a), np.sin(a)
                at[:3, :3] = [[c, 0, -s], [0, 1, 0], [s, 0, c]]
            items.append((name, colour, at, True))
        eye = [.36, -1, -.73]
        image = draw.straight(items, eye, 690, 590)
        im.paste(draw.tick(image, good), (x+10, 114))
    return im


EDGE = (120, 200, 165)
# At level the gap between the rails runs from -453 to -411 LDU.
SPACER_TOP = -452


def framed(plate, *views):
    """One row. Place wide, matched views on the same baseline."""
    cells = [plate.width // len(views)] * len(views)
    if max(view.width for view in views) > cells[0]-20:
        # Views of different widths share the space left over.
        spare = (plate.width - sum(view.width for view in views)) // len(views)
        cells = [view.width+spare for view in views]
    sheet = Image.new("RGB", (plate.width, plate.height + max(v.height for v in views) + 32), "white")
    sheet.paste(plate)
    for i, view in enumerate(views):
        if view.width > cells[i]-20:
            raise ValueError("Detail too wide")
        x, y = sum(cells[:i]) + (cells[i]-view.width)//2, plate.height+12
        sheet.paste(view, (x, y))
        ImageDraw.Draw(sheet).rounded_rectangle((x-5, y-5, x+view.width+5, y+view.height+5),
                                                12, outline=EDGE, width=4)
    return sheet


def close_view(items, detail, w, h, margin=20):
    """Project a detail together with its world-coordinate annotations."""
    eye, up = detail["eye"], detail.get("up", [0, -1, 0])
    m = draw.camera(eye, up)
    lo, hi = draw.frame(items, eye, 0, up)
    centre = (lo+hi)/2 if "centre" not in detail else (m @ detail["centre"])[:2]
    scale = detail.get("scale", min((w-2*margin)/(hi[0]-lo[0]), (h-2*margin)/(hi[1]-lo[1])))
    corner = centre - np.array([w, h])/(2*scale)
    im = Image.fromarray(raster(items, eye, w, h, (*corner, scale), 2, up)[0])

    def project(xyz):
        return tuple(((m @ xyz)[:2]-corner)*scale)

    return im, project


def pair_checks(plate, pieces, detail):
    """Compare only the named orientation. The correct one always uses the seated parts."""
    views = []
    w, h = plate.width//2-28, detail["height"]
    for good in (False, True):
        at = {key: pieces[key][-1] for key in detail["parts"]}
        if not good:
            for ids, degrees, axis, pivot in detail.get("turn", []):
                transform = assembly.rotation(degrees, axis, pivot)
                for key in ids:
                    at[key] = transform @ at[key]
            for ids, xyz in detail.get("move", []):
                for key in ids:
                    at[key] = assembly.shift(*xyz) @ at[key]
        for ids, xyz in detail.get("separate", []):
            for key in ids:
                at[key] = assembly.shift(*xyz) @ at[key]
        group = [(*pieces[i][:2], mat, i not in detail.get("pale", [])) for i, mat in at.items()]
        view, project = close_view(group, detail, w, h, margin=42)
        pen = ImageDraw.Draw(view)
        ink = draw.GREEN if good else (211, 34, 34)
        if "axisPins" in detail:
            points = [project(at[i][:3, 3]) for i in detail["axisPins"]]
            a, b = np.array(points)
            a, b = a-.8*(b-a), b+.8*(b-a)
            for width, colour in ((12, "white"), (6, ink)):
                pen.line([tuple(a), tuple(b)], fill=colour, width=width)
            for x, y in points:
                pen.ellipse((x-13,y-13,x+13,y+13), fill=ink, outline="white", width=3)
        if "gear" in detail:
            x, y = project(at[detail["gear"]][:3, 3])
            pen.ellipse((x-23,y-23,x+23,y+23), outline=ink, width=5)
            sign = -1
            end = (x+sign*68, y)
            pen.line([(x+sign*23,y), end], fill=ink, width=4)
            pen.text((end[0]+sign*33, end[1]), "8T", fill=draw.DARK,
                     font=draw.F(34), anchor="mm", stroke_fill="white", stroke_width=3)
        for number, point in detail.get("numbers", []):
            x, _ = project(point)
            pen.text((x, h-24), str(number), font=draw.F(32), fill=draw.DARK, anchor="mm")
        views.append(draw.tick(view, good, (8, 8) if not detail.get("gear") else (12, 186)))
    return framed(plate, *views)


def paired_panels(file, n, frame, pieces, options, old):
    """Each half has its own camera and sight check. Show one combined parts box."""
    step = frame.step
    detail = step["detail"]
    w, h = 860, 1000
    sheet = Image.new("RGB", (2*w, h), "white")
    for i, (title, keys, eye) in enumerate(detail["pairs"]):
        fixed = [pieces[k] for k in step.get("fixed", []) if k in keys]
        groups = [(fixed, [0, 0, 0])] if fixed else []
        for ids, distance in frame.pull:
            group = [pieces[k] for k in ids if k in keys]
            if group:
                groups.append((group, distance))
        view = draw.auto(file, n, old, groups, eye, whole=step.get("whole", False),
                         **{**options, "W": w, "H": h})
        print(n, title, draw.REPORT[n], flush=True)
        top = 220 if fixed else 122
        if i:
            view.paste("white", (0, 0, w, top))
        pen = ImageDraw.Draw(view)
        pen.text((w-95, 70), title, fill=draw.DARK, font=draw.F(52), anchor="mm")
        sheet.paste(view, (i*w, 0))
    return sheet


def assembled_view(plan, pieces, key, detail, w, h):
    """Rebuild one stage for a small seated overview, omitting the two loose loads."""
    shown = []
    for step in plan["steps"]:
        if "only" not in step:
            shown.extend(step["refs"]+step.get("join", []))
        if step["id"] == key:
            break
    else:
        raise ValueError(key)
    items = [(*pieces[k], k in detail.get("emphasis", [])) for k in shown]
    for route in detail.get("routes", []):
        cable = draw.tube("overview"+route, leads.route(plan["routes"][route], pieces))
        items.append((cable, 72, np.eye(4), True))
    return close_view(items, detail, w, h)


def support_view(plan, pieces, detail, w=632, h=456, stand=None):
    """Identify where a helper should hold A. Point to the casing, clear of joints."""
    view, project = assembled_view(plan, pieces, detail["at"], detail, w, h)
    x, y = project(detail["hold"])
    pen = ImageDraw.Draw(view)
    at = (w-125, h-126)
    if stand:
        bench_aids(view, project, stand)
        at = (24, round(y)+64)
        badge(pen, at[0]+42, at[1]+136, 1)
    pen.line([(x, y), (at[0]+32, at[1])], fill=draw.DARK, width=4)
    pen.ellipse((x-10, y-10, x+10, y+10), fill=draw.DARK, outline="white", width=2)
    # A palm beneath a block. Keep this symbol outside the model silhouette.
    a, b = at
    pen.rounded_rectangle((a+18,b+4,a+68,b+46), 5, fill=(223,242,232), outline=draw.DARK, width=4)
    if stand:
        pen.text((a+43, b+24), "A", anchor="mm", font=draw.F(30), fill=draw.DARK)
    palm = [(0,61),(19,53),(66,53),(73,58),(73,64),(68,69),(42,69),
            (67,71),(104,49),(112,49),(116,56),(114,62),(69,94),(20,94),(0,87)]
    outline = [(a+i,b+j) for i,j in palm]
    pen.polygon(outline, fill=(255,218,155))
    pen.line(outline+[outline[0]], fill=draw.DARK, width=4, joint="curve")
    pen.rounded_rectangle((a-4,b+54,a+14,b+96), 3, fill=(55,99,119), outline=draw.DARK, width=3)
    return view


def badge(pen, x, y, number):
    pen.ellipse((x-24, y-24, x+24, y+24), fill=draw.DARK)
    pen.text((x, y), str(number), anchor="mm", fill="white", font=draw.F(32))


def bench_aids(view, project, stand):
    """Project the two visible faces of the aids in the level wrist and rail views."""
    x, z = stand["centre"]
    top, width, spacer = stand["top"], stand["width"], stand["spacer"]
    pen = ImageDraw.Draw(view)

    def block(y1, y2, a, b):
        left, start = project([x-a/2, y1, z-b/2])
        joint, end = project([x+a/2, y2, z-b/2])
        right, _ = project([x+a/2, y2, z+b/2])
        pen.rectangle((left, start, joint, end), fill=(255, 222, 161), outline=draw.DARK, width=2)
        pen.rectangle((joint, start, right, end), fill=(236, 184, 102), outline=draw.DARK, width=2)

    block(SPACER_TOP, SPACER_TOP+spacer, width, width)
    block(top, -10, width, width)
    block(top, top+10, width, width)
    block(-10, 0, *stand["foot"])


def plug_view(port, end, route, pieces):
    """Isolate the housing and show the key before insertion and after seating."""
    part = 7 if end else route["device"]
    cable = leads.route(route, pieces, not end and "free" in route)
    pose = cable[1+end]
    name = leads.register(f"plug{port}{end}", cable, end)
    base = pose[:3, 3]
    x, y, z = pose[:3, :3].T
    direction = .7*x + .95*y + .95*z
    up = [0, -1, 0] if port != "A" or end else [0, 0, -1]
    side = Image.new("RGB", (656, 336), "white")
    for panel, pull in enumerate((30 if part == 37 else 40, 0)):
        settings = {"eye": direction, "up": up, "centre": base + (10+pull/2)*z + 4*y,
                    "scale": 4.5 if pull else 6.3}
        items = [(*pieces[part], False), (name, 906, assembly.shift(*(pull*z)), True)]
        view, project = close_view(items, settings, 324, 336)
        if pull:
            pen = ImageDraw.Draw(view)
            a, b = [np.array(project(base + 21*y + d*z)) for d in (pull+2, 6)]
            if np.any(np.minimum([a,b], np.array(view.size)-[a,b]) < 10):
                raise ValueError(("Plug arrow outside view", port, end, a, b))
            u = (b-a)/np.linalg.norm(b-a)
            v = np.array([-u[1],u[0]])
            for col, size in (("white", 3), (draw.GREEN, 0)):
                pen.line([tuple(a),tuple(b-10*u)], fill=col, width=8+2*size)
                pen.polygon([tuple(point) for point in (
                    b+size*u, b-21*u+(11+size)*v, b-21*u-(11+size)*v)], fill=col)
        side.paste(view, (332*panel, 0))
    label = "EV3  " + port if end else port
    pen = ImageDraw.Draw(side)
    pen.rounded_rectangle((10,10,32+pen.textlength(label,font=draw.F(32)),58), 10, fill=draw.DARK)
    pen.text((21,34), label, anchor="lm", font=draw.F(32), fill="white")
    return side


def withdrawal(plan, pieces, detail):
    """Look along the links from the wrist. Show both aids leaving on the new rail side."""
    show = detail["withdraw"]
    steps = {step["id"]: step for step in plan["steps"]}
    stand = steps[show["stand"]]["detail"]["stand"]
    rail = show["rail"]
    if rail not in steps[show["link"]]["join"]:
        raise ValueError("Exit rail must be on the closing link")
    parts = [(*pieces[k], k == rail) for k in detail["parts"]]
    view, project = close_view(parts, show, 620, 712)
    pen = ImageDraw.Draw(view)
    x, z = stand["centre"]
    top, width, spacer = stand["top"], stand["width"], stand["spacer"]
    side = pieces[rail][2][0, 3]
    if side <= x:
        raise ValueError("Check the stand exit side")

    bench_aids(view, project, stand)
    for number, y in [(2, SPACER_TOP+spacer/2), (3, top/2)]:
        a, b = project([x+width/2, y, z])
        end, _ = project([side+120, y, z])
        pen.line((a+5, b, end-26, b), fill=draw.GREEN, width=10)
        pen.polygon([(end-32, b-15), (end, b), (end-32, b+15)], fill=draw.GREEN)
        badge(pen, end+36, b, number)
    mark, height = project([side, pieces[rail][2][1, 3], z])
    pen.line((mark, height, mark+75, height+43), fill=draw.DARK, width=3)
    pen.ellipse((mark-7, height-7, mark+7, height+7), fill=draw.DARK, outline="white", width=2)
    number = list(steps).index(show["link"]) + 1
    pen.text((mark+83, height+43), str(number), anchor="lm", fill=draw.DARK, font=draw.F(32))
    helper = support_view(plan, pieces, detail["support"], 656, view.height, stand)
    return helper, view


def wrist_targets(file, step, pieces, w=672, h=456):
    """Magnify the two tan tips with the same pull, marks and arrows as the main view."""
    detail = step["detail"]
    keys = detail["parts"]
    shift = np.array(step["pull"][0][1])
    rows = [[pieces[i][0], pieces[i][1], pieces[i][2][:3, 3].tolist(),
             pieces[i][2][:3, :3].ravel().tolist()] for i in keys]
    moved = [j for j, i in enumerate(keys) if i in step["join"]]
    offsets = np.zeros((len(keys), 3))
    offsets[moved] = shift
    arrows = pull.pull(assembly.lib, rows, [(moved, shift)])[1]
    marks = draw.marks(rows, offsets)
    old = [pieces[i] for i in keys if i not in step["join"] and i not in (249, 250)]
    fresh = [(*pieces[keys[i]], shift) for i in moved]
    fresh.extend((*pieces[i], (0, 0, 0)) for i in keys if i in (249, 250))
    eye = detail["eye"]
    centre = (draw.camera(eye) @ detail["centre"])[:2]
    half = np.array([w-80, h-50]) / (2*detail["scale"])
    labels = [(text, np.add(point, shift), dx, dy) for text, point, dx, dy in detail.get("labels", [])]
    view = draw.step(file, None, old, fresh, eye, arrows=arrows, rings=marks,
                     focus=(centre-half, centre+half), W=w, H=h, boxparts=[], extra=labels)
    if draw.step.hidden:
        raise ValueError(f"Turn the detail towards {draw.step.hidden}")
    return view


def tilted(pose, keys, pieces):
    """Turn a unit about the point where it is held, a fitted part or the hooks of the battery."""
    pivot = pose["at"] if "at" in pose else pieces[pose["pivot"]][2][:3, 3]
    turn = assembly.rotation(pose["degrees"], pose["axis"], pivot)
    return turn, {**pieces, **{k: (*pieces[k][:2], turn @ pieces[k][2]) for k in keys}}


def latches(pose):
    """Arrows from both clips of the open battery or lid to their catches in the EV3."""
    turn = assembly.rotation(pose["degrees"], pose["axis"], pose["at"])
    return [((turn @ [*clip, 1])[:3], np.array(clip, float)) for clip in pose["clips"]]


def battery(file, n, frame, plan, pieces):
    """The extra section for AA batteries. The lid takes the place of the rechargeable battery.

    `spread` holds the unit that comes off or goes back on, and its way out."""
    step = frame.step
    name = step["id"]
    pieces = {**pieces, 276: ("99143", 71, pieces[7][2] @ assembly.shift(0, 90, 0))}
    (unit, way), = step.get("spread", [([], [0, 0, 0])])
    rest = [k for k in frame.before if k not in unit]
    fresh = {"battery-start": rest, "battery-lid": [7, 276]}.get(name, [])
    old = [pieces[k] for k in rest if k not in fresh]
    new = [(*pieces[k], [0, 0, 0]) for k in fresh] + [(*pieces[k], way) for k in unit]
    arrows, marks = [], []
    if name in plan["tilt"]:
        # The lid swings open about its hooks, away from the clips.
        pose = plan["tilt"][name]
        _, shown = tilted(pose, pose["parts"], pieces)
        new = [(*shown[k], [0, 0, 0]) for k in fresh]
        arrows = [(b, a) for a, b in latches(pose)]
    if unit:
        rows = [[p, c, m[:3, 3].tolist(), m[:3, :3].ravel().tolist()]
                for p, c, m in (pieces[k] for k in rest + unit)]
        moved = list(range(len(rest), len(rows)))
        arrows = pull.pull(assembly.lib, rows, [(moved, way)])[1]
        if name == "battery-beam":
            arrows = [(b, a) for a, b in arrows]
        else:
            shifts = np.zeros((len(rows), 3))
            shifts[moved] = way
            marks = draw.marks(rows, shifts)
    # Cables stay in place. Only the overview shows them in full.
    colour = 906 if name == "battery-start" else 72
    cables = [(leads.route(plan["routes"][port], pieces), colour) for port in step["routes"]]
    im = draw.step(file, n, old, new, step["eye"], arrows=arrows, rings=marks, boxparts=[],
                   cables=cables, W=1370, H=980)
    save(im, file, plan, name)


def render(file, n, frame, plan, pieces):
    step = frame.step
    if "optional" in step:
        battery(file, n, frame, plan, pieces)
        return
    seated = pieces
    name = step["id"]
    if name in plan.get("tilt", {}):
        pose = plan["tilt"][name]
        _, pieces = tilted(pose, pose.get("parts", step.get("join")), pieces)
    # Separate loose mirrored units in the drawing so their insertion
    # paths cannot overlap. The assembled transforms stay untouched.
    if "spread" in step:
        pieces = pieces.copy()
        for keys, offset in step["spread"]:
            for key in keys:
                design, colour, transform = pieces[key]
                pieces[key] = design, colour, assembly.shift(*offset) @ transform
    groups = [([pieces[i] for i in group], offset) for group, offset in frame.pull]
    fixed = step.get("fixed", [])
    old = [pieces[i] for i in frame.before if i not in fixed]
    if fixed:
        # A loose assembly starts with full-colour parts, including its
        # stationary reference. Only the parts with an offset get arrows.
        groups.insert(0, ([pieces[i] for i in fixed], [0, 0, 0]))

    options = dict(boxparts=tray(step, pieces), W=1370, H=980)
    if name == "close-lower":
        options.update(W=1720, H=1110)
    if name == "stage-18":
        options["H"] = 1220
    if name in plan["sections"]:
        options["W"] = 1440
    if "routes" in step:
        options["cables"] = [(leads.route(plan["routes"][k], pieces, name == "base-leads"), 906) for k in step["routes"]
                             if k not in step.get("fixedRoutes", [])]
    if "previous" in step.get("detail", {}):
        options["cables"].extend((leads.route(plan["routes"][k], pieces), 72)
                                 for k in step["detail"]["previous"])
    if "tags" in step:
        options["tags"] = list(step["tags"])
    if name == "base-leads":
        for port, (cable, _) in zip(step["routes"], options["cables"], strict=True):
            options["tags"].append((port, cable[2][:3, 3], 0, -72, 901))
    if name == "join-base":
        plugs = options.pop("tags")
        cables = options.pop("cables")
        # Until both halves meet, the leads from step 43 hang from the moving half.
        (_, offset), = frame.pull
        hanging = [leads.moved(leads.route(plan["routes"][k], pieces, loose=True), offset) for k in step["routes"]]
        options["cables"] = [(cable, 906) for cable in hanging]
        options["tags"] = [(port, cable[2][:3, 3], 0, -72, 901)
                           for port, cable in zip(step["routes"], hanging, strict=True)]
    eye = step["eye"]
    if "pairs" in step.get("detail", {}):
        im = paired_panels(file, n, frame, pieces, options, old)
    elif name == "set-pointer":
        im = orientation(pieces, n)
    elif name == "watch-lift":
        im = Image.new("RGB", (1370, 130), "white")
        ImageDraw.Draw(im).text((36, 22), str(n), font=draw.F(84), fill=draw.DARK)
    elif name == "clear-path":
        from initial_pose import swept
        im = swept(n, pieces, frame.assembled, [cable for cable, _ in options["cables"]], (1370, 980))
    elif name in ("finish", "set-level", "hands-free", "first-check", "send-only",
                  "watch-return", "start-empty", "power-off"):
        pieces_in_view = [(*pieces[i], (0, 0, 0)) for i in frame.assembled]
        im = draw.step(file, n, [], pieces_in_view, eye, **options)
    elif groups and not frame.pull:
        im = draw.step(file, n, old, [(*pieces[i], [0, 0, 0]) for i in fixed], eye, **options)
    elif groups:
        # For an axle that exits an enclosed stack, look along the axle
        # from the far end. An oblique return view points into the case.
        selector, marks, plate = draw.plan, draw.marks, draw.step
        hand = latches(plan["tilt"][name]) if name == "stage-02" else step.get("arrows", [])
        covered = step.get("detail", {}).get("covered", [])
        if covered:
            # An earlier part hides these holes. Its own ring marks the way in.
            behind = {i for i, k in enumerate(k for k in frame.before if k not in fixed) if k in covered}
            draw.marks = lambda rows, shifts: [m for m in marks(rows, shifts) if m[2].row not in behind]
        if "exitEye" in step.get("detail", {}):
            def end_view(sight, first):
                far = step["detail"]["exitEye"]
                hidden, missing = sight.look(first)
                unseen, absent = sight.look(far)
                if missing & absent:
                    raise ValueError(f"Hidden axle in {name}")
                return first, far, hidden & unseen
            draw.plan = end_view
        if "fixedRoutes" in step:
            draw.step = faded(plate, [draw.tube(f"{name}-{k}", leads.route(plan["routes"][k], pieces))
                                      for k in step["fixedRoutes"]])
        try:
            im = draw.auto(file, n, old, groups, eye, hand=hand,
                           whole=step.get("whole", False), **options)
        finally:
            draw.plan, draw.marks, draw.step = selector, marks, plate
        print(n, name, draw.REPORT[n], flush=True)
    else:
        im = draw.step(file, n, old, [], eye, **options)
        print(n, name, "stationary", flush=True)
    if name == "join-base":
        joined = draw.step(file, None, [pieces[i] for i in frame.assembled], [], [-.58,-1,-.55], W=970, H=640,
                           cables=cables, tags=plugs, boxparts=[])
        sheet = Image.new("RGB", (im.width, im.height+joined.height+26), "white")
        sheet.paste(im)
        x, y = (im.width-joined.width)//2, im.height+10
        sheet.paste(joined, (x,y))
        ImageDraw.Draw(sheet).rounded_rectangle((x-4,y-4,x+joined.width+4,y+joined.height+4), 10,
                                                outline=(120,200,165), width=4)
        im = sheet
    if name in {"base-leads", "stage-29", "lead-a", "lead-3"}:
        traybox = ImageDraw.Draw(im)
        data = "     ".join(f"1×  {plan['routes'][k]['cm']} cm → {k}" for k in step["routes"])
        w = traybox.textlength(data, font=draw.F(36))
        traybox.rounded_rectangle((265,24,310+w,105), 14, fill=(223,242,232), outline=(120,200,165), width=2)
        traybox.text((286,64), data, font=draw.F(36), fill=draw.DARK, anchor="lm")
    if name in plan["sections"]:
        picture = section(plan["sections"][name], pieces,
                          fit_support=name in plan.get("fullSections", []))
        x, y = im.width-picture.width-16, 16
        if im.crop((x-4, y-4, im.width, y+picture.height+4)).getextrema() != ((255, 255),)*3:
            # Keep the overview and the shaft section in separate frames.
            expanded = Image.new("RGB", (im.width, im.height + 194), "white")
            expanded.paste(im, (0, 194))
            im = expanded
        im.paste(picture, (x,y))
        ImageDraw.Draw(im).rounded_rectangle((x-4, y-4, x+picture.width+4, y+picture.height+4),
                                              10, outline=(120,200,165), width=4)
    detail = step.get("detail", {})
    if detail.get("kind") == "orientation" and "height" in detail:
        im = pair_checks(im, seated, detail)
    elif detail.get("kind") == "orientation" and name == "stage-07":
        # A stopped axle must run in the second, round hole of this support.
        enlarged = Image.new("RGB", (im.width, im.height+342), "white")
        enlarged.paste(im)
        for x, good in ((0, False), (im.width//2, True)):
            part, colour, shaft = pieces[39]
            if not good:
                shaft = assembly.shift(20, 0, 0) @ shaft
            pair = [(*pieces[38], True), (part, colour, shaft, True)]
            view = draw.straight(pair, [0, 1, 0], im.width//2-12, 330, up=(0, 0, 1))
            enlarged.paste(draw.tick(view, good), (x+6, im.height))
        im = enlarged
    if name == "rear-lugs":
        scene = [(*pieces[k], k != 125) for k in detail["parts"]]
        zoom, _ = close_view(scene, detail, 488, 360)
        if not protect_header(im, zoom, np.zeros((im.height, im.width), dtype=bool)):
            im = framed(im, zoom)
    if "brace" in detail and "+ second view" in draw.REPORT[n]:
        # Focus the second view on both brace pins without clipping either tip.
        zoom = wrist_targets(file, {**step, "detail": detail["brace"]}, pieces, 552, 560)
        im.paste(zoom, (im.width-576, max(190, (im.height-560)//2)))
    if name in ("stage-13", "lock-deck"):
        # The brick remains attached beyond the cropped working area.
        overview, _ = assembled_view(plan, pieces, name, detail["context"], 850, 480)
        im = framed(im, overview)
    if "home" in detail:
        # The pointer sets the shaft angle. Relate the keyed connector and
        # support to the fixed EV3 so a quarter-turn error is visible.
        view, project = assembled_view(plan, pieces, name, detail["home"], *detail["home"].get("size", (990, 490)))
        x, y = project([-360, -130, -171])
        ImageDraw.Draw(view).text((x, max(y, 24)), "A–D", anchor="mm", font=draw.F(29),
                                  fill=draw.DARK, stroke_width=3, stroke_fill="white")
        if name == "mount-drive":
            im = framed(im, view, pointer_view(pieces, 420, view.height))
        else:
            im = framed(im, view)
    if "stand" in detail:
        # A padded bench support and a loose spacer, separate from the kit.
        side = dict(eye=[-1, 0, 0], emphasis=[162, 179])
        view, project = assembled_view(plan, pieces, name, side, 990, 660)
        pad = ImageDraw.Draw(view)
        stand = detail["stand"]
        x, z = stand["centre"]
        top = stand["top"]
        width = stand["width"]
        insert = stand["spacer"]
        def block(y1, y2, span):
            cx, y1 = project([x, y1, z])
            edge, y2 = project([x, y2, z+span/2])
            radius = abs(edge-cx)
            pad.rounded_rectangle((cx-radius, y1, cx+radius, y2), 3,
                                  fill=(255, 222, 161), outline=draw.DARK, width=3)
            return cx, (y1+y2)/2

        block(SPACER_TOP, SPACER_TOP+insert, width)
        block(top, -10, width)
        block(top, top+10, width)
        block(-10, 0, stand["foot"][1])
        # The paired square outlines indicate external aids, not kit parts.
        for y, label in ((SPACER_TOP+insert/2, f"{insert*.4:g} mm"), (top/2, f"≈ {abs(top)*.4:.0f} mm")):
            cx, cy = project([x, y, z])
            dx = 1 if cx < view.width/2 else -1
            pad.line((cx, cy, cx+dx*62, cy), fill=draw.DARK, width=3)
            pad.text((cx+dx*70, cy), label, anchor="lm" if dx > 0 else "rm", font=draw.F(28),
                     fill=draw.DARK, stroke_width=3, stroke_fill="white")
        im = framed(im, view)
    if "withdraw" in detail:
        im = framed(im, *withdrawal(plan, pieces, detail))
    elif "support" in detail:
        helper = support_view(plan, pieces, detail["support"])
        if name in ("stage-26", "close-lower"):
            im = framed(im, wrist_targets(file, step, pieces), helper)
        elif not protect_header(im, helper, np.zeros((im.height, im.width), dtype=bool)):
            im = framed(im, helper)
    if "sight" in detail:
        # Remove the near rail in the inset only. Show the real gap at level.
        scene = [(*pieces[k], True) for k in detail["parts"]]
        view, project = close_view(scene, detail, 860, 390)
        pen = ImageDraw.Draw(view)
        for point in detail["sight"]:
            a, b = [project(xyz) for xyz in point]
            pen.line([a, b], fill=(216, 59, 45), width=6)
        im = framed(im, view)
    if name == "panels":
        overview, _ = assembled_view(plan, pieces, name, detail["context"], 830, 590)
        close, _ = assembled_view(plan, pieces, name, detail["socket"], 830, 590)
        im = framed(im, overview, close)
    if name in ("pointer", "bevel"):
        # Reverse just the newly fitted piece in a drawing copy.
        views = []
        pointer = name == "pointer"
        key, axis = (41, "y") if pointer else (201, "x")
        for right in (False, True):
            scene = []
            for i in ((38, 39, 41) if pointer else (199, 200, 194, 201)):
                part, colour, m = pieces[i]
                if i == key and not right:
                    m = assembly.rotation(180, axis, m[:3, 3]) @ m
                scene.append((part, colour, m, True))
            eye = [.14, -1, -.23] if pointer else [-1, -.24, -.4]
            views.append(draw.tick(draw.straight(scene, eye, 622, 350), right))
        im = framed(im, *views)
    if name in ("set-level", "first-check", "send-only", "clear-path", "start-empty"):
        from initial_pose import checks
        im = checks(im, name, pieces)
    if name == "watch-return":
        from initial_pose import first_moves
        im = framed(im, *first_moves(pieces, name))
    if name == "watch-lift":
        from initial_pose import first_moves
        dip, grip, lift = first_moves(pieces, name)
        im = framed(framed(im, dip, grip), lift)
    if name in ("base-leads", "join-base", "stage-29", "lead-a", "lead-3"):
        ends = {"base-leads": [0], "join-base": [1]}.get(name, [0, 1])
        im = framed(im, *(plug_view(port, end, plan["routes"][port], pieces)
                          for port in step["routes"] for end in ends))
    save(im, file, plan, name)


def save(im, file, plan, name):
    meta = PngInfo()
    for k, value in {
        "Copyright": "Original design by LEGO. Redrawn by Brick Studio.",
        "Source": plan["manual"],
        "Description": "Static reconstruction with parts from LDraw.org.",
        "LDraw terms": "https://library.ldraw.org/documentation/licenses-and-legal/legal-information",
        "License": plan["reader"]["license"],
        "Step": name,
    }.items():
        meta.add_text(k, value)
    im.save(file, pnginfo=meta)


def main():
    import argparse
    import step_plan

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cover", action="store_true", help="render only the cover and elevations")
    parser.add_argument("--only", help="stable ID or a comma-separated list, e.g. 3,7-9")
    parser.add_argument("--output", type=Path, default=ROOT/"build/h25")
    args = parser.parse_args()
    plan, rows, frames = step_plan.load(HERE)
    parts = {i: (s.split()[-1][:-4], int(s.split()[1]), assembly.reference(s.split())[1])
             for i, s in rows.items()}
    ids = {f.step["id"]: i for i, f in enumerate(frames, 1)}
    numbers = select_steps(args.only, len(frames), ids) if args.only else range(1, len(frames)+1)
    args.output.mkdir(exist_ok=True, parents=True)
    if not args.only:
        cover = plan["cover"]
        scene = [(*parts[i], [0,0,0]) for i in cover["refs"]]
        for name, eye in {"robot-arm-reference": cover["eye"], "front":[0,0,-1],
                          "side":[-1,0,0], "back":[0,0,1]}.items():
            target = args.output / f"{name}.png"
            image = draw.step(target, None, [], scene, eye, boxparts=[],
                              cables=[(leads.route(v, parts), 906) for v in plan["routes"].values()])
            save(image, target, plan, name)
    if args.cover:
        return
    for n in numbers:
        render(args.output / f"robot-arm-{n:02}.png", n, frames[n-1], plan, parts)


if __name__ == "__main__":
    main()
