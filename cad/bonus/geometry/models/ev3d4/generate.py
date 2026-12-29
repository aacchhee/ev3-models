"""Render this guide with the 24-tooth gear sockets and the charging pack."""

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


def charging_view():
    """Use the actual pack in the charging picture. Keep the AA lid separate in the next one."""
    import cables

    geometry = bonus.prepare.geometry

    def parts_with_pack(ids, *, prefix):
        geometry(ids | {"95656"}, prefix=prefix)

    class ServiceLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            # Let the first bend follow the detached plug in the exploded motor views.
            # With the plug seated, keep the measured route exactly as specified.
            if name in "ABC" and any(out):
                points = np.array(way["points"], float)
                for end, line, travel in zip(cables.ENDS, (points, points[::-1]), out):
                    if travel:
                        pose = self.seat(rows[self.table[name][end]], name if end == "brick" else None)
                        shift = travel * pose[:3, 2]
                        line[:4] += np.array([1., 1., .9, .4])[:, None] * shift
                way = dict(way, points=points)
            return super().curve(name, way, rows, out)

        def picture(self, n, rows, *args, **kwargs):
            if n == 160:
                # Same origin as 95646, with 95656 in place of its AA lid.
                self.shapes["ev3-pack.dat"] = [
                    "1 16 0 0 0 1 0 0 0 1 0 0 0 1 99141c01.dat",
                    "1 71 0 90 0 1 0 0 0 1 0 0 0 1 95656.dat",
                ]
                assert rows[236][0] == "95646"
                rows[236][0] = "ev3-pack"
            leads = super().picture(n, rows, *args, **kwargs)
            if n == 118:
                # The two cables cross behind their plugs. Label each housing at its own socket.
                for port, _, _, _, tags, _ in leads:
                    if port in ("1", "3"):
                        pose = self.seat(rows[self.table[port]["device"]])
                        for i, (name, _, arrow) in enumerate(tags):
                            if arrow >= 0:
                                at = pose[:3, 3] + cables.OUT * pose[:3, 2]
                                tags[i] = (name, tuple(at.tolist()), arrow)
            return leads

    bonus.prepare.geometry = parts_with_pack
    cables.Leads = ServiceLeads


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
    options = cli.parse_args()
    bonus.Library = GearLibrary
    charging_view()
    colour_routes()
    with TemporaryDirectory() as temp:
        bonus.generate(HERE.name, Path(temp), options.render, options.check)
