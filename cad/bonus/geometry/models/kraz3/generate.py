"""Render KRAZ3 with the centre hole of both 24-tooth gears marked."""
import argparse
from functools import cache
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bonus
from connections import join_intervals


class Kraz3Library(bonus.Library):
    """The 24-tooth gear's central cross uses faces instead of a hole primitive."""

    @cache
    def holes(self, part):
        holes = super().holes(part)
        if Path(part).stem.lower() == "3648b":
            return join_intervals([*holes, (np.array([0., 0, -10]), np.array([0., 0, 10]))])
        return holes


def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, *_ in leads:
                row[1] = colours[port]
            return leads

    cables.Leads = RoutedLeads


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    bonus.Library = Kraz3Library
    colour_routes()
    with TemporaryDirectory(prefix="bonus-kraz3-") as temp:
        bonus.generate("kraz3", Path(temp), args.render, args.check)
