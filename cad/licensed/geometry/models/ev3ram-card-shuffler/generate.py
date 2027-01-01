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
        if part == "3648b.dat" and not holes:
            return [(np.array([0., 0, -10]), np.array([0., 0, 10]))]
        return holes


def service_picture(src, file, opening):
    """Draw the two release tabs from the battery side of the EV3."""
    body = ["99141c01", 15, [0, 0, 0]]
    cover = ["99143", 71, [0, 168, 0]]
    arrows = [[[90, 106, z], [90, 161, z]] for z in (-90, 90)]
    if not opening:
        arrows = [[b, a] for a, b in arrows]
    b.render([[str(file), [1, 1.6, .7], [body, cover], 1, True,
               arrows, True, [], None, 1200]], src)


_compare = b.compare


def comparison(right, wrong):
    """Keep the two alternatives side by side in a single reader detail."""
    a, b_side = _compare(right, wrong)
    height = max(len(a), len(b_side))
    pair = np.full((height, a.shape[1]+b_side.shape[1], 3), 255, np.uint8)
    pair[:len(a), :a.shape[1]] = a
    pair[:len(b_side), a.shape[1]:] = b_side
    return [b.framed(pair, b.GREY)]


def credited_render(tasks, source):
    """Use the lesson renderer with this designer's own attribution."""
    metadata = json.loads((HERE / "plan.json").read_bytes())["reader"]
    credits = {
        "Copyright": "Original design by EV3 Robots and More. Redrawn by Brick Studio.",
        "License": metadata["license"],
        "Source": metadata["source"],
        "Description": "Guide redesign and drawings by Andrey Chesnokov. LDraw.org CC BY 2.0 and 4.0.",
    }
    for task in tasks:
        # The motor hides the support gaps from outside and the opposite roller
        # hides them from inside. Isolate the four supports on the active side.
        file, _, rows, before = task[:4]
        if any(file.endswith(f"-{n}{suffix}.png") for n in (221, 222, 223)
               for suffix in ("", "-second")):
            # End the removal arrow before the near edge of the loose plug.
            start, end = task[5][0]
            task[5] = [[start, np.add(start, .47*np.subtract(end, start)).tolist()]]
        if file.endswith(("-69-right.png", "-69-wrong.png", "-146-right.png", "-146-wrong.png")):
            # The long arm belongs over the outer pin. Turn about the midpoint
            # of the two pins (Z = -80), not about the LDraw origin at -60.
            task[1] = [1 if "-69-" in file else -1, -.32, .44]
            if file.endswith("-wrong.png"):
                rows[0][2][2] -= 40
        elif file.endswith(("-69-second.png", "-146-second.png")):
            # From the pin side the foot of the upright presents two round holes.
            foot = rows[before]
            x = foot[2][0]
            sign = 1 if x < 0 else -1
            pins = [row for row in rows[:before] if row[0] == "2780"
                    and abs(row[2][0] - (x + sign*60)) < 1
                    and row[2][1] == -10 and row[2][2] in (-60, -100)]
            assert len(pins) == 2
            task[2:4] = [pins + [foot], 2]
            task[7] = [[[x + sign*9, -10, z], [sign, 0, 0]] for z in (-60, -100)]
            task[8] = None
        elif file.endswith(("-218-second.png", "-219-second.png", "-220-second.png")):
            # Look into the brick end without the label covering its catch.
            at = np.array(rows[before + 1][2])
            task[8] = (at + 65*np.vstack((np.eye(3), -np.eye(3)))).tolist()
        elif file.endswith(("-178-second.png", "-183-second.png")):
            supports = [row for row in rows[:before] if row[0] == "32009"
                        and abs(row[2][0] - (-230 if "-178-" in file else 170)) < 1]
            assert len(supports) == 4
            task[2:4] = [supports + rows[before:], len(supports)]
            task[8] = None
        elif file.endswith("-192-second.png"):
            # Isolate the final one-hole press after lifting from below.
            pins = [row for row in rows[:before] if row[0] == "2780"
                    and abs(row[2][2] + 110) < 1 and abs(row[2][1] + 10) < 1]
            assert len(pins) == 3
            task[2:4] = [pins + rows[before:], len(pins)]
            task[5] = task[5][:3]
            task[8] = None
        elif file.endswith("-192.png"):
            task[5] = task[5][3:]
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
    b.compare = comparison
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
        jobs = [b.pulled(library, j, steps[j[0]-1]) for j in jobs]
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
    def page(source, n):
        step = steps[n-1]
        box.page(source, n, step, data, out / f"{n}.webp")
        if step["id"] in {"plug-a", "plug-d", "plug-4"}:
            import finish
            indexed = {k+1: v for k, v in parts.items()}
            port = step["id"][-1].upper()
            detail = finish.device(port, indexed, plan["routes"][port])
            box.save(detail, out / f"{n}-d2.webp", data)
            if port == "4":
                box.save(finish.loaded(plan, indexed), out / f"{n}-d3.webp", data)

    if a.package:
        scratch = ROOT / "build" / HERE.name
        if not selections or "cover" in selections:
            box.page(scratch / "cover.png", "cover", {}, data, out / "cover.webp")
        for n, filename, *_ in jobs:
            page(scratch / filename, n)
        return
    if not a.render:
        return
    prepare.BUILD = ROOT / "build/lib"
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
        batch = [b.pulled(library, item, steps[item[0]-1]) for item in jobs[j:j+8]]
        b.draw(batch, steps, parts, {}, {}, library, out, src, routes)
        for n, filename, *_ in batch:
            if steps[n-1]["id"] in {"lid", "close-lid"}:
                service_picture(src, out / filename, steps[n-1]["id"] == "lid")
            page(out / filename, n)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(exc.stderr, file=sys.stderr)
        raise
