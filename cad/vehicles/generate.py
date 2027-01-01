"""Render an independent vehicle from identified LDraw placements and a step plan."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps, PngImagePlugin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLS = ROOT / "tools"
# The joint checker also recognises pins moulded on a connector.
sys.path[:0] = [str(HERE.parent), str(TOOLS / "routine-check"), str(HERE.parent / "variants"),
                str(TOOLS / "hole-marks"), str(TOOLS)]
import assembly
import draw
import pull
import sight
import socket_marks
import step_plan
import vehicle_leads
from variants.generate import select_steps

draw.CUPS = True


def placement(line):
    fields = line.split()
    name, matrix = assembly.reference(fields)
    return Path(name).stem, int(fields[1]), matrix


def unpack(items):
    return [[part, colour, m[:3, 3], m[:3, :3]] for part, colour, m in items]


def view(frame, parts, settings):
    """Check actual mating axes and visible pin tips, including on loose modules."""
    step = frame.step
    keys = frame.before + [key for ids, _ in frame.pull for key in ids]
    shift = np.zeros((len(keys), 3))
    moves = [([keys.index(i) for i in ids], vector) for ids, vector in frame.pull if any(vector)]
    for ii, vector in moves:
        shift[ii] = vector
    items = []
    for key in keys:
        part, colour, m = parts[key]
        # Keep a single EV3 in the parts tray whichever cover is illustrated.
        if settings.get("rechargeable") and part == "95646":
            part = "95646c01"
        m = m.copy()
        m[0, 3] += np.sign(m[0, 3]) * step.get("spread", 0)
        items.append((part, colour, m))
    old = len(frame.before)
    eyes = [step["eye"]]
    if settings.get("second"):
        eyes.append(settings["second"])
    holes, hidden, arrows, marks = set(), set(), [], []
    if moves:
        rows = unpack(items)
        _, arrows = pull.pull(assembly.lib, rows, moves, keys)
        joints = list(pull.joints(assembly.lib, rows))
        marks = socket_marks.marks(assembly.lib, rows, shift, joints)
        # Mark inner sockets while still exposed, just before another
        # part covers them. A future shaft identifies the exact bore.
        for shaft, body in settings.get("showSeats", []):
            if shaft in keys or body not in keys:
                raise ValueError("A seat needs a visible support and a later shaft")
            extra = rows + unpack([parts[shaft]])
            seat = keys.index(body)
            matches = [j for j in pull.joints(assembly.lib, extra)
                       if j[:2] == (len(keys), seat)]
            if len(matches) != 1:
                raise ValueError(f"Expected one socket in {body} for {shaft}")
            # Only the support is drawn. Its offset puts both marks on
            # the correct mouths even when the support is a loose unit.
            vectors = np.vstack((shift, shift[seat] + matches[0][2]))
            marks.extend(socket_marks.marks(assembly.lib, extra, vectors, matches))
        geometry = [assembly.placed(draw.coloured(p + ".dat")[0], m) + v
                    for (p, _, m), v in zip(items, shift)]
        units = set(step.get("join", []))
        new = [i for i in range(old, len(items)) if keys[i] not in units]
        pins = [i for i in range(len(items)) if i < old or keys[i] in units]
        tips = sight.tips(joints, shift, pins)
        section_spec = settings.get("section", {})
        if settings.get("sideViews"):
            # Give each side its own actions. Keep the complete chassis so an
            # apparent line of sight through the opposite wall never counts.
            sides = (-1, 1)
            if any(not m[0, 3] for _, _, m in items[old:]) or any(
                    not h.centre[0] for _, _, h in marks):
                raise ValueError("Side views need separate left and right actions")
            eyes = []
            for side in sides:
                side_new = [i for i in new if items[i][2][0, 3] * side > 0]
                side_marks = [m for m in marks if m[2].centre[0] * side > 0]
                side_tips = [t for t in tips if (t[1][0] + t[2][0]) * side > 0]
                covered = set(section_spec.get("covered", []))
                depth = {h for _, _, h in side_marks if keys[h.row] in covered}
                scene = sight.Sight(geometry, side_new,
                                    [m for m in side_marks if m[2] not in depth], tips=side_tips)
                x, y, z = step["eye"]
                # An inside view shows a loose part's mating face and its arrowhead.
                facing = -side if settings["sideViews"] == "inside" else side
                eye, _, _ = sight.plan(scene, [facing * abs(x), y, z])
                eyes.append(eye)
                missed, obscured = scene.look(eye)
                holes.update(missed | depth)
                hidden.update(new.index(side_new[i]) if i < len(side_new)
                              else len(new) + i - len(side_new) for i in obscured)
        else:
            scene = sight.Sight(geometry, new, marks, tips=tips)
            if len(eyes) == 1 and not step.get("alone"):
                eye, other, _ = sight.plan(scene, eyes[0])
                eyes = [eye] if other is None else [eye, other]
            misses = [scene.look(eye) for eye in eyes]
            holes = set.intersection(*(h for h, _ in misses))
            hidden = set.intersection(*(p for _, p in misses))
        if covered := section_spec.get("covered"):
            shown = set(section_spec["parts"])
            shaft = section_spec["axle"]
            # A socket may sit behind a beam on the same pin line. Only allow
            # a depth section for a matching shaft passing a visible opening.
            stack = {}
            for pin, body, _, _, _ in joints:
                if np.linalg.norm(shift[pin] - shift[body]) > .1:
                    stack.setdefault(pin, set()).add(body)
            if keys.index(shaft) not in stack:
                raise ValueError("Section shaft has no active connection")
            shown_stack = {keys[i] for i in stack[keys.index(shaft)]}
            if len(shown_stack & shown) < 2:
                raise ValueError("A depth section must show both layers")
            remaining = set()
            for hole in holes:
                matches = [pin for pin, bodies in stack.items() if hole.row in bodies
                           and items[pin][0] == parts[shaft][0]
                           and any(b != hole.row and b not in {h.row for h in holes} for b in bodies)]
                if (keys[hole.row] in covered and matches
                        and items[hole.row][0] in {parts[i][0] for i in shown & shown_stack}):
                    print("  depth in section", keys[hole.row], hole.centre)
                else:
                    remaining.add(hole)
            if settings.get("sideViews") or section_spec.get("hideBack"):
                marks = [m for m in marks if m[2] not in holes - remaining]
            holes = remaining
    missing = [f"{keys[h.row]} @ {h.centre}" for h in sorted(holes)]
    if hidden:
        missing += [f"part {keys[new[p]]}" if p < len(new) else f"tip {p - len(new)}"
                    for p in sorted(hidden)]
    print(step["id"], len(marks) // 2, "sockets,", len(eyes), "view(s)",
          "hidden " + str(missing) if missing else "clear", flush=True)
    moved = [(*item, delta) for item, delta in zip(items[old:], shift[old:])]
    return items[:old], moved, marks, arrows + step.get("arrows", []), eyes, missing


def trim(image, margin=14):
    box = ImageChops.difference(image, Image.new("RGB", image.size, "white")).getbbox()
    if not box:
        raise ValueError("Blank drawing")
    x, y, u, v = box
    return image.crop((max(0, x-margin), max(0, y-margin),
                       min(image.width, u+margin), min(image.height, v+margin)))


def beside(left, right):
    """Fit the detail beside the assembly without covering any parts or marks."""
    page = Image.new("RGB", (left.width + right.width + 22, max(left.height, right.height + 20)), "white")
    page.paste(left, (0, (page.height - left.height) // 2))
    x, y = left.width + 12, (page.height - right.height) // 2
    page.paste(right, (x, y))
    ImageDraw.Draw(page).rounded_rectangle((x-6, y-6, x+right.width+6, y+right.height+6),
                                           12, outline=(120, 200, 165), width=4)
    return page


def approach_frame(frame, spec, parts):
    """Show parts sliding together before the fasteners in the main view."""
    keys = [i for group, _ in spec["pull"] for i in group]
    if sorted(keys) != sorted(frame.step["fixed"]):
        raise ValueError("The approach must show each support for the fastening action once")
    arrows = []
    for group, delta in spec["pull"]:
        if any(delta):
            for i in group:
                # Slide each part towards its placement origin. Leave room
                # for the head of the arrow just short of the contact face.
                centre = parts[i][2][:3, 3]
                vector = np.asarray(delta, float)
                arrows.append([centre + vector, centre + 12 * vector / np.linalg.norm(vector)])
    step = {"id": frame.step["id"] + " approach", "eye": spec["eye"], "arrows": arrows}
    return step_plan.Frame(step, [], spec["pull"], keys)


def framed(image):
    """Distinguish the second camera from a further assembly action."""
    page = ImageOps.expand(image, border=10, fill="white")
    ImageDraw.Draw(page).rounded_rectangle((4, 4, page.width - 5, page.height - 5),
                                           12, outline=(120, 200, 165), width=4)
    return page


def stack(*images):
    """Read successive actions from top to bottom."""
    width = max(im.width for im in images)
    height = sum(im.height for im in images) + 26 * (len(images) - 1)
    page = Image.new("RGB", (width, height), "white")
    y = 0
    for im in images:
        page.paste(im, ((width - im.width) // 2, y))
        y += im.height + 26
    return page


def cables(plan, step, parts):
    result = []
    for key in step.get("routes", []):
        spec = plan["routes"][key]
        cable = vehicle_leads.lead(spec, parts, plan["brick"])
        name = vehicle_leads.register("cable-" + key, cable)
        result.append((name, spec["colour"], np.eye(4)))
    return result


def section(spec, parts):
    """Cut along a shaft at its seated position, including the hub inside a motor."""
    key = spec["axle"]
    eye = spec["eye"]
    width, height = spec.get("size", [520, 310])
    centre = parts[key][2][:3, 3]
    axis = parts[key][2][:3, 0]
    if abs(axis @ eye) > 1e-6:
        raise ValueError("A shaft section must look perpendicular to the shaft")
    scale = spec.get("scale", min(width, height) / 60)
    x, y = (draw.camera(eye) @ centre)[:2] + spec.get("offset", [0, 0])
    box = (x - width / 2 / scale, y - height / 2 / scale, scale)
    body = [(*parts[i], False) for i in spec["parts"]]
    pixels, _ = draw.raster(body, eye, width, height, box, 2)
    panel = Image.fromarray(pixels.astype(np.uint8))

    def layer(items):
        rgb, mask = draw.raster(items, eye, width, height, box, 2)
        shape = Image.fromarray(mask.astype(np.uint8) * 255)
        panel.paste(Image.fromarray(rgb.astype(np.uint8)), mask=shape.resize(panel.size, Image.LANCZOS))

    if "motor" in spec:
        name, _, placement = parts[spec["motor"]]
        hub = spec["hub"]
        child = next(m for k, m in assembly.lib.refs(name + ".dat") if k == hub + ".dat")
        layer([(hub, 4, placement @ child, True)])
    layer([(*parts[i], True) for i in [key, *spec.get("pins", [])]])
    return panel


def orientation(spec, parts):
    """Use the same seated positions and reverse only the part in question."""
    w, h = spec.get("size", [350, 350])
    pair = Image.new("RGB", (2*w, h), "white")
    for i, angle in enumerate((0, spec.get("angle", 180))):
        rotation = assembly.rotation(angle, spec["axis"], spec["pivot"])
        items = []
        for key in spec["parts"]:
            part, colour, pose = parts[key]
            if key in spec["flip"]:
                pose = rotation @ pose
            items.append((part, colour, pose, True))
        image = draw.straight(items, spec["eye"], w, h)
        pair.paste(draw.tick(image, i == 0, (5, 5)), (i*w, 0))
    return pair


def draw_step(target, plan, parts, frame, settings, scene, preview):
    old, new, marks, arrows, eyes, _ = scene
    step = frame.step
    fixed = step.get("fixedRoutes", [])  # Cables that stay as they are in this step are pale.
    old = old + cables(plan, {"routes": fixed}, parts)
    for cable in cables(plan, {"routes": [k for k in step.get("routes", []) if k not in fixed]}, parts):
        new.append((*cable, np.zeros(3)))
    if not new or (step.get("whole") and not frame.pull):
        new, old = [(*part, np.zeros(3)) for part in old] + new, []
    images = []
    for k, eye in enumerate(eyes):
        w, h = settings.get("size", [1400, 1100])
        if preview and not step.get("tags"):
            w, h = w * 2 // 3, h * 2 // 3
        pieces, lines, rings = new, arrows, marks
        if settings.get("sideViews"):
            side = (-1, 1)[k]
            pieces = [p for p in new if p[2][0, 3] * side > 0]
            lines = [a for a in arrows if a[0][0] * side > 0]
            rings = [m for m in marks if m[2].centre[0] * side > 0]
        image = draw.step(target, None, old, pieces, eye, arrows=lines, rings=rings,
                          tags=step.get("tags", []), boxparts=[], W=w, H=h,
                          focus=settings.get("focus2" if k else "focus"))
        images.append(trim(image))
    stacked = "approach" in settings and len(images) == 2
    if stacked:
        page = framed(images[1])
    else:
        page = images[0] if len(images) == 1 else beside(*images)
    if "section" in settings:
        page = beside(page, section(settings["section"], parts))
    if "orientation" in settings:
        page = beside(page, orientation(settings["orientation"], parts))
    if settings.get("rechargeable"):
        from battery_views import power_panel
        # This inset shows the loose brick. Its hinge and arrows use EV3 coordinates.
        page = beside(power_panel(target, np.eye(4)), page)
    return stack(images[0], page) if stacked else page


def save(image, png, webp, plan):
    credit = "Drawn by Brick Studio. Model inspired by Fllcasts. CC BY-SA 4.0. Parts from LDraw.org, CC BY 2.0 and 4.0."
    meta = PngImagePlugin.PngInfo()
    meta.add_text("Copyright", credit)
    meta.add_text("Source", plan.get("inspiration", plan["reader"]["name"]))
    meta.add_text("License", "https://creativecommons.org/licenses/by-sa/4.0/")
    image.save(png, pnginfo=meta)
    if webp:
        exif = Image.Exif()
        exif[0x8298] = credit
        image.save(webp, quality=90, exif=exif)


def data(plan, rows):
    reader = step_plan.reader(plan, rows)
    steps = []
    for n, item in enumerate(reader["steps"], 1):
        counts = {k: int(q) for k, q in (x.split(":") for x in item["parts"].split())}
        for key in counts:
            if not (ROOT / "studio/guides/own/parts" / (key + ".webp")).is_file():
                raise ValueError(f"Missing tray picture for {key}")
        steps.append({"text": item["text"], "parts": counts, "pictures": [f"steps/{n:02}.png"]})
    return {"guide/model.json": reader, "cad/reader.json": {"kit": reader["kit"], "steps": steps},
            "cad/start.json": plan["start"]}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("robot")
    cli.add_argument("--output", type=Path)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--images", action="store_true")
    cli.add_argument("--visibility", action="store_true")
    cli.add_argument("--preview", action="store_true")
    selection = cli.add_mutually_exclusive_group()
    selection.add_argument("--only")
    selection.add_argument("--cover", action="store_true", help="Render just the front and back views")
    args = cli.parse_args()
    robot = ROOT / "robots" / args.robot
    folder = (ROOT / json.loads((robot / "robot.json").read_text())["model"]).parent
    plan, rows, frames = step_plan.load(folder)
    parts = {i: placement(line) for i, line in rows.items()}
    # All views of an equipped brick use the same cover as the first step.
    if plan.get("drawing", {}).get("brick", {}).get("rechargeable"):
        i = plan["brick"]
        parts[i] = ("95646c01", *parts[i][1:])
    numbers = {f.step["id"]: n for n, f in enumerate(frames, 1)}
    selected = select_steps(args.only, len(frames), numbers) if args.only else numbers.values()
    out = args.output or ROOT / "build" / "vehicles" / args.robot
    for name, obj in data(plan, rows).items():
        if name == "guide/model.json":
            from battery_chapter import append_service
            obj = append_service(obj, robot, None if args.only else out / "guide", check=args.check)
        if args.check:
            kind, file = name.split("/")
            actual = (folder if kind == "cad" else robot / "guide") / file
            if json.loads(actual.read_text(encoding="utf8")) != obj:
                raise ValueError(f"Stale {actual}")
        else:
            path = out / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    print(len(frames), "steps,", len(parts), "parts", flush=True)
    if args.cover:
        selected = ()
    images = args.cover or args.images or args.preview or (args.only and not args.visibility)
    if not (images or args.visibility):
        return
    if images:
        (out / "cad/steps").mkdir(parents=True, exist_ok=True)
        (out / "guide").mkdir(parents=True, exist_ok=True)
    problems = []
    for n in selected:
        frame = frames[n-1]
        key = frame.step["id"]
        settings = plan.get("drawing", {}).get(key, {})
        if approach := settings.get("approach"):
            first = approach_frame(frame, approach, parts)
            initial = view(first, parts, approach)
            if initial[-1]:
                problems.append(first.step["id"])
        scene = view(frame, parts, settings)
        if scene[-1]:
            problems.append(key)
        if images:
            png = out / f"cad/steps/{n:02}.png"
            image = draw_step(png, plan, parts, frame, settings, scene, args.preview)
            if approach:
                image = stack(draw_step(png, plan, parts, first, approach, initial, args.preview), image)
            if frame.step.get("routes"):
                from connectors import append_wiring
                taken = {k for previous in plan["steps"][:n-1] for k in previous.get("routes", [])}
                fresh = [k for k in frame.step["routes"] if k not in taken]
                image = append_wiring(image, plan, parts, fresh)
            save(image, png, out / f"guide/{n}.webp", plan)
    if images and not args.only:
        cover = plan["cover"]
        items = [parts[i] for i in cover["refs"]] + cables(plan, cover, parts)
        x, y, z = cover["eye"]
        for label, eye in [("front", cover["eye"]), ("back", cover.get("back", [-x, .84, -z]))]:
            image = draw.straight([(*part, True) for part in items], eye, 1430, 1140)
            save(trim(image), out / f"cad/{label}.png", out / "guide/cover.webp" if label == "front" else None, plan)
    if problems:
        raise SystemExit("Unresolved visibility in " + ", ".join(problems))


if __name__ == "__main__":
    main()
