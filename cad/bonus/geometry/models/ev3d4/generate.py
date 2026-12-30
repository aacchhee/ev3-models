"""Render this guide with the 24-tooth gear sockets and the charging pack."""

import argparse
import json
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
        # The official assembly has a stationary casing and a freely turning
        # output. The pinion and 4L shaft are indexed together by half a tooth.
        # The medium motor's local Z points against their positive axis.
        file = bonus.prepare.BUILD / f"{prefix}cad.json"
        mesh = json.loads(file.read_text(encoding="utf8"))
        rows = mesh["99455.dat"]
        for i, row in enumerate(rows):
            if row.endswith(" 99543.dat"):
                a = np.radians(-15)
                c, s = np.cos(a), np.sin(a)
                rows[i] = f"1 4 0 0 0 {c} {-s} 0 {s} {c} 0 0 0 1 99543.dat"
                break
        else:
            raise ValueError("No motor rotor")
        file.write_text(json.dumps(mesh), encoding="utf8")

    class ServiceLeads(cables.Leads):
        def curve(self, name, way, rows, out=(0, 0)):
            # Release the latch and withdraw just beyond the socket mouth.
            # Carry the nearby bend with the plug to keep a straight exit.
            if any(out):
                out = [18 if x else 0 for x in out]
                points = np.array(way["points"], float)
                for end, line, travel in zip(cables.ENDS, (points, points[::-1]), out):
                    if travel:
                        pose = self.seat(rows[self.table[name][end]], name if end == "brick" else None)
                        shift = travel * pose[:3, 2]
                        line[:4] += np.array([1., 1., .9, .4])[:, None] * shift
                way = dict(way, points=points)
            return super().curve(name, way, rows, out)

        def picture(self, n, rows, off=False, eye=None, seated=False):
            leads = super().picture(n, rows, off, eye, seated)
            if n == 164 and not seated:
                # The EV3 stays mounted during charging.
                self.shapes["ev3-pack.dat"] = [
                    "1 16 0 0 0 1 0 0 0 1 0 0 0 1 99141c01.dat",
                    "1 71 0 90 0 1 0 0 0 1 0 0 0 1 95656.dat",
                ]
                rows[242][0] = "ev3-pack"
            for port, _, _, arrows, tags, _ in leads:
                if not arrows:
                    continue
                end = "brick" if n in (90, 127, 165, 167) else "device"
                pose = self.seat(rows[self.table[port][end]], port if end == "brick" else None)
                axis = pose[:3, 2]
                side = pose[:3, 1] * (-21 if end == "brick" else 21)
                if n in (48, 74):
                    side = np.array([21 if port == "B" else -21, 0., 0.])
                elif n in (90, 167) and eye is not None and abs(eye[0]) < .4:
                    side = 21 * pose[:3, 1]
                base = pose[:3, 3] + side
                arrow = [(base + axis * offset).tolist() for offset in (40, 3)]
                arrows[0] = arrow[::-1] if off else arrow
                for i, (key, _, j) in enumerate(tags):
                    if j >= 0:
                        tags[i] = (key, tuple((pose[:3, 3] + 16 * axis).tolist()), j)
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


def slide_in():
    """Step 120: the block goes in sideways under the short arm of the L beam, then down into the panels."""
    plain = bonus.pull
    up, aside = np.array([0., -.88523, .46515]), np.array([0., -.46515, -.88523])

    def pull(library, rows, moves, names=None):
        moved, arrows = plain(library, rows, moves, names)
        if len(moves) == 1 and len(moves[0][0]) == 1 and rows[k := moves[0][0][0]][0] == "48989" and abs(
                np.dot(moves[0][1], up) - 80) < .1:
            # Its pins clear the holes from 18 LDU. The arm of the beam leaves room up to 21.
            moved[k][2] = (np.array(rows[k][2]) + 19*up + 70*aside).tolist()
            arrows = [[(np.array(end) + 22*up + 52*aside).tolist(), (np.array(end) + 22*up).tolist(), end]
                      for _, end in arrows]
        return moved, arrows

    bonus.pull = pull


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--draft", type=Path)
    cli.add_argument("pictures", nargs="*")
    options = cli.parse_args()
    bonus.Library = GearLibrary
    charging_view()
    colour_routes()
    slide_in()
    with TemporaryDirectory() as temp:
        bonus.generate(HERE.name, Path(temp), options.render, options.check,
                       options.draft.resolve() if options.draft else None, options.pictures)
