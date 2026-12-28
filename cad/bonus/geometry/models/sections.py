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
    small = cutaway(library, parts, detail)
    panel = np.full((small.shape[0]+20, small.shape[1]+20, 3), 255, np.uint8)
    panel[10:-10, 10:-10] = small
    for edge in (panel[:4], panel[-4:], panel[:, :4], panel[:, -4:]):
        edge[:] = FRAME
    info = PngImagePlugin.PngInfo()
    for key, value in fields.items():
        info.add_text(key, value)
    file.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(panel).save(file, pnginfo=info)
