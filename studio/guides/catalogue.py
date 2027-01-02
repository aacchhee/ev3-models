"""Build the portable index with python -m studio.guides.catalogue."""

import json
from pathlib import Path
import re

from models import PROFILES, robot_for

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sources():
    entries = {}

    def add(key, group, author, link, kind=None, **extra):
        if key in entries:
            raise ValueError(key)
        if not kind:
            path = link.split("?")[0].lower()
            kind = "pages" if path.endswith(".pdf") else "model" if path.endswith(".lxf") else "site"
        entries[key] = dict(id=key, group=group, author=author, url=link, kind=kind, **extra)

    lego = json.loads((HERE / "lego.json").read_text())
    modules = {k: v for k, v in lego.items() if k not in PROFILES}
    for key in ("driving-base", "color-sorter", "gyro-boy", "puppy", "robot-arm",
                "track3r", "gripp3r", "ev3rstorm", "r3ptar", "spik3r"):
        add(key, "LEGO", "LEGO", lego[key], **({"modules": modules} if key == "driving-base" else {}))
    for group in ("EV3Lessons", "Robotsquare"):
        for row in (ROOT / (group.upper() + ".md")).read_text(encoding="utf-8").splitlines():
            if row.startswith("| ["):
                link, author = row.split("|")[1].split(" · ")
                key = row.split("|")[2].split("`")[1]
                url = link.split("](")[1].split(")")[0]
                extra = {}
                if key == "quadcopter":
                    extra["modules"] = {"controller": re.search(r"\((https://[^)]+/Controller.pdf)\)", row)[1]}
                if key == "domabot":
                    url = "https://damienkee.com/blog/domabot-classroom-robot-design-damien-kee/"
                add(key, group, author.strip(), url, **extra)
    for number, url in re.findall(r"\[(\d+) [^\]]+\]\((https://[^)]+)\)",
                                  (ROOT / "FLLCASTS.md").read_text(encoding="utf-8")):
        add("fll-" + number, "FLLCasts", "FLLCasts", url, "subscription")
    add("ball-staircase", "Brick Studio", "Brick Studio",
        "https://github.com/aacchhee/ev3-models/tree/main/robots/ball-staircase", "ownModel")
    for key in ("formula-ev3", "sk3tchbot", "snatch3r", "lava-r3x"):
        add(key, "Robotsquare", "Laurens Valk", "https://robotsquare.com/books/ev3discovery/", "book")
    add("explor3r", "Robotsquare", "Laurens Valk",
        "https://robotsquare.com/2015/10/06/explor3r-building-instructions/")
    add("balanc3r", "Robotsquare", "Laurens Valk",
        "https://robotsquare.com/2014/06/23/tutorial-building-balanc3r/")
    base = "https://mindcuber.com/mindcub3r/MindCub3r-"
    add("mindcub3r", "MindCuber", "David Gilday", base + "v1p0.pdf",
        modules={"45544": base + "Ed-v1p1.pdf"})
    add("ev3ram-radar", "EV3 Robots and More", "EV3 Robots and More", "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-radar-system/")
    add("ev3ram-never-ending-game", "EV3 Robots and More", "EV3 Robots and More", "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-never-ending-game/")
    add("ev3ram-never-ending-game-core", "EV3 Robots and More", "EV3 Robots and More", "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-never-ending-game/")
    add("ev3ram-coin-pusher", "EV3 Robots and More", "EV3 Robots and More", "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-coin-pusher/")
    add("ev3ram-table-tennis", "EV3 Robots and More", "EV3 Robots and More", "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-tabel-tennis-robot/")
    add("ev3ram-candy-machine", "EV3 Robots and More", "EV3 Robots and More",
        "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-sweet-machine/")
    add("droidbot-model-c", "FLL Tutorials", "Sanjay and Arvind Seshan / FLL Tutorials",
        "https://flltutorials.com/en/robotgame/building/one%20kit%20build/2018/06/18/DroidBot-Model-C.html")
    add("egg-decorator", "YouTube", "Filipp Sudanov",
        "https://www.youtube.com/watch?v=1yc62Ku6-4I", "video")
    add("egg-decorator-core", "YouTube", "Filipp Sudanov",
        "https://www.youtube.com/watch?v=1yc62Ku6-4I", "video")
    add("ev3ram-clock-2", "EV3 Robots and More", "EV3 Robots and More",
        "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-clock-2-0/")
    add("ev3ram-card-dispenser", "EV3 Robots and More", "EV3 Robots and More",
        "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-card-dispenser/")
    add("ev3ram-card-shuffler", "EV3 Robots and More", "EV3 Robots and More",
        "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-card-shuffler/")
    add("ev3ram-rudolph", "EV3 Robots and More", "EV3 Robots and More",
        "https://ev3robotsandmore-en.jimdofree.com/ev3-projects/lego-mindstorms-ev3-rudolpf-the-rendeer/")
    add("chebyshev-walker", "Brick Studio", "Brick Studio",
        "https://en.tcheb.ru/plantigrade-machine/", "ownModel")
    add("cable-car", "Brick Studio", "Brick Studio", "https://github.com/aacchhee/ev3-models", "ownModel")
    add("rope-maker", "Brick Studio", "Brick Studio",
        "https://ropesandpoles.blogspot.com/2016/12/lego-machines-to-make-rope.html", "ownModel")
    add("one-motor-rover", "Brick Studio", "Brick Studio",
        "https://rebrickable.com/mocs/MOC-35999/Will_Heredia/single-motor-line-follower-with-ev3/", "ownModel")
    add("chebyshev-wheelchair", "Brick Studio", "Brick Studio",
        "https://en.tcheb.ru/wheelchair/", "ownModel")
    add("spirograph", "Brick Studio", "Brick Studio",
        "https://www.bartneck.de/2017/07/18/easy-lego-mindstorms-spirograph/", "ownModel")
    add("paper-scanner", "Brick Studio", "Brick Studio", "https://javiercordero.info/software/ev3-image-scanner/", "ownModel")
    add("light-follower", "Brick Studio", "Brick Studio", lego["robot-arm"], "ownModel")
    add("paper-conveyor", "Brick Studio", "Brick Studio", "https://javiercordero.info/software/ev3-image-scanner/", "ownModel")
    add("wave-driver", "Brick Studio", "Brick Studio", "https://liga.robotika.sk/?id-assignment=74&id-team=213&page=solution", "ownModel")
    add("sorting-carousel", "Brick Studio", "Brick Studio", lego["robot-arm"], "ownModel")
    add("farmers-ferry", "Brick Studio", "Brick Studio", lego["driving-base"], "ownModel")
    add("sample-lab", "Brick Studio", "Brick Studio", entries["fll-748"]["url"], "ownModel")
    add("open-rocker", "Brick Studio", "Brick Studio", entries["fll-662"]["url"], "ownModel")
    # Independent designs have their own API and drawings. Link the inspiration
    # without inheriting its profile, wiring or instruction licence.
    for key in sorted(PROFILES):
        record = ROOT / "robots" / key / "robot.json"
        if record.exists():
            inspiration = json.loads(record.read_text(encoding="utf8")).get("inspiration")
            if inspiration:
                add(key, "Brick Studio", "Brick Studio", entries[inspiration]["url"], "ownModel")
    return entries


def all_profiles():
    entries = sources()
    for key, profile in PROFILES.items():
        parent = key if key in entries else key.rsplit("-", 1)[0]
        item = entries[parent]
        item.setdefault("profiles", []).append(dict(id=key, name=profile.name, kit=profile.kit,
                lesson=profile.lesson, ports=profile.wiring, optional=profile.optional))
    for item in entries.values():
        item["profiles"].sort(key=lambda p: p["id"] != item["id"])
    return list(entries.values())


def catalogue():
    """Only supported API families enter the reader. Keep the compatibility API separate."""
    entries = []
    for entry in all_profiles():
        record = ROOT / "robots" / entry["id"] / "robot.json"
        if not record.exists():
            continue
        spec = json.loads(record.read_text(encoding="utf8"))
        if not spec.get("api"):
            continue
        if spec["api"] != [p["id"] for p in entry["profiles"]]:
            raise ValueError(f"Check API profile IDs in {record}")
        if "youtube" in spec:
            link = spec["youtube"]
            if entry["kind"] == "video" or not isinstance(link, str) or not re.fullmatch(
                    r"https://www\.youtube\.com/watch\?v=[a-zA-Z0-9_-]{11}", link):
                raise ValueError(f"Check the YouTube link in {record}")
            entry["youtube"] = link
        if "partPorts" in spec:  # A guide in parts. Each part lists what it plugs in itself.
            used, optional = spec["partPorts"], spec.get("partOptional", {})
            ports = entry["profiles"][0]["ports"]
            if set(used) != {"base", *entry.get("modules", {})} or not set(optional) <= set(used) or any(
                    not set(used[part]) <= set(ports) or not set(optional.get(part, "")) <= set(used[part])
                    for part in used):
                raise ValueError(f"Check the ports of each part in {record}")
            entry.update(partPorts=used, partOptional=optional)
        for profile in entry["profiles"]:
            if "fitted" in spec:  # Every drawn build has these devices. Only programs can do without them.
                if not set(spec["fitted"]) <= set(profile["optional"]):
                    raise ValueError(f"Check the fitted devices in {record}")
                profile["fitted"] = spec["fitted"]
            cls = robot_for(profile["id"])
            if roles := getattr(cls, "roles", None):
                profile["roles"] = {str(port): name for name, port in roles.items()}
                if set(profile["roles"]) != set(profile["ports"]):
                    raise ValueError(f"Check named roles for {profile['id']}")
            if cls.chassis == "differential" or cls.ratio < 0:  # DINOR3X steers with its left and right legs.
                profile["drive"] = ["ABCD"[mask.bit_length()-1] for mask in cls()._ports]
            if cls.ratio < 0:  # Minus on the drive motors goes forward. Brick Studio suggests that in its wheels block.
                profile["front"] = "minus"
            if profile["id"] == "simple-sugo-standard":
                # Show suggested sockets even when the base leaves them disconnected.
                layout = PROFILES[profile["id"]].robot.wiring
                profile["roles"] = {
                    str(layout.edge_sensor): "wireColourLeft",
                    str(layout.second_edge): "wireColourRight",
                    layout.flag_motor: "wireFlagCable",
                }
            if profile["id"] == "ev3ram-clock-2":
                profile["roles"] = {"A": "wireClockTwoA", "B": "wireClockTwoB", "1": "wireClockTwo1"}
            if profile["id"] == "ev3ram-card-dispenser":
                profile["roles"] = {"C": "wireDispenserBase", "D": "wireDispenserFeed",
                                    "1": "wireCardLight", "2": "wireCardSkip"}
            if profile["id"] == "ev3ram-card-shuffler":
                profile["roles"] = {"A": "wireCardShufflerA", "D": "wireCardShufflerD", "4": "wireCardShuffler4"}
            if profile["id"] == "ev3ram-rudolph":
                profile["roles"] = {"A": "wireRudolphA", "D": "wireRudolphD", "B": "wireRudolphB", "1": "wireRudolph1", "4": "wireRudolph4"}
            if profile["id"] == "egg-decorator-core":
                profile["roles"] = {"A": "wireEgg", "B": "wirePen", "C": "wireSweep"}
            if profile["id"] == "compact-bot":
                profile["roles"] = {
                    cls.wiring.tool_motor: "wireMiddle",
                }
            if profile["id"] == "triple-torque":
                profile["roles"] = {
                    cls.wiring.lift_motor: "wireLift",
                    str(cls.wiring.left_edge): "wireColourLeft",
                    str(cls.wiring.right_edge): "wireColourRight",
                }
        entries.append(entry)
    return entries


def snapshot():
    return "[\n" + ",\n".join(json.dumps(row, ensure_ascii=False) for row in catalogue()) + "\n]\n"


if __name__ == "__main__":
    (HERE / "catalogue.json").write_text(snapshot(), encoding="utf-8", newline="\n")
    for row in catalogue():
        path = ROOT / "robots" / row["id"] / "profile.json"
        path.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
