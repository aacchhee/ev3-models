"""Build the numbered guide and check the plan with the shared lesson tools."""
from argparse import ArgumentParser
from functools import cache
import json
import subprocess
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / "cad/lessons/geometry/models"), str(ROOT / "cad")]
import buildsteps as b
import lesson
import prepare
import ribbon
import step_plan
import box


class RadarLibrary(lesson.WalkerLibrary):
    @cache
    def holes(self, part):
        """The hub of the large motor has a 2 LDU recess at the mouth of each pin hole."""
        holes = super().holes(part)
        if part != "95658.dat":
            return holes
        return [(a - (b-a)/8, b + (b-a)/8) if abs(np.linalg.norm(b-a)-16) < .01 else (a, b) for a, b in holes]


def turned(rows, degrees):
    """Turn the head about the shaft of the motor."""
    angle = np.radians(degrees)
    turn = np.array([[np.cos(angle), 0, np.sin(angle)], [0, 1, 0], [-np.sin(angle), 0, np.cos(angle)]])
    shaft = np.array([10., 0, 170])
    return [[name, colour, (turn @ (np.array(at)-shaft) + shaft).tolist(),
             (turn @ np.reshape(matrix, (3, 3))).ravel().tolist()] for name, colour, at, matrix in rows]


def limits_picture(src, file, step, plan, parts):
    """Show the head turned to both ends of the scan, with the cable in its place."""
    head = set(plan["head"])
    still = [parts[k-1] for s in plan["steps"][:plan["finished"]] for k in s["refs"] if k not in head | {127}]
    still = lesson.routed(still, step["routes"], plan["routes"])
    font = box.font(46)
    panels = []
    for name, degrees, label in (("4-left", -60, "+60°"), ("4-right", 60, "−60°")):
        rows = still + turned([parts[k-1] for k in plan["head"]], degrees)
        rows = lesson.routed(rows, [name], plan["routes"])
        half = file.with_name(f"{file.stem}-{name}.png")
        b.render([[str(half), step["eye"], rows, len(still), True, [], False, [], None, 900]], src)
        with Image.open(half) as image:
            panel = Image.new("RGB", (image.width, image.height+70), "white")
            panel.paste(image.convert("RGB"), (0, 70))
        ImageDraw.Draw(panel).text((panel.width//2, 6), label, font=font, fill="#243347", anchor="ma")
        half.unlink()
        panels.append(panel)
    image = Image.new("RGB", (sum(p.width for p in panels)+30, max(p.height for p in panels)), "white")
    x = 0
    for panel in panels:
        image.paste(panel, (x, image.height-panel.height))
        x += panel.width+30
    image.save(file)


def check_cables(plan, parts):
    """Check lengths, bends and gaps with the head ahead and at both ends of its scan."""
    from flat_cable import surface
    library = RadarLibrary(ROOT / "ldraw/used-parts.zip")
    rows = {n+1: row for n, row in parts.items()}
    head = {*plan["head"], 127}

    def solid(items):
        return [library.triangles(name+".dat") @ np.reshape(turn, (3, 3)).T + at for name, _, at, turn in items]
    shell = library.triangles("933c01.dat")
    for name, degrees in (("4", 0), ("4-left", -60), ("4-right", 60)):
        print(name)
        body = [row for k, row in rows.items() if k not in head and row[0] != "933c01"]
        lesson.check_leads(["2", "1", "A", name], plan, rows,
                           solid(body + turned([rows[k] for k in plan["head"]], degrees)), shell)


def service_picture(src, file, opening):
    """Draw the two release tabs from the battery side of the EV3."""
    body = ["99141c01", 15, [0, 0, 0]]
    cover = ["99143", 71, [0, 168, 0]]
    arrows = [[[90, 106, z], [90, 161, z]] for z in (-90, 90)]
    if not opening:
        arrows = [[b, a] for a, b in arrows]
    b.render([[str(file), [1, 1.6, .7], [body, cover], 1, True,
               arrows, True, [], None, 1200]], src)


def in_sight(file, arrow, number):
    """Each picture of cable A shows one plug. Leave out the arrow of the plug that the robot hides."""
    name = Path(file).stem
    motor_end = arrow[-1][2] < 0
    if name.endswith(f"-{number}"):
        return not motor_end
    return motor_end if name.endswith(f"-{number}-second") else True


def credited_render(tasks, source):
    """Use the lesson renderer with this designer's own attribution."""
    plan = json.loads((HERE / "plan.json").read_bytes())
    metadata = plan["reader"]
    number = next(n for n, step in enumerate(plan["steps"], 1) if step["id"] == "lead-a")
    tasks = [[*task[:5], [a for a in task[5] if in_sight(task[0], a, number)], *task[6:]] for task in tasks]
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
    cli.add_argument("--cables", action="store_true", help="Check the cables at both ends of the scan")
    cli.add_argument("--only", help="Comma-separated step IDs or numbers, or cover")
    cli.add_argument("--output", type=Path, default=ROOT / "build" / HERE.name)
    a = cli.parse_args()
    out = a.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    plan, lines, frames = step_plan.load(HERE)
    parts = {n-1: b.piece(row) for n, row in lines.items()}
    steps = plan["steps"]
    library = RadarLibrary(ROOT / "ldraw/used-parts.zip")
    selections = set(a.only.split(",")) if a.only else None
    jobs = [j for j in b.pictures(steps, parts, HERE.name)
            if not selections or str(j[0]) in selections or steps[j[0]-1]["id"] in selections]
    print(len(frames), "steps,", len(parts), "placements", flush=True)
    if a.cables:
        check_cables(plan, parts)
        return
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
    prepare.geometry({row[0] for row in parts.values()} | {"99141c01", "99143"}, prefix=HERE.name+"-")
    src = prepare.BUILD / f"{HERE.name}-cad.json"
    routes = plan.get("routes", {})
    if routes:
        buf = json.loads(src.read_bytes())
        for key, route in routes.items():
            end = plan.get("routeEnds", {}).get(key)
            _, rings, _ = lesson.lead(route, {n+1: p for n, p in parts.items()}, end and lesson.loose(end))
            buf[f"cord-{key}.dat"] = [line.replace("4 16 ", f"4 {route['colour']} ", 1)
                                      for line in ribbon.quads(rings)] + ([end] if end else [])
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
            elif steps[n-1]["id"] == "limits":
                limits_picture(src, out / filename, steps[n-1], plan, parts)
            webp(out / filename, n)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(exc.stderr, file=sys.stderr)
        raise
