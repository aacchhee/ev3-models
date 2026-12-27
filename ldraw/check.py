"""Verify the preserved library and, optionally, references in CAD folders."""

from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile

from library import used_parts
from preserve import collect


def check_model(path, names):
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    embedded = {line[7:].strip().lower() for line in lines if line.upper().startswith("0 FILE ")}
    for number, line in enumerate(lines, 1):
        tokens = line.split(maxsplit=14)
        if not tokens or tokens[0] != "1":
            continue
        name = tokens[14].replace("\\", "/")
        if name.lower() in names or name.lower() in embedded or (path.parent / name).is_file():
            continue
        raise ValueError(f"{path}:{number} references a missing part: {name}")


def check(folders):
    with ZipFile(used_parts()) as archive:
        files = collect(archive)
        if files != sorted(archive.namelist()):
            raise ValueError("The ZIP contents differ from the parts.txt dependency list.")
        names = {path.split("/", 2)[2].lower() for path in files if path.endswith(".dat")}
    count = 0
    for folder in folders:
        if not folder.is_dir():
            raise ValueError(f"Missing model folder: {folder}")
        for path in folder.rglob("*"):
            if path.suffix.lower() in (".ldr", ".dat", ".mpd"):
                check_model(path, names)
                count += 1
    print(f"Verified {len(names)} LDraw definitions and references in {count} model files.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folders", nargs="*", type=Path)
    check(parser.parse_args().folders)
