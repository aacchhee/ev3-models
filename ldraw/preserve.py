"""Rebuild used-parts.zip and its credits from the pinned upstream library."""

from collections import defaultdict
from hashlib import sha256
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from library import HERE, RELEASE, URL, full_library


def collect(archive):
    """Follow LDraw type 1 lines, including those pointing to other primitives."""
    index = {name.lower(): name for name in archive.namelist()}
    files = {
        "ldraw/" + name for name in ("CAlicense.txt", "CAlicense4.txt", "CAreadme.txt", "LDConfig.ldr")
    }
    pending = (HERE / "parts.txt").read_text(encoding="ascii").splitlines()
    while pending:
        name = pending.pop().lower().replace("\\", "/")
        path = index.get("ldraw/parts/" + name) or index.get("ldraw/p/" + name)
        if not path:
            raise ValueError(f"Missing LDraw reference: {name}")
        if path in files:
            continue
        files.add(path)
        for line in archive.read(path).decode("utf-8").splitlines():
            tokens = line.split(maxsplit=14)
            if tokens and tokens[0] == "1":
                pending.append(tokens[14])
    return sorted(files)


def write_credits(credits):
    text = [
        "# LDraw part credits",
        "",
        f"These files are unchanged from the [LDraw.org Parts Library {RELEASE}]({URL}).",
        "See each part header for its licence and full contribution history.",
        "A dagger (†) marks parts under both [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)",
        "and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All other parts use CC BY 4.0.",
        "The archive includes CAreadme.txt and the licence texts.",
    ]
    for author, paths in sorted(credits.items()):
        text.extend(["", "## " + author, "", ", ".join(paths)])
    (HERE / "AUTHORS.md").write_text("\n".join(text) + "\n", encoding="utf-8")


def preserve():
    credits = defaultdict(list)
    destination = HERE / "used-parts.zip"
    with ZipFile(full_library()) as archive:
        files = collect(archive)
        with ZipFile(destination, "w") as output:
            for path in files:
                data = archive.read(path)
                if path.endswith(".dat"):
                    lines = data.decode("utf-8").splitlines()
                    author = next(s[10:].strip() for s in lines if s.startswith("0 Author: "))
                    licence = next(s for s in lines if s.startswith("0 !LICENSE "))
                    if "CC BY 4.0" not in licence:
                        raise ValueError(f"Review attribution for {path} before adding it.")
                    marker = "†" if "CC BY 2.0" in licence else ""
                    credits[author].append(f"`{path[6:]}`{marker}")
                # A fixed zip timestamp keeps rebuilds independent of the checkout time.
                output.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED, compresslevel=9)
    digest = sha256(destination.read_bytes()).hexdigest()
    (HERE / "used-parts.sha256").write_text(f"{digest}  {destination.name}\n", encoding="ascii")
    write_credits(credits)
    print(f"Preserved {len(files)} files from LDraw {RELEASE}.")


if __name__ == "__main__":
    preserve()
