"""Prepare isolated LDraw work folders from verified repository inputs."""
from argparse import ArgumentParser
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ldraw"))
from library import full_library, used_parts


def prepare(full):
    source = full_library() if full else used_parts()
    for name in ["lib", "lib-1", "lib-2", "lib-3", "lib-4", "parts/arch", "parts/out"]:
        folder = ROOT / "build" / name
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, folder / "ldraw-library.zip")
    with ZipFile(source) as archive:
        archive.extractall(ROOT / "build")
    print("Prepared drawing inputs in", ROOT / "build")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Use the full pinned release for new parts")
    prepare(parser.parse_args().full)
