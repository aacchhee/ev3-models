"""Build the optional pixel filter with Python and a local C++17 compiler."""
from ctypes import CDLL, c_int, c_void_p
from functools import cache
from pathlib import Path
import subprocess

import numpy as np


LIBRARY = Path(__file__).resolve().parents[2] / "build" / "variants" / "_pixels.so"


@cache
def native():
    pixels = CDLL(str(LIBRARY)).pixels
    pixels.argtypes = [c_int] * 4 + [c_void_p] * 9
    pixels.restype = None
    return pixels


def pixels(depth, index, ok, normals, shade, owner, fresh, light, samples):
    """Fuse the edge, contour and averaging passes of draw.raster on Open3D hits."""
    height, width = depth.shape
    radius = max(2, round(1.6 * samples))
    if min(height, width) <= radius or height * width > np.iinfo(np.int32).max:
        raise ValueError("Unsupported raster size")
    if height % samples or width % samples:
        raise ValueError("Expected a whole number of pixels")
    arrays = [np.ascontiguousarray(a, dtype=dtype) for a, dtype in zip(
        [depth, index, ok, normals, shade, owner, fresh, light],
        ["f4", "i8", "?", "f8", "f8", "i8", "?", "?"])]
    image = np.zeros((height // samples, width // samples, 3))
    native()(height, width, samples, radius, *(a.ctypes.data for a in [*arrays, image]))
    return image / samples ** 2


if __name__ == "__main__":
    LIBRARY.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["c++", "-std=c++17", "-O3", "-ffp-contract=off", "-fPIC", "-shared",
                    str(Path(__file__).with_name("pixels.cpp")), "-o", str(LIBRARY)], check=True)
    print(f"Built {LIBRARY}. Use EV3_NATIVE_PIXELS=1 when drawing.")
