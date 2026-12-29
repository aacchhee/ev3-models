"""Cross-check the two Compact Bot builds, motor directions and clearances."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GUIDES = ROOT / "studio/guides"
sys.path[:0] = [str(HERE.parent), str(ROOT / "cad"), str(ROOT / "tools/routine-check")]
from buildsteps import piece, plug, rows
from count_guide import norm, short
from lesson import LessonLibrary, check_leads, lead, loose
from step_plan import load

# Device, plug at the device, plug at the brick. Count each lead only once.
CABLES = {"A": (53, 27, 26), "B": (4, 8, 9), "C": (45, 30, 29), "2": (36, 32, 31)}
LENGTHS = {"32524": "7", "40490": "9", "32525": "11", "41239": "13",
           "32278": "15", "4519": "3", "6587": "3", "87083": "4", "55013": "8"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def original(source, lines):
    author = rows(HERE / "author.ldr")
    require(len(author) == 108 and all(lines[i] == row for i, row in enumerate(author, 1)),
            "A source pose, part or colour changed")
    if source:
        digest = "6917a0d711539021141568bffd9074a55a1b764d34868474ec6859e4d81f5ea5"
        require(sha256(source.read_bytes()).hexdigest() == digest, "Unexpected original")
        with ZipFile(source) as archive:
            data = ElementTree.fromstring(archive.read("IMAGE100.LXFML"))
        aliases = {"74042": "99550c01", "54725": "99617c01", "60410": "933c01"}
        for part, row in zip(data.iter("Part"), author, strict=True):
            name = part.get("designID")
            require(piece(row)[0] == aliases.get(name, name), f"LXF part {part.get('refID')}")


def inventory(option, plan, parts, steps):
    total = Counter()
    lengths = json.loads((GUIDES / "lengths.json").read_text())
    for step in plan["steps"]:
        number, page = steps[step["id"]]
        if detail := step.get("detail"):
            # The section reads along the inserted part's local +X axis.
            # Ensure its horizontal direction matches the main camera.
            axis = np.reshape(parts[detail["axis"]][3], (3, 3))[:, 0]
            x, _, z = step["eye"]
            right = np.array([-z, 0, x])
            if detail.get("reverse"):
                right = -right
            require(right @ axis > 0, f"Reversed section at step {number}")
            rim = {70, 85}.intersection(detail["show"])
            if rim:
                require(detail.get("hub") in rim, f"Rim hides the wheel seats at step {number}")
        tray = Counter()
        for ref in step["refs"]:
            name, colour, *_ = parts[ref]
            if name == "99617c01":
                require(ref - 1 in step["refs"] and parts[ref - 1][0] == "99550c01",
                        f"Loose motor hub {ref}")
                continue
            if name == "933c01":
                if ref in {p for _, p, _ in CABLES.values()}:
                    tray["11145-0"] += 1
                continue
            key = "95658" if name == "99550c01" else name
            tray[f"{key}-{colour}"] += 1
            require(lengths[key] == LENGTHS.get(key), f"Badge for {key}")
            total[norm(name)] += 1
        printed = {k: int(v) for k, v in (t.split(":") for t in page.get("tray", "").split())}
        require(tray == printed, f"Step {number} tray {printed} vs {tray}")
        for tag in tray:
            require((GUIDES / f"own/parts/{tag}.webp").is_file(), f"Thumbnail {tag}")
        require(page["text"] == ["\n".join(lang) for lang in step["text"]], f"Step {number} text")
        plate = f"compact-bot-step-{number:02}"
        require(page["plate"] == plate and (GUIDES / f"lessons/cad-tracked/{plate}.png").is_file(),
                f"Plate {plate}")
    require(total.total() == (100 if option == "gyro" else 99), f"{option} count")
    core = [("45544", 1)]
    require(short(total, core) == {"95658": 1}, "Core set difference")
    require(not short(total, core + [("31313", 1)]), "Combined set difference")
    require(total["6587"] == 2 and not short(total, [("45544", 2)]), "Two core sets")
    print(option, total.total(), "parts and", len([1 for _, p, _ in CABLES.values() if p in parts]), "leads")


def routes(parts, plan, solids, shell):
    steps = {step["id"]: step for step in plan["steps"]}
    # Loose ends are shown before installation and again during battery
    # service. The same motor leads stay attached at their motor sockets.
    names = {"ready": [], "loose": [], "unplug": []}
    free = steps["route-right-cable"]["routes"]
    require(free == steps["fit-ev3"]["routes"], "Moved leads while lowering the brick")
    unplug = steps["release-ev3"]["off"]
    lift = steps["batteries"]["off"][0]
    require(set(plan["cover"]["refs"]) == set(parts), "Incomplete cover projection")
    require(set(plan["cover"]["routes"]) == set(steps["test"]["routes"]), "Cover cables")
    require(steps["batteries"]["fixedRoutes"] == free, "Stationary motor leads")
    require(steps["release-ev3"]["fixedRoutes"] == (["2"] if 36 in parts else []),
            "Stationary gyro lead")
    if 36 in parts:
        require({31, 32, 36} <= set(lift[0]), "Gyro must stay with the brick")
        fixed = plan["routes"]["2"]
        for key, shift, message in (("lifted-2", lift[1], "Gyro lead must move with the brick"),
                                    ("fit-2", [-80, 0, 0], "Gyro lead must end in its two pulled-out plugs")):
            moved = {**fixed, "points": np.add(fixed["points"], shift).round(6).tolist(), "moves": [shift] * 2}
            require(plan["routes"][key] == moved, message)
        require("fit-2" in steps["gyro-cable"]["routes"], "Missing gyro lead")
    else:
        require(not {"2", "fit-2", "lifted-2"}.intersection(plan["routes"]), "Gyro lead on spacer build")
        require({110, 111, 112} <= set(lift[0]), "Spacer must stay with the brick")
    by_index = {ref-1: p for ref, p in parts.items()}
    for port, (device, start, end) in CABLES.items():
        if device not in parts:
            continue
        for ref, socket in ((start, device), (end, f"28:{port}")):
            _, _, target, matrix = plug(by_index, socket)
            name, _, pos, rotation = parts[ref]
            require(name == "933c01" and np.allclose(rotation, matrix, atol=.001)
                    and np.linalg.norm(np.subtract(pos, target)) < 4.5, f"Plug {ref} at {socket}")
        for stage, group in names.items():
            key = port if stage == "ready" or port == "2" else f"{stage}-{port}"
            route = plan["routes"][key]
            group.append(key)
            require(route["cm"] == 25 and route["plugs"] == [start, end][:1 if stage == "loose" and port != "2" else 2],
                    f"Lead {key}")
            if key == f"loose-{port}":
                require(key in free and key in steps["batteries"]["routes"], f"Missing {key}")
                require(loose(plan["routeEnds"][key])[0] == "933c01", f"Wrong loose end for {port}")
            elif key == f"unplug-{port}":
                require(key in steps["release-ev3"]["routes"], f"Missing {key}")
                shift = next(vector for ids, vector, *_ in unplug if end in ids)
                require(route["moves"] == [[0, 0, 0], shift], f"Lead {key} must follow its plug")
    for group in names.values():
        check_leads(group, plan, parts, list(solids.values()), shell)


def moving_clearance(parts, plan, solids):
    """Keep the ribbons outside conservative swept cylinders and the charging plug path."""
    def cylinder(points, radius, low, high):
        x, y, z = points.T
        radial = np.maximum(0, np.hypot(x, y) - radius)
        axial = np.maximum(0, np.maximum(low - z, z - high))
        return .4 * np.hypot(radial, axial).min()

    envelopes = []
    for hub, group in ((5, [70, 71, 72, 113]), (46, [85, 86, 87, 114]), (54, [76, 77, 78])):
        centre = parts[hub][2]
        vertices = np.concatenate([solids[i] for i in group]).reshape(-1, 3) - centre
        x, y, z = vertices.T
        envelopes.append((centre, np.hypot(x, y).max(), z.min(), z.max()))

    _, _, brick, orientation = parts[28]
    for key, route in plan["routes"].items():
        end = plan.get("routeEnds", {}).get(key)
        _, rings, _ = lead(route, parts, end and loose(end))
        points = rings.reshape(-1, 3)
        for centre, radius, low, high in envelopes:
            require(cylinder(points - centre, radius, low, high) > .5, f"Moving parts near cable {key}")
        if key in plan["cover"]["routes"]:
            # Same local plug axis, length and radius as tools/routine-check/battery.py.
            local = (points - brick) @ np.reshape(orientation, (3, 3))
            require(cylinder(local - [0, 80, 0], 10, -186, -111) > .5, f"Charging plug near {key}")


def drive(parts, solids):
    # In the plane of rotation a point sweeps a circle. Compare its radius and
    # axial position against the tyres and rims throughout one full revolution.
    def section(ref):
        tri = solids[ref]
        mids = (tri + np.roll(tri, 1, axis=1)) / 2
        v = np.vstack((tri.reshape(-1, 3), mids.reshape(-1, 3), tri.mean(1)))
        return np.column_stack((np.linalg.norm(v[:, :2] - [90, -10], axis=1), v[:, 2]))

    for motor, axle, rim, tyre, inner, outer, side in (
            (4, 69, 70, 71, 72, 113, 1), (45, 84, 85, 86, 87, 114, -1)):
        axis = np.reshape(parts[motor][3], (3, 3))[:, 0]
        require(np.allclose(axis, [0, 0, -1], atol=.001), f"Drive sense {motor}")
        require(np.allclose(parts[motor][2], [90, -10, -40 + 80*side], atol=.001),
                f"Drive position {motor}")
        def extent(ref):
            r, z = section(ref).T
            span = (z[r < 10] + 40) * side
            return span.min(), span.max()
        require(np.allclose([extent(inner), extent(rim), extent(outer)],
                            [[110, 130], [130, 170], [170, 180]], atol=.01), f"Wheel seats {rim}")
        require(abs(extent(axle)[1] - 187.5) < .01, f"Axle length {axle}")
        tree = cKDTree(np.vstack((section(rim), section(tyre))))
        for ref in solids.keys() - {motor+1, axle, rim, tyre, inner, outer}:
            distance = tree.query(section(ref), distance_upper_bound=7)[0].min()
            require(distance > 7, f"Wheel {rim} clearance at {ref}")


def floor(solids):
    for ref, triangles in solids.items():
        # Nominal slope between steel ball and tyres, with y positive down.
        gap = (60 + .025*(triangles[..., 0]-90) - triangles[..., 1]).min()
        require(abs(gap) < .1 if ref in {71, 86, 109} else gap > 10, f"Floor at {ref}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--lxf", type=Path, help="also compare the original LXF parts")
    args = parser.parse_args()
    library = LessonLibrary(ROOT / "ldraw/used-parts.zip")
    reader = yaml.safe_load((HERE / "public.yml").read_text())
    require(reader["chapters"][-1]["title"][0] == "Change the batteries", "Battery chapter heading")
    pages = [step for chapter in reader["chapters"] for step in chapter["steps"]]
    book = json.loads((HERE / "plan.json").read_text())
    steps = {step["id"]: (i, page)
             for i, (step, page) in enumerate(zip(book["steps"], pages, strict=True), 1)}
    for option in ("gyro", "spacer"):
        plan, lines, frames = load(HERE, option)
        if option == "gyro":
            original(args.lxf, lines)
        parts = {ref: piece(line) for ref, line in lines.items()}
        inventory(option, plan, parts, steps)
        final = next(f for f in frames if f.step["id"] == "test")
        refit = next(f for f in frames if f.step["id"] == "refit")
        require(refit.assembled == final.assembled and refit.step["routes"] == final.step["routes"],
                "Battery service must restore the complete build and wiring")
        require(set(final.assembled) == set(parts), "Missing finished parts")
        solids = {ref: library.triangles(name + ".dat") @ np.reshape(rotation, (3, 3)).T + pos
                  for ref, (name, _, pos, rotation) in parts.items() if name != "933c01"}
        drive(parts, solids)
        moving_clearance(parts, plan, solids)
        floor(solids)
        routes(parts, plan, solids, library.triangles("933c01.dat"))
        _, _, pos, rotation = parts[28]
        solids[28] = library.triangles("95646c01.dat") @ np.reshape(rotation, (3, 3)).T + pos
        floor(solids)
        routes(parts, plan, solids, library.triangles("933c01.dat"))


if __name__ == "__main__":
    main()
