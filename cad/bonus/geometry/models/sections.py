"""Small side sections that show how far an axle or pin goes in. They use the shared cutaway of the lesson models."""
import importlib.util
from pathlib import Path
import sys

import numpy as np
from PIL import Image, PngImagePlugin

LESSONS = Path(__file__).resolve().parents[3] / "lessons/geometry"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The lessons and tools/hole-marks each have a module called sight. cutaway.py needs the one of the lessons.
other = sys.modules.get("sight")
sys.modules["sight"] = load("sight", LESSONS / "sight.py")
cutaway = load("cutaway", LESSONS / "models/cutaway.py").cutaway
if other:
    sys.modules["sight"] = other
else:
    del sys.modules["sight"]
FRAME = 0, 179, 104  # As in the lesson drawings.


def draw(library, parts, detail, file, fields):
    """Save the framed section. parts are the rows of the whole model at their seats."""
    # turn is the number of quarter turns to the left that stand an upright shaft on end.
    small = np.rot90(cutaway(library, parts, detail), detail.get("turn", 0))
    if detail.get("crop"):  # Cut off the empty paper, for a unit that sticks out past one end of the axle only.
        ys, xs = np.nonzero((small < 250).any(2))
        top, left = max(ys.min()-12, 0), max(xs.min()-12, 0)
        small = small[top:ys.max()+13, left:xs.max()+13]
    panel = np.full((small.shape[0]+20, small.shape[1]+20, 3), 255, np.uint8)
    panel[10:-10, 10:-10] = small
    for edge in (panel[:4], panel[-4:], panel[:, :4], panel[:, -4:]):
        edge[:] = FRAME
    info = PngImagePlugin.PngInfo()
    for key, value in fields.items():
        info.add_text(key, value)
    file.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(panel).save(file, pnginfo=info)
