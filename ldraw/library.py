"""Locate the verified offline parts, or fetch the pinned LDraw release once."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
RELEASE = "2026-11"
URL = "https://library.ldraw.org/library/updates/complete.zip"
FULL_HASH = "5aa29ab0e89f8956922eb3ccee8bdc98b99c1b51f2766ca3419315b9ad210241"


def verify(path, expected):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise ValueError(
            f"{path} differs from the pinned LDraw {RELEASE} files. "
            "Review changes before updating the pin."
        )
    return path


def used_parts():
    expected = (HERE / "used-parts.sha256").read_text(encoding="ascii").split()[0]
    return verify(HERE / "used-parts.zip", expected)


def full_library():
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    directory = (cache / "ev3_models" / RELEASE).resolve()
    if directory.is_relative_to(HERE.parent):
        raise ValueError("Set XDG_CACHE_HOME to a directory outside the repository.")
    path = directory / "ldraw-library.zip"
    if path.exists():
        return verify(path, FULL_HASH)

    directory.mkdir(parents=True, exist_ok=True)
    request = Request(URL, headers={"User-Agent": "Brick-Studio/1.0 (ev3_models)"})
    with NamedTemporaryFile(dir=directory, delete=False) as output:
        temporary = Path(output.name)
    try:
        with urlopen(request, timeout=120) as source, temporary.open("wb") as output:
            shutil.copyfileobj(source, output)
        verify(temporary, FULL_HASH)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="use the external full library cache")
    options = parser.parse_args()
    print(full_library() if options.full else used_parts())
