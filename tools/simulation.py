"""Check that a robot's simulation was reviewed with this wiring and geometry."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARK = "# Reviewed model inputs: "


def fingerprint(folder):
    record = json.loads((folder / "robot.json").read_text(encoding="utf8"))
    files = {folder / "robot.json", folder / "profile.json"}
    if record.get("model"):
        model = ROOT / record["model"]
        files.add(model)
        files.update(p for p in model.parent.rglob("*") if p.suffix.lower() in {".ldr", ".mpd"})
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def check(folder, update=False):
    path = folder / "simulation.yml"
    text = path.read_text(encoding="utf8")
    header = MARK + fingerprint(folder)
    first, _, rest = text.partition("\n")
    if first == header:
        return True
    if not update:
        print(f"{folder.name}: refresh simulation.yml from the model and profile, then run "
              f"python tools/simulation.py --reviewed {folder.name}")
        return False
    path.write_text(header + "\n" + (rest if first.startswith(MARK) else text), encoding="utf8")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed", metavar="ID", help="Record review of one refreshed robot")
    args = parser.parse_args()
    folders = {p.parent.name: p.parent for p in (ROOT / "robots").glob("*/simulation.yml")}
    if args.reviewed:
        if args.reviewed not in folders:
            parser.error("Choose a robot with a simulation.yml file")
        check(folders[args.reviewed], True)
    elif not folders or not all([check(folder) for folder in folders.values()]):
        raise SystemExit(1)
    else:
        print(f"{len(folders)} robot simulation files match the current model inputs")
