"""Placement coordinates for the five set variants."""

from pathlib import Path
from runpy import run_path

import numpy as np
from connections import Library, placed, reference

HERE = Path(__file__).resolve().parent
lib = Library(run_path(str(HERE.parents[1] / "ldraw" / "library.py"))["used_parts"]())


def shift(x, y, z):
    m = np.eye(4)
    m[:3, 3] = x, y, z
    return m


def basis(code):
    """Three local axes in world coordinates. Uppercase denotes a negative direction."""
    columns = [[(1 if k.islower() else -1) * int(k.lower() == c) for c in "xyz"] for k in code]
    return sum(zip(*columns), ())


black, blue, red, yellow, white, orange, grey, dark = 0, 1, 4, 14, 15, 25, 71, 72


def rotation(degrees, axis, pivot):
    a = np.radians(degrees)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    m = np.eye(4)
    m[i, i] = m[j, j] = np.cos(a)
    m[i, j], m[j, i] = -np.sin(a), np.sin(a)
    m[:3, 3] = np.array(pivot, float) - m[:3, :3] @ np.array(pivot, float)
    return m
