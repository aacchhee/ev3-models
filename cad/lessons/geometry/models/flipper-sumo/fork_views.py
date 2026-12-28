"""Add the two unloaded fork positions to the freshly rendered final drawing."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[4] / "cad")]
import buildsteps as drawings
from lesson import routed
from step_plan import load


def lift(parts, spec):
    """Apply the A motor command about the intersecting bevel axes."""
    centre = np.array(parts[spec["pivot"]][2])
    motor = spec["motorDegrees"]
    angle = -motor * 12 / 20
    pose = parts.copy()
    # A positive motor command rotates about -X. The driven bevel faces -Z.
    for refs, rotation in ((spec["drive"], [-motor, 0, 0]), (spec["lift"], [0, 0, -angle])):
        matrix = Rotation.from_rotvec(rotation, degrees=True).as_matrix()
        for ref in refs:
            name, colour, origin, axes = parts[ref]
            point = centre + matrix @ (origin - centre)
            turn = matrix @ np.reshape(axes, (3, 3))
            pose[ref] = [name, colour, point.tolist(), turn.ravel().tolist()]
    return pose, angle


def panel(file, info, angle):
    """Register both profiles at the hinge with one grid square per stud."""
    # Fixed field around the pivot. The pixel bounds from render() can vary
    # because the tip reaches farther in the raised pose.
    width, height, pitch = 552, 360, 48
    pivot = (144, 144)
    scale = info["scale"] * 20 / pitch
    x, y = info["labels"]["pivot"]
    with Image.open(file) as original:
        picture = original.transform((width, height), Image.Transform.AFFINE,
                                     (scale, 0, x - pivot[0] * scale, 0, scale, y - pivot[1] * scale),
                                     Image.Resampling.BICUBIC, fillcolor="white")
    grid = Image.new("RGB", picture.size, "white")
    draw = ImageDraw.Draw(grid)
    for i in range(pitch, width, pitch):
        draw.line((i, 0, i, height), (213, 224, 232), 2)
    for i in range(pitch, height, pitch):
        draw.line((0, i, width, i), (213, 224, 232), 2)
    image = Image.fromarray(np.where((np.asarray(picture) == 255).all(2, keepdims=True),
                                     np.asarray(grid), np.asarray(picture)))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 44)
    draw.text((width - 12, 12), f"{angle:g}°", font=font, anchor="rt", fill=(26, 49, 69),
              stroke_width=6, stroke_fill="white")
    return drawings.framed(np.asarray(image))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True, help="Folder from buildsteps.py")
    cli.add_argument("--draw", type=Path, required=True, help="Drawing library from the same run")
    args = cli.parse_args()
    plan, lines, frames = load(HERE)
    parts = {k: drawings.piece(row) for k, row in lines.items()}
    spec = plan["fork"]
    n, frame = next((i, f) for i, f in enumerate(frames, 1) if f.step["id"] == spec["step"])
    file = args.output / "steps" / f"{HERE.name}-step-{n:02}.png"
    if max(drawings.read(file)[0].shape) != 1200:
        raise ValueError("Rebuild the ready step with buildsteps.py first")
    raised, angle = lift(parts, spec)
    moving = spec["drive"] + spec["lift"]
    fixed = routed([parts[k] for k in frame.assembled if k not in moving], frame.step["routes"])
    pivot = parts[spec["pivot"]][2]
    focus = (np.array(pivot) + [[-40, -45, 0], [150, 85, 0]]).tolist()
    with TemporaryDirectory() as temporary:
        files = [Path(temporary) / f"{HERE.name}-fork-{i}.png" for i in range(2)]
        tasks = [[str(path), spec["eye"], fixed + [pose[k] for k in moving], len(fixed), False,
                  [], False, [], focus, 900, {"pivot": pivot}]
                 for path, pose in zip(files, (parts, raised), strict=True)]
        results = drawings.render(tasks, args.draw.resolve() / f"{HERE.name}-cad.json")
        drawings.beside(file, [panel(path, info, degrees) for path, info, degrees in
                               zip(files, results, (0, angle), strict=True)])


if __name__ == "__main__":
    main()
