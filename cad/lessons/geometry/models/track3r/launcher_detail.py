"""Close views of the TRACK3R crank, pivots and curved magazine."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageFilter

import buildsteps as b
from cutaway import COLOURS
from lesson import LessonLibrary
from sight import scene, socket_marks, unit


def magazine(library, parts, last):
    """Cut at the symmetry plane of the magazine. Show the balls whole at rest."""
    import open3d as o3d

    # Look from the same side as the loading arrow. Leave the cap off.
    width, height, scale = 376, 458, 5
    y, x = np.mgrid[:2*height, :2*width]
    centre = parts[347-1][2]
    rays = np.zeros((*x.shape, 6), np.float32)
    rays[..., 0] = centre[0] + (x + .5 - width)/scale - 15
    rays[..., 1] = centre[1] + (y + .5 - height)/scale + 3
    rays[..., 5] = 1
    image = np.full((*x.shape, 3), 255, np.uint8)
    light = unit([-.4, -.55, -1])
    for ref in (315, 347, *range(350, last + 1)):
        part, colour, at, turn = parts[ref-1]
        triangles = library.triangles(part + ".dat") @ np.reshape(turn, (3, 3)).T + at
        rays[..., 2] = centre[2] - (24 if ref >= 350 else .02)
        result = scene(triangles).cast_rays(o3d.core.Tensor(rays), nthreads=1)
        mask = np.isfinite(result["t_hit"].numpy())
        normals = result["primitive_normals"].numpy()[mask]
        normals[normals[:, 2] > 0] *= -1
        colour = np.array(COLOURS[colour]) * (.78 + .32 * np.maximum(normals @ light, 0))[:, None]
        if ref < 350:
            colour = .5 * colour + .5 * np.array([238, 242, 248])
        image[mask] = np.clip(colour, 0, 252)
        interior = Image.fromarray(mask.astype(np.uint8)*255).filter(ImageFilter.MinFilter(7))
        image[mask & ~np.asarray(interior, bool)] = [62, 75, 86]
    return np.asarray(Image.fromarray(image).resize((width, height), Image.Resampling.LANCZOS))


def add_views(folder, source, parts, steps, jobs):
    """Show the gear socket before it is hidden and both choices of pivot hole."""
    tasks, panels = [], []
    with TemporaryDirectory() as tmp:
        def draw(eye, rows, rings=(), size=560, focus=None):
            file = Path(tmp) / f"{len(tasks)}.png"
            tasks.append([str(file), eye, rows, 0, False, [], False, rings, focus, size])
            return file

        library = None
        for n, file, *_ in jobs:
            step = steps[n-1]
            name = step["id"]
            if name == "ball-hinge":
                # Near face of 306, on the axis of the upper crank pin 314.
                centre = np.add(parts[314-1][2], [0, 0, 10])
                mark = socket_marks.renderer_mark(centre, np.array([0, 0, -1]), np.array([1, 0, 0]))
                gear = draw([.04, -.06, -1], [parts[306-1]], [mark], 360)
                panels.append((folder / file, [gear]))
            elif name in ("ball-frame-fit", "ball-near-close"):
                # Leave out the rail so the grey pin and the empty hole both show.
                side, fork, pin = (1, 316, 301) if name == "ball-frame-fit" else (-1, 317, 320)
                pair = []
                for dx in (0, 20):
                    rows = [parts[i-1] for i in (306, 328, 329, pin)]
                    for i in (315, fork, fork+10):
                        part, colour, at, turn = parts[i-1]
                        rows.append([part, colour, np.add(at, [dx, 0, 0]).tolist(), turn])
                    pair.append(draw([.06, -.12, side], rows, focus=[parts[pin-1][2]]))
                panels.append((folder / file, pair))
            elif name.startswith("ball-load-"):
                if library is None:
                    library = LessonLibrary(source.parent / "ldraw-library.zip")
                b.beside(folder / file, [b.framed(magazine(library, parts, step["refs"][0]))])
        if tasks:
            b.render(tasks, source)
        for path, views in panels:
            if len(views) == 2:
                # Keep the two choices side by side even below a tall main view.
                main, chunks = b.read(path)
                left, right = b.compare(*views)
                width = max(main.shape[1], left.shape[1] + right.shape[1])
                height = len(main) + 3 + max(len(left), len(right))
                sheet = np.full((height, width, 3), 255, np.uint8)
                sheet[:len(main), :main.shape[1]] = main
                sheet[len(main):len(main)+3] = 200
                sheet[-len(left):, :left.shape[1]] = left
                sheet[-len(right):, -right.shape[1]:] = right
                b.write(path, sheet, chunks)
            else:
                b.beside(path, [b.framed(b.read(views[0])[0])])
