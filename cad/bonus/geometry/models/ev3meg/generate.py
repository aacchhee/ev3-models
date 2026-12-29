"""Render this guide with the central axle hole of the 24-tooth gear."""

import argparse
from functools import cache
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus  # noqa: E402


class GearLibrary(bonus.Library):
    @cache
    def holes(self, part):
        found = super().holes(part)
        # The cross in 3648b uses faces. Its axis and depth match socket_marks.
        if Path(part).stem.lower() == "3648b" and not any(
            np.linalg.norm(a[:2]) < .01 and np.linalg.norm(b[:2]) < .01 for a, b in found
        ):
            return [*found, (np.array([0., 0, -10]), np.array([0., 0, 10]))]
        return found


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--check", action="store_true")
    options = cli.parse_args()
    bonus.Library = GearLibrary
    with TemporaryDirectory() as temp:
        bonus.generate(HERE.name, Path(temp), options.render, options.check)
