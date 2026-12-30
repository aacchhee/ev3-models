"""Rebuild all TRACK3R variants from the same placements and stable step IDs."""
import argparse
from functools import cache
import json
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[3])]
import step_plan
import buildsteps as b
import book
import lesson
from connections import placed

b.WHOLE["95646c01"] = "95646"  # Count the EV3 brick under its own number with either battery.


class TrackLibrary(lesson.LessonLibrary):
    """Include integral pins on the cross block and both magazine axles."""

    @cache
    def holes(self, part):
        holes = super().holes(part)
        # 42610 has a 16 LDU bore with a 2 LDU counterbore on each face.
        if part == "42610.dat":
            return [(a * 1.25, b * 1.25) for a, b in holes]
        return holes

    @cache
    def pin_axes(self, part):
        if part == "48989.dat":
            return [placed(np.array([[0, 0, 0], [0, -20, 0]]), pose)
                    for name, pose in self.refs(part) if name == "connect.dat"]
        if part == "53550.dat":
            # The magazine halves share a hinge. The second tilts back 22.5 degrees.
            return [np.array([[0, 30, 0], [0, 50, 0]]),
                    np.outer([30, 50], [0, -.924, .383])]
        return super().pin_axes(part)


def tray(step, parts):
    rows = [parts[i-1] for i in step["refs"]]
    belt = [p for p in rows if p[0].startswith("53992k")]
    if belt:
        if len(rows) != 36 or [p[0] for p in belt].count("53992k01") != 24 or [p[0] for p in belt].count("53992k02") != 12:
            raise ValueError("Each tread is one moulded loop drawn in 36 sections")
        return "53992-256:1"
    return b.tray(rows, step.get("cables", {}))


def service_steps(steps):
    """Show the same single lift in reverse without adding a second EV3."""
    removal = next(step for step in steps if step["id"] == "battery-lift")
    # All fitted plugs move in the snapshot. The shared service plates show the base.
    shown = set(removal["draw"])
    lift = [[[i for i in ids if i in shown], shift, seats] for ids, shift, seats in removal["off"]]
    # Start removal arrows down inside the rails. Their tips then clear the lid.
    off = [[ids, shift, [[x, -16, z] for x, _, z in seats]] for ids, shift, seats in lift]
    return [{**s, "off": off} if s["id"] == "battery-lift"
            else {**s, "back": lift} if s["id"] == "battery-return" else s for s in steps]


def service_rows(pose, step, parts):
    """Use the stock AA lid in the maintenance pictures. It isn't a second tray."""
    if step["id"] == "battery-open":
        # Split the 95646 shortcut at its lid joint and show the lid 40 mm open.
        _, colour, at, rotation = parts[27]
        lid = np.add(at, np.reshape(rotation, (3, 3)) @ [0, 190, 0]).tolist()
        pose[1:] = [[["99141c01", colour, at, rotation], ["99143", 71, lid, rotation]], 0, []]
    else:
        for row in pose[1]:
            if row[0] == "95646c01":
                row[0] = "95646"


def captions(step, selected, own):
    """The words of one guide. The plan keeps those of a single build under captions."""
    # Numbers in the individual guides differ from the shared plate numbers.
    at = {s["id"]: n for n, s in enumerate(selected, 1)}
    if step["id"] in own:
        return [[line.replace("222", str(at.get("ball-check"))) for line in text] for text in own[step["id"]]]
    if step["id"] != "battery-return":
        return step["text"]
    check = at["tool-check"] if "tool-check" in at else at["base-check"]
    rows = [[line.replace("261", str(at["battery-lift"]))
                 .replace("260", str(at["battery-stop"])).replace("79", str(check))
             for line in text] for text in step["text"]]
    if "colour-route" in at:
        extra = at["colour-route"]
        labels = [f"Compare the cables with step {check} for Mission 1 or {extra} for Mission 5.",
                  f"Sammenlign kablene med trinn {check} for oppdrag 1 eller {extra} for oppdrag 5.",
                  f"Сверьте кабели с шагом {check} для миссии 1 или {extra} для миссии 5.",
                  f"Vergleiche die Kabel bei Mission 1 mit Schritt {check}, bei Mission 5 mit Schritt {extra}."]
        for row, label in zip(rows, labels, strict=True):
            row[-1] = label
    return rows


def views(plan, step):
    """Say from where the robot is seen, also when the drawing looks up at its underside."""
    hints = b.side(plan["front"], step, step["eye"])
    second = [b.other(plan["front"], step["eye"], step["second"])] if "second" in step else []
    if "only" not in step and not step.get("flip") and step["eye"][1] > .3:
        hints = [{"fromFront": "belowFront", "fromBehind": "belowBehind"}.get(h, h) for h in hints]
        if second:
            second = ["secondBelow" if step["second"][1] > .2 else "secondAbove"]
    return hints, second


def project(folder=HERE):
    plan = book.load(folder / "plan.json")
    steps = plan["steps"]
    numbers = {s["id"]: n for n, s in enumerate(steps, 1)}
    variants, parts, jobs = {}, {}, {}
    for key in plan["choices"]:
        choice, lines, frames = step_plan.load(folder, key)
        selected = choice["steps"]
        parts.update({i-1: b.piece(line) for i, line in lines.items()})
        variants[key] = choice, lines, frames
        for i, _, *pose in b.pictures(service_steps(selected), parts, "track3r"):
            name = selected[i-1]["id"]
            n = numbers[name]
            if selected[i-1].get("optional"):
                service_rows(pose, selected[i-1], parts)
            # A plug can be seated while its sensor is still a loose module.
            # Show that module beside the robot at the next step's pull distance.
            for refs, delta in choice.get("held", {}).get(name, []):
                if i >= len(selected) or refs != selected[i].get("join"):
                    raise ValueError(f"Expected loose module after {name}")
                for ref in refs:
                    part, colour, at, turn = parts[ref-1]
                    pose[1].insert(pose[2], [part, colour, np.add(at, delta).tolist(), turn])
                    pose[2] += 1
            if name == "claw-start":
                end = claw_pose(parts, 10)
                for index, row in parts.items():
                    if row is not end[index]:
                        pose[1][pose[1].index(row)] = end[index]
            job = (n, f"track3r-step-{n:02}.png", *pose)
            if jobs.setdefault(n, job) != job:
                raise ValueError(f"Inconsistent shared view {n}")
    return plan, variants, parts, dict(sorted(jobs.items()))


def texts(plan, variants, parts, jobs, output, check):
    steps = plan["steps"]
    numbers = {s["id"]: n for n, s in enumerate(steps, 1)}
    metadata = plan["reader"]
    lengths = book.load(book.GUIDES / "lengths.json")
    public, md = [], ["# TRACK3R · Home 31313", "",
                      "[LEGO](" + metadata["manual"] + ") · [CC BY-SA 4.0](" + metadata["license"]
                      + ") · [LDraw](../../../../../ldraw/AUTHORS.md) · [Credits](CREDITS.md)", "",
                      *metadata["credit"], "",
                      "Choose one build below. Follow its links in order. Pale parts are already fitted. "
                      "Green arrows show where to press. Turn off the EV3 before fitting a tool.", "",
                      "Velg én modell nedenfor og følg lenkene i rekkefølge. Lyse deler sitter allerede på. "
                      "De grønne pilene viser hvor du skal trykke. Slå av EV3 før du monterer et verktøy.", "",
                      "Выберите один вариант и переходите по ссылкам по порядку. Светлые детали уже установлены. "
                      "Зелёные стрелки показывают направление сборки. Перед установкой насадки выключите EV3.", "",
                      "Wähle ein Modell und folge seinen Links der Reihe nach. Helle Teile sind bereits eingebaut. "
                      "Grüne Pfeile zeigen die Montagerichtung. Schalte den EV3 vor der Werkzeugmontage aus.", ""]
    prefix = "../../../../../studio/guides/lessons/cad-tracked"
    q = lambda t: json.dumps(t, ensure_ascii=False)
    for key, (choice, lines, frames) in variants.items():
        variant = "track3r" + ("" if key == "base" else "-" + key)
        public += [variant + ":", "  credit: " + q(metadata["credit"]),
                   "  extra: " + q(metadata["extra"]),
                   "  license: " + metadata["license"], f"  cover: track3r-{key}-cover", "  chapters:"]
        order, reader, headings = [], [], []
        for frame in frames:
            step = frame.step
            name = step["id"]
            n = numbers[name]
            plate = Path(jobs[n][1]).stem
            got = tray(step, parts)
            if order:
                order.append("0 STEP")
            order.append(f"0 // {n} {name}")
            for ref in step["refs"]:
                order += [f"0 !BRICKSTUDIO ID {ref}", lines[ref]]
            text = captions(step, choice["steps"], plan["captions"][key])
            reader.append({"id": name, "text": text,
                           **({"optional": step["optional"]} if "optional" in step else {}),
                           "parts": {k: int(v) for k, v in (t.split(":") for t in got.split())},
                           "pictures": [f"steps/{plate}.png"]})
            if "chapter" in step:
                headings.append(f"[{n} · {step['chapter'][0]}](#{name})")
                public += ["    - title: " + q(step["chapter"]), "      steps:"]
            hints, second = views(plan, step)
            # The cables stay connected during the lift, including those in full colour.
            if step.get("off") and name != "battery-lift":
                hints.insert(0, "takeOff")
            if "only" in step:
                hints.insert(0, "moduleView")
            hints += second
            public.append(f"        - plate: {plate}")
            if "page" in step:
                public.append(f"          page: {step['page']}")
            if "optional" in step:
                public.append(f"          optional: {step['optional']}")
            if got:
                public.append("          tray: " + got)
            public += ["          hint: " + q(" ".join(hints)),
                       "          text: " + q(["\n".join(t) for t in text])]
        md += [f"### {variant}", "", f"![{variant}]({prefix}/track3r-{key}-cover.png)", "",
               " → ".join(headings), ""]
        if output and not check:
            (output / f"order-{key}.ldr").write_text("\n".join(order)+"\n", encoding="utf8")
            (output / f"reader-{key}.json").write_text(q({"extra": metadata["extra"], "steps": reader}), encoding="utf8")
    for n, step in enumerate(steps, 1):
        if "chapter" in step:
            md.extend([f'<a id="{step["id"]}"></a>', "", "## " + " · ".join(step["chapter"]), ""])
        link = f" · LEGO p. {step['page']}" if "page" in step else ""
        md.extend([f"### {n}{link}", ""])
        md.extend(book.box(tray(step, parts), lengths))
        md += [f"![{n}]({prefix}/{jobs[n][1]})", ""]
        for lang, text in zip(b.LANGS, step["text"], strict=True):
            md += [f"**{lang}**", "", *(f"{i}. {t}" for i, t in enumerate(text, 1)), ""]
    for path, data in ((HERE / "BUILD.md", md), (book.GUIDES / "lessons/track3r.yml", public)):
        content = "\n".join(data).strip()+"\n"
        target = output / path.name if output else path
        if check:
            if path.read_text(encoding="utf8") != content:
                raise SystemExit(f"Stale {path}")
        else:
            target.write_text(content, encoding="utf8", newline="\n")


def select(only, steps):
    if only is None:
        return set(range(len(steps)+1))
    names = {step["id"]: n for n, step in enumerate(steps, 1)}
    names["cover"] = 0
    wanted = set()
    for token in only.split(","):
        if token in names:
            wanted.add(names[token])
        elif re.fullmatch(r"\d+(-\d+)?", token):
            start, end = int(token.split("-")[0]), int(token.split("-")[-1])
            if not 1 <= start <= end <= len(steps):
                raise ValueError(token)
            wanted.update(range(start, end+1))
        else:
            raise ValueError(token)
    return wanted


def claw_pose(parts, degrees):
    """Solve both jaws for a motor rotation from the illustrated open position."""
    result = dict(parts)

    def point(ref):
        return np.asarray(parts[ref-1][2])

    def rotate(refs, pivot, angle, target=None):
        c, s = np.cos(angle), np.sin(angle)
        turn = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        for ref in refs:
            name, colour, _, axes = parts[ref-1]
            at = (pivot if target is None else target) + turn @ (point(ref) - pivot)
            result[ref-1] = [name, colour, at.tolist(), (turn @ np.reshape(axes, (3, 3))).ravel().tolist()]

    def angle(v):
        return np.arctan2(v[2], v[1])

    rotate(range(433, 444), point(435), np.deg2rad(degrees))
    for i, side in enumerate((-1, 1)):
        first = 411 + 10*i
        pivot = point(431+i).copy()
        pin = point(first+4)
        pivot[0] = pin[0]
        crank = np.array(result[436+i-1][2])
        # Intersection of the 1-stud follower and the 2-stud link.
        arm = crank - pivot
        length = np.linalg.norm(arm)
        u = arm / length
        d = (length**2 + 20**2 - 40**2) / (2*length)
        end = pivot + d*u + side*np.sqrt(20**2 - d**2)*np.cross([1, 0, 0], u)
        rotate(range(first, first+10), pivot, angle(end-pivot) - angle(pin-pivot))
        old = point(436+i)
        rotate([446+i], old, angle(end-crank) - angle(pin-old), crank)
    return result


def hammer_arc(file, source, parts, tmp):
    """Side elevation with the parked arm in colour and its endpoint in grey."""
    from PIL import Image, ImageDraw

    moving = [*range(500, 525), *range(539, 550)]
    hub = np.array(parts[505-1][2])
    rim = np.array(parts[549-1][2])
    t = np.deg2rad(-175)
    c, s = np.cos(t), np.sin(t)
    turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    past = []
    for ref in moving:
        name, colour, point, axes = parts[ref-1]
        at = hub + turn @ (np.array(point) - hub)
        past.append([name, colour, at.tolist(), (turn @ np.reshape(axes, (3, 3))).ravel().tolist()])
    parked = [parts[k-1] for k in (149, *range(525, 539), *moving)]
    drawing = Path(tmp) / '258.png'
    tags = dict(hub=hub.tolist(), rim=rim.tolist())
    info, = b.render([[str(drawing), [0, 0, -1], past + parked, len(past),
                       True, [], False, [], None, 1100, tags]], source)
    base = Image.fromarray(b.read(drawing)[0])
    # Rotate around the very same axle in the orthogonal side projection.
    x, y = info['labels']['hub']
    dx, dy = np.subtract(info['labels']['rim'], [x, y])
    pad = round(np.hypot(dx, dy) - y + 42)
    margin = max(25, round(np.hypot(dx, dy) - x + 40))
    panel = Image.new('RGB', (base.width+margin+14, base.height+pad+12), 'white')
    panel.paste(base, (margin, pad))
    x += margin
    pen = ImageDraw.Draw(panel)
    angles = np.deg2rad(np.linspace(-15, -160, 151))
    arc = np.column_stack((x+dx*np.cos(angles)-dy*np.sin(angles),
                           y+pad+dx*np.sin(angles)+dy*np.cos(angles)))
    for width, colour in ((16, 'white'), (10, '#008657')):
        pen.line([tuple(v) for v in arc], fill=colour, width=width)
    for end, prev in ((0, 1), (-1, -2)):
        tip = arc[end]
        f = tip-arc[prev]
        f /= np.linalg.norm(f)
        n = np.array([-f[1], f[0]])
        pen.polygon([tuple(tip+15*f), tuple(tip-24*f+17*n), tuple(tip-24*f-17*n)], '#008657')
    b.beside(file, [b.framed(np.asarray(panel))])


def beacon_face(source, tmp):
    """Channel slider and grey beacon button on the hand-held remote."""
    from PIL import Image, ImageDraw

    file = Path(tmp) / '178.png'
    labels = dict(button=[0, -9, -40], slider=[0, -12, 26])
    info, = b.render([[str(file), [0, -1, .001], [['72156', 15]], 0, True, [],
                       False, [], None, 620, labels]], source)
    face = Image.fromarray(b.read(file)[0])
    pen = ImageDraw.Draw(face)
    x, y = info['labels']['button']
    pen.ellipse((x-45, y-45, x+45, y+45), outline='#008657', width=8)
    x, y = info['labels']['slider']
    pen.rounded_rectangle((x-43, y-65, x+43, y+65), radius=12, outline='#008657', width=8)
    return b.framed(np.asarray(face))


def claw_start(file, source, parts, temp, beacon=False):
    """Head-on index for the claw. Project the hub and diametrically opposite pegs."""
    from PIL import Image, ImageDraw

    rows = [parts[i-1] for i in range(433, 444)]
    eye = [-1, 0, 0]
    gear = Path(temp) / "177.png"
    b.render([[str(gear), eye, rows, 0, False, [], False, [], None, 620]], source)
    image = Image.fromarray(b.read(gear)[0])
    # All features appear in opposite pairs. The wheel centre is at mid-frame.
    cx, cy = image.width / 2, image.height / 2
    delta = np.subtract(parts[439-1][2], parts[435-1][2])
    slope = delta[2] / delta[1]
    pen = ImageDraw.Draw(image)
    for width, colour in ((7, "white"), (4, "#30415a")):
        for y in range(0, image.height, 22):
            pen.line((cx, y, cx, y + 11), fill=colour, width=width)
    for width, colour in ((7, "white"), (4, "#00814e")):
        pen.line((cx - slope*cy, image.height, cx + slope*cy, 0), fill=colour, width=width)
    panels = [b.framed(np.asarray(image))]
    if beacon:
        panels.append(beacon_face(source, temp))
    b.beside(file, panels)


def plug_views(folder, source, parts, steps, jobs):
    """Expose the keyed plug and its host without the surrounding tool carrier."""
    from tempfile import TemporaryDirectory
    hosts = {243: 28, 244: 149, 613: 28}
    with TemporaryDirectory() as tmp:
        for n, file, *_ in jobs:
            step = steps[n-1]
            if step["id"] == "hammer-park":
                hammer_arc(folder/file, source, parts, tmp)
            if step["id"] == "claw-start":
                claw_start(folder/file, source, claw_pose(parts, 10), tmp, beacon=True)
            elif step["id"] == "claw-check":
                claw_start(folder/file, source, parts, tmp)
            if step["id"] not in {"lead-a", "colour-port"}:
                continue
            views = []
            for (ref,), shift, (end,) in step["slide"]:
                host = parts[hosts[ref]-1]
                name, colour, at, turn = parts[ref-1]
                start = np.add(at, shift)
                plug = [name, colour, start.tolist(), turn]
                eye = [.56 if shift[0] > 0 else -.56, -.67, 1]
                reach = 37 * np.concatenate([np.eye(3), -np.eye(3)])
                crop = (np.array([start, end])[:, None, :] + reach).reshape(-1, 3)
                cable = step["routes"][-1]
                rows = lesson.routed([host, plug], [cable])
                views.append([str(Path(tmp)/f"{ref}.png"), eye, rows, 1, True,
                              [[start.tolist(), end]], False, [], crop.tolist(), 650])
            b.render(views, source)
            b.beside(folder/file, [b.framed(b.read(Path(v[0]))[0]) for v in views])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, help="Write to a scratch folder")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--draw", type=Path, help="Folder containing ldraw-library.zip")
    cli.add_argument("--visibility", action="store_true")
    cli.add_argument("--only", help="Comma-separated step IDs, numbers, ranges or cover")
    args = cli.parse_args()
    plan, variants, parts, jobs = project()
    if args.output:
        args.output.mkdir(exist_ok=True, parents=True)
    if not args.only:
        texts(plan, variants, parts, jobs, args.output, args.check)
    if not args.draw:
        return
    import prepare
    steps = service_steps(plan["steps"])
    wanted = select(args.only, steps)
    library = TrackLibrary(args.draw / "ldraw-library.zip")
    jobs = [b.pulled(library, j, steps[n-1]) for n, j in jobs.items() if n in wanted]
    # The lid is shown beside the loose brick, with both parts in full colour.
    jobs = [(*job[:4], 0, *job[5:]) if steps[job[0]-1]["id"] == "battery-open" else job
            for job in jobs]
    if args.visibility:
        return lesson.visibility(library, jobs, steps)
    if args.check:
        return
    folder = args.output / "steps" if args.output else book.GUIDES / "lessons/cad-tracked"
    folder.mkdir(parents=True, exist_ok=True)
    prepare.BUILD = args.draw.resolve()
    prepare.geometry({p[0] for p in parts.values()} | {"95646"}, prefix="track3r-")
    source = prepare.BUILD / "track3r-cad.json"
    lesson.add_routes(source, plan["routes"], plan.get("routeEnds"), {i+1: p for i, p in parts.items()}, plan["flat"])
    if 0 in wanted:
        covers = []
        for key, (choice, _, _) in variants.items():
            cover = choice["cover"]
            full = lesson.routed([parts[i-1] for i in cover["refs"]], cover["routes"])
            covers.append([str(folder/f"track3r-{key}-cover.png"), cover["eye"], full,
                           0, False, [], False, [], None, 720])
        b.render(covers, source)
    if jobs:
        b.draw(jobs, steps, parts, {}, {}, library, folder, source, plan["routes"])
        plug_views(folder, source, parts, steps, jobs)
        from launcher_detail import add_views
        add_views(folder, source, parts, steps, jobs)
        from service_detail import add_service_views
        add_service_views(folder, source, parts, steps, jobs)


if __name__ == "__main__":
    main()
