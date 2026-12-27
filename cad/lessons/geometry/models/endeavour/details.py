"""Section views and cable routing diagrams made from Endeavour's final placements."""
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import buildsteps as sheets
from sight import scene, unit


def triangles(library, part):
    design, _, at, basis = part
    return library.triangles(design + ".dat") @ np.reshape(basis, (3, 3)).T + at


def section(library, parts, detail):
    """Slice the receivers along a shaft. Show the whole seated shaft in front."""
    key = detail["shaft"]
    shaft = parts[key-1]
    centre = np.array(shaft[2])
    eye = np.array({"x": (1, 0, 0), "-x": (-1, 0, 0), "-z": (0, 0, -1)}[detail["eye"]])
    right = np.cross([0, -1, 0], eye)
    axis = np.reshape(shaft[3], (3, 3))[:, 0]
    if abs(axis @ right) < .999:
        raise ValueError(f"Section must be parallel to shaft {key}")
    w, h = detail["size"]
    low, high = np.ptp(triangles(library, shaft) @ right), abs(detail["offset"])
    if low+2*high >= w:
        raise ValueError(f"Section cuts off shaft {key}")
    scale = 1024/w
    y, x = np.mgrid[:round(h*scale), :1024]
    origins = (centre + right*(x[..., None]/scale-w/2+detail["offset"])
               + np.array([0, 1, 0])*(y[..., None]/scale-h/2))
    image = Image.new("RGB", (1024, y.shape[0]), "white")
    inks = {0: (46, 58, 69), 1: (24, 108, 207), 4: (210, 39, 36),
            15: (230, 236, 242), 71: (165, 180, 194), 72: (97, 112, 126)}
    for i in [*detail["through"], key]:
        part = parts[i-1]
        mesh = scene(triangles(library, part))
        # Rays for receivers start at the section plane. The inserted shaft
        # starts in front of that plane so its stop and tips stay visible.
        start = origins+(90 if i == key else 0)*eye
        rays = np.concatenate((start, np.broadcast_to(-eye, start.shape)), axis=2)
        hit = mesh.cast_rays(rays.astype(np.float32))
        depth = np.inf if i == key else detail.get("depth", np.inf)
        visible = hit["t_hit"].numpy() < depth
        if not visible.any():
            raise ValueError(f"Part {i} not visible in section of shaft {key}")
        mask = Image.fromarray(visible.astype(np.uint8)*255)
        normals = hit["primitive_normals"].numpy()
        tone = (.78 + .21*np.abs(normals @ eye) - .15*normals[:,:,1])
        fill = np.array(inks[part[1]], float) * tone[..., None]
        if i != key:
            fill = .62*fill + .38*np.array([226, 233, 239])
        layer = Image.fromarray(np.clip(fill, 0, 251).astype(np.uint8))
        image.paste((60, 73, 84), (0, 0, *image.size), mask)
        image.paste(layer, (0, 0), mask.filter(ImageFilter.MinFilter(7)))
    return sheets.framed(np.asarray(image.resize((512, image.height//2), Image.Resampling.LANCZOS)))


def tube(path):
    """A slim round guide to the centre line of a flexible cable, in LDraw units."""
    points = np.array(path, float)
    sides = np.linspace(0, 2*np.pi, 12, endpoint=False)
    segments = np.diff(points, axis=0)
    tangents = segments/np.linalg.norm(segments, axis=1)[:, None]
    knots = np.vstack([tangents[0], tangents[:-1]+tangents[1:], tangents[-1]])
    previous = None
    u = np.eye(3)[np.argmin(np.abs(knots[0]))]
    for position, direction in zip(points, knots, strict=True):
        v = unit(np.cross(direction, u))
        u = unit(np.cross(v, direction))
        ring = position+3*(np.outer(np.cos(sides), u)+np.outer(np.sin(sides), v))
        if previous is not None:
            for j in range(len(ring)):
                vertices = [previous[j-1], previous[j], ring[j], ring[j-1]]
                yield "4 16 " + " ".join(f"{x:.3f}" for x in np.ravel(vertices))
        previous = ring


def cable_source(source, routes):
    """Keep construction lines in the scratch rendering file, outside the library."""
    data = json.loads(source.read_text())
    for key, route in routes.items():
        points = route["points"]
        data[key+".dat"] = list(tube(points))
        if n := route.get("beforeBrick"):
            data[key+"-start.dat"] = list(tube(points[:n]))
    source.write_text(json.dumps(data))


def wires(routes, before_brick=False):
    suffix = "-start" if before_brick else ""
    return [[key+suffix, 0] for key in routes]


def covers(book, parts, source, output):
    rows = [parts[k-1] for k in book["cover"]["refs"]]
    for lead in book["routes"].values():
        rows += [sheets.plug(parts, end) for end in [lead["device"], "1:"+lead["port"]]]
    rows += wires(book["routes"])
    script = """
    process.env.EV3_CAD_SOURCE=process.argv[1];
    const {render}=require(process.argv[2]);
    const [parts,views]=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
    render(parts,views.eye,720,process.argv[3]+'/endeavour.png',4);
    render(parts,views.driveEye,1440,process.argv[3]+'/endeavour-drive.png',2);
    """
    subprocess.run(["node", "-e", script, str(source), str(sheets.HERE.parents[1]/"renderer.cjs"),
                    str(output)], input=json.dumps([rows, book["cover"]]), text=True, check=True)


def routing(jobs, plan, folder, source):
    """Seated frame, lead runs before fitting the EV3, external leads and final view."""
    tasks, panels = [], []
    for n, file, eye, rows, before, new, *_ in jobs:
        step = plan[n-1]
        if step["id"] == "final-check":
            tasks.append([str(folder/file), eye, rows+wires(step["routes"]), 0, False, [], False, [], None, 1200])
        elif view := step.get("detailEye"):
            if routes := step.get("routes"):
                # These rows have the plugs in their seats. Only show the wires
                # up to the free ends before the brick has been lowered onto them.
                before_brick = step["id"] in ("sensor-leads", "drive-leads")
                rows = rows+wires(routes, before_brick)
            detail = folder/file.replace(".png", "-detail.png")
            tasks.append([str(detail), view, rows, before, True, [], False, [], None, 710])
            panels.append((folder/file, detail))
    if tasks:
        sheets.render(tasks, source)
    for main, detail in panels:
        sheets.beside(main, [sheets.framed(sheets.read(detail)[0])])
        detail.unlink()


def sections(jobs, plan, library, parts, folder):
    for n, file, *_ in jobs:
        row = plan[n-1]
        if detail := row.get("section"):
            sheets.beside(folder/file, [section(library, parts, detail)])


def labels(jobs, plan, library, parts, folder):
    """Make the faint moulded socket numbers readable at classroom screen sizes."""
    font = ImageFont.load_default(size=33)
    for n, file, eye, rows, *_ in jobs:
        ports = [s[2:] for s in plan[n-1].get("plugs", []) if s.startswith("1:")]
        if not ports:
            continue
        rgb, chunks = sheets.read(folder/file)
        image = Image.fromarray(rgb)
        draw = ImageDraw.Draw(image)
        # Same orthographic axes and six pixel border as renderer.cjs.
        front = unit(eye)
        right = unit(np.cross([0, -1, 0], front))
        matrix = np.stack((right, np.cross(right, front))).T
        projected = [triangles(library, row).reshape(-1, 3) @ matrix for row in rows]
        low = np.min([p.min(0) for p in projected], axis=0)
        high = np.max([p.max(0) for p in projected], axis=0)
        scale = 1188/max(high-low)
        for port in ports:
            _, _, position, basis = sheets.plug(parts, "1:"+port)
            place = position + np.reshape(basis, (3, 3))[:, 2]*7 + [0, -25, 0]
            x, y = (place @ matrix-low)*scale+6
            draw.ellipse((x-23, y-23, x+23, y+23), fill="#153d63", outline="white", width=2)
            draw.text((x, y), port, fill="white", anchor="mm", font=font)
        sheets.write(folder/file, np.array(image), chunks)
