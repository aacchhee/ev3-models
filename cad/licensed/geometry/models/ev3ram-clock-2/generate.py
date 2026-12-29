"""Build the numbered guide and check the plan with the shared lesson tools."""
from argparse import ArgumentParser
import json
import subprocess
from pathlib import Path
import sys

from functools import cache
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / "cad/lessons/geometry/models"), str(ROOT / "cad")]
import buildsteps as b
import lesson
import prepare
import ribbon
import step_plan
import cutaway
cutaway.COLOURS.setdefault(7, (162, 166, 175))
import box


class ModelLibrary(lesson.LessonLibrary):
    @cache
    def holes(self, part):
        holes = super().holes(part)
        if part == "3648b.dat":
            return [(np.array([0., 0, -10]), np.array([0., 0, 10]))]
        return holes

    @cache
    def pin_axes(self, part):
        # Each end of the cross block carries two short moulded pins.
        if part == "48989.dat":
            return [np.array([[0., y, z], [0., y, 3*z]])
                    for y in (-20, 20) for z in (-10, 10)]
        return super().pin_axes(part)


def sight(rows, library):
    """Tell which points can be seen from a camera past all the parts of a drawing."""
    from open3d.core import Tensor
    from cutaway import scene
    solids = scene(np.concatenate([library.triangles(name+".dat") @ np.reshape(turn, (3, 3)).T + at
                                   for name, _, at, turn in rows]))

    def seen(points, eye):
        eye = np.array(eye, float) / np.linalg.norm(eye)
        rays = np.column_stack([points + .05*eye, np.broadcast_to(eye, np.shape(points))])
        return ~np.isfinite(solids.cast_rays(Tensor(rays.astype(np.float32)))["t_hit"].numpy())
    return seen


def head_seen(seen, eye, tip, along, head):
    """The share of an arrowhead that no part hides, on its middle line and at both corners of its base."""
    side = np.cross(along, eye)
    side *= .4*head / np.linalg.norm(side)
    middle = [tip - k*along for k in np.linspace(.05, 1, 8)*head]
    return seen(np.array([*middle, tip - head*along - side, tip - head*along + side]), eye).mean()


def pulled(library, job, step, tries=4):
    """Pull the parts of a step apart like the lessons. End an arrow in the open gap where a part would hide its head."""
    result = b.pulled(library, job, step)
    n, file, eye, rows, before, new, arrows, more = result
    if not more or not arrows or step.get("arrows") or step.get("off"):
        return result
    from sight import look
    second = step.get("second")
    found = look(library, *more, arrows, [eye, second], search=False)
    # Without a ring in the picture the renderer draws the arrows over the parts in place.
    views = [(sight(rows if rings else rows[before:], library), view)
             for view, rings in ((eye, found["rings"]), (second, found["rings2"])) if view]
    seen, further, ends = views[0][0], 0, []
    # The renderer draws arrows for the size of the picture, up to 2.5 units thick with a head seven times as long.
    head = min(17.5, .0277*max(b.span(b.box(library, rows), eye)))
    for start, end in np.array(arrows, float):
        length = np.linalg.norm(end-start)
        along = (end-start) / length
        ends.append(end)
        if max(head_seen(free, view, end, along, head) for free, view in views) > .55:
            continue
        def open_gap(seen):
            return next((k for k in range(1, 150) if head_seen(seen, eye, end - k*along, along, head) == 1), None)
        back = open_gap(seen)
        if back is None or back > length:
            # Even the gap is hidden. Pull so far that the arrow comes out behind the parts in place.
            back = open_gap(sight(rows[:before], library)) if before else None
            if back is None or not tries:
                print(f"step {n}: no room for an arrowhead")
            else:
                further = max(further, 15, np.ceil(back + 3.5*head - length))
            continue
        tip = end - back*along
        ends[-1] = tip - .15*head*along
        line = seen(np.array([ends[-1] - k*along for k in range(1, 60)]), eye)
        shown = min(np.argmin(np.append(line, False)), (ends[-1]-start) @ along)
        further = max(further, np.ceil(3.5*head - shown))
    if further > 0 and tries and not step.get("slide"):
        apart = {}
        for ref, shift in zip(new, more[1][before:], strict=True):
            if np.any(np.abs(shift) > .1):
                apart.setdefault(tuple(shift), []).append(ref)
        wider = [[refs, (np.array(way) * (1 + further/np.linalg.norm(way))).tolist()] for way, refs in apart.items()]
        again = pulled(library, job, {**step, "pull": wider}, tries-1)
        if len(again[6]) == len(arrows):
            return again
    arrows = [[start, end if np.allclose(end, tip) else tip.tolist()]
              for (start, end), tip in zip(arrows, ends, strict=True)]
    return n, file, eye, rows, before, new, arrows, more


def service_picture(library, src, file, rows, eye, cables, opening):
    """Draw the battery lid with its two tabs in front of the EV3 as it stands in the clock."""
    brick = next(row for row in rows if row[0] == "95646")
    _, _, seat, turn = brick
    turned = np.reshape(turn, (3, 3))
    place = lambda point: (turned @ point + seat).tolist()
    body = ["99141c01", 15, seat, turn]
    lid = ["99143", 71, place([0, 168, 0]), turn]
    arrows = [[place([90, 106, z]), place([90, 161, z])] for z in (-90, 90)]
    if not opening:
        arrows = [[b, a] for a, b in arrows]
    before = lesson.routed([row for row in rows if row is not brick] + [body], cables)
    focus = b.box(library, [body, lid])
    focus = [*focus.tolist(), *(focus - [0, 0, 130]).tolist()]  # Leaves a free corner for the whole clock.
    small = file.with_name(file.stem+"-whole.png")
    found = b.render([[str(file), eye, [*before, lid], len(before), True, arrows, False, [], focus, 1200],
                      [str(small), eye, [*before, lid], len(before), True, [], False, [], None, 300]], src)
    b.corner(file, b.read(small)[0], found[0]["grid"])
    small.unlink()


def credited_render(tasks, source):
    """Use the lesson renderer with this designer's own attribution."""
    metadata = json.loads((HERE / "plan.json").read_bytes())["reader"]
    credits = {
        "Copyright": "Original design by EV3 Robots and More. Redrawn by Brick Studio.",
        "License": metadata["license"],
        "Source": metadata["source"],
        "Description": "Guide redesign and drawings by Andrey Chesnokov. LDraw.org CC BY 2.0 and 4.0.",
    }
    script = r"""
    process.env.EV3_CAD_SOURCE = process.argv[1]
    const {render} = require(process.argv[2])
    const credits = () => Object.entries(JSON.parse(process.argv[3])).map(
        ([k,v]) => Buffer.from(k+'\0'+v, 'latin1'))
    for (const [file,eye,rows,before,fresh,arrows,down,rings,focus,size,tags,over]
         of JSON.parse(require('fs').readFileSync(0,'utf8'))) {
        const s = render(rows, eye, size, file, 2, [0,down?1:-1,0], before,
            {outline:fresh?'all':false,seams:true,arrows,rings,focus,tags,credits,...(over?{over}:{})})
        console.log(JSON.stringify({parts:[...s],heads:s.heads,grid:s.grid,size:s.size,labels:s.labels}))
    }
    """
    cmd = ["node", "-e", script, str(source), str(ROOT / "cad/lessons/renderer.cjs"), json.dumps(credits)]
    out = subprocess.run(cmd, input=json.dumps(tasks), text=True, check=True, capture_output=True)
    return [json.loads(line) for line in out.stdout.splitlines()]


def main():
    b.render = credited_render
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--package", action="store_true", help="Use already rendered PNGs from build")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--render", action="store_true")
    cli.add_argument("--look", action="store_true")
    cli.add_argument("--visibility", action="store_true")
    cli.add_argument("--only", help="Comma-separated step IDs or numbers, or cover")
    cli.add_argument("--output", type=Path, default=ROOT / "build" / HERE.name)
    a = cli.parse_args()
    out = a.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    plan, lines, frames = step_plan.load(HERE)
    parts = {n-1: b.piece(row) for n, row in lines.items()}
    steps = plan["steps"]
    library = ModelLibrary(ROOT / "ldraw/used-parts.zip")
    selections = set(a.only.split(",")) if a.only else None
    jobs = [j for j in b.pictures(steps, parts, HERE.name)
            if not selections or str(j[0]) in selections or steps[j[0]-1]["id"] in selections]
    print(len(frames), "steps,", len(parts), "placements", flush=True)
    if a.look:
        b.look(ROOT / "ldraw/used-parts.zip", jobs, steps, {}, out)
        return
    if a.visibility:
        jobs = [pulled(library, j, steps[j[0]-1]) for j in jobs]
        return lesson.visibility(library, jobs, steps)
    if a.check or a.render or a.package:
        data = dict(plan["reader"], steps=[])
        order = []
        for n, s in enumerate(steps, 1):
            tray = b.tray([parts[k-1] for k in s["refs"]], s.get("cables", {}))
            data["steps"].append(dict(text=["\n".join(t) for t in s["text"]], parts=tray))
            if box.views(s):
                data["steps"][-1]["detail"] = box.views(s)
            if s.get("optional"):
                data["steps"][-1]["optional"] = s["optional"]
            if n > 1:
                order.append("0 STEP")
            order.append(f"0 // {n} {s['id']}")
            for k in s["refs"]:
                order.extend([f"0 !BRICKSTUDIO ID {k}", lines[k]])
        if not a.check:
            (out / "order.ldr").write_text("\n".join(order)+"\n")
        file = out / "model.json"
        if a.check:
            if json.loads(file.read_bytes()) != data:
                raise ValueError("Rebuild the guide data")
            details = [f"{n}-d{j if j > 1 else ''}" for n, step in enumerate(steps, 1)
                       for j in range(1, box.views(step)+1)]
            for key in ["cover", *range(1, len(steps)+1), *details]:
                with Image.open(out / f"{key}.webp") as image:
                    if "LDraw.org" not in image.getexif().get(0x8298, ""):
                        raise ValueError(f"Missing attribution on {key}")
                    image.verify()
            print("Guide, images and credits agree")
            return
        file.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    if a.package:
        scratch = ROOT / "build" / HERE.name
        if not selections or "cover" in selections:
            box.page(scratch / "cover.png", "cover", {}, data, out / "cover.webp")
        for n, filename, *_ in jobs:
            box.page(scratch / filename, n, steps[n-1], data, out / f"{n}.webp")
        return
    if not a.render:
        return
    prepare.BUILD = ROOT / "build/lib"
    prepare.BUILD.mkdir(parents=True, exist_ok=True)
    prepare.geometry({row[0] for row in parts.values()} | {"99141c01", "99143"}, prefix=HERE.name+"-")
    src = prepare.BUILD / f"{HERE.name}-cad.json"
    routes = plan.get("routes", {})
    if routes:
        buf = json.loads(src.read_bytes())
        for key, route in routes.items():
            _, rings, _ = lesson.lead(route, {n+1: p for n,p in parts.items()})
            buf[f"cord-{key}.dat"] = [line.replace("4 16 ", f"4 {route['colour']} ", 1)
                                      for line in ribbon.quads(rings)]
        src.write_text(json.dumps(buf, separators=(",", ":")))
    def webp(img, key):
        box.page(img, key, {} if key == "cover" else steps[key-1], data, out / f"{key}.webp")
    if not selections or "cover" in selections:
        cover = plan["cover"]
        image = out / "cover.png"
        rows = lesson.routed([parts[k-1] for k in cover["refs"]], cover.get("routes", []))
        b.render([[str(image), cover["eye"], rows, 0, False, [], False, [], None, 1200]], src)
        webp(image, "cover")
    for j in range(0, len(jobs), 8):
        batch = [pulled(library, item, steps[item[0]-1]) for item in jobs[j:j+8]]
        b.draw(batch, steps, parts, {}, {}, library, out, src, routes)
        for n, filename, _, rows, *_ in batch:
            if steps[n-1]["id"] in {"lid", "close-lid"}:
                service_picture(library, src, out / filename, rows, steps[n-1]["eye"], steps[n-1]["routes"], steps[n-1]["id"] == "lid")
            webp(out / filename, n)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(exc.stderr, file=sys.stderr)
        raise
