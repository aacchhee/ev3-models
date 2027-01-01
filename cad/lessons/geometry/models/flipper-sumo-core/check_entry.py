"""Measure both front ribbons against the box, fork and peers with no hardware."""
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.with_name("flipper-sumo")))
from check_build import ROOT, Library, cables, clearance, load, piece, samples, scene


def main():
    plan, lines, _ = load(HERE)
    parts = {i: piece(row) for i, row in lines.items()}
    lib = Library(ROOT / "ldraw/used-parts.zip")
    meshes = {i: lib.triangles(name + ".dat") @ np.reshape(m, (3, 3)).T + origin
              for i, (name, _, origin, m) in parts.items()}
    surface = cables(plan, parts, meshes)
    pivot = parts[81][2]
    fork = samples(np.concatenate([meshes[i] for i in (82, 83, 84)])) - pivot
    tip = min(meshes[i][:, :, 0].max() for i in (82, 83))
    for key in "34":
        wire = scene(surface[key])
        gap = min(clearance(wire, Rotation.from_euler("z", -i, degrees=True).apply(fork) + pivot)
                  for i in np.arange(0, 15.01, .5)) * .4
        # Earliest tip at 62 mm, deepest commanded stop at 44 mm.
        setback = .4 * (tip - surface[key][:, :, 0].max())
        print(f"Lead {key}, setback {setback:.1f} mm, box {setback-18:.1f} mm, fork {gap:.1f} mm")
        assert setback >= 25 and gap > 10


if __name__ == "__main__":
    main()
