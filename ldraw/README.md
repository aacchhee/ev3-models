# LDraw parts

Keep stable part IDs beside the placements in our assembly files. See the [step plan standard](../STEP-PLANS.md). Leave the upstream library definitions intact.

The offline [parts archive](used-parts.zip) contains the original part definitions, subparts and primitives used across the robot folders, plus the colour configuration and licence files. [Authors and licences](AUTHORS.md) apply to these files. The original library release is **2026-11**, dated 29 November 2026. The full release is kept outside Git.

Run these commands from the repository root. They need only Python 3.10 or newer.

```sh
python ldraw/library.py
python ldraw/check.py
```

The first command prints the verified archive path for drawing scripts. The second verifies its SHA-256 and follows every dependency in [parts.txt](parts.txt). Pass one or more CAD directories to check references in model files as well. Both commands work offline.

## Adding a part

1. Run `python ldraw/library.py --full` to download the [official library](https://library.ldraw.org/library/updates/complete.zip) once. The downloader validates the pinned SHA-256 on every use. It caches the full ZIP in `$XDG_CACHE_HOME/ev3-models/2026-11/` or `~/.cache/ev3-models/2026-11/`.
2. Add the part name, including its `.dat` extension, on a line in `ldraw/parts.txt`. Keep existing names for other robot folders. Parts designed for just one robot belong beside its model.
3. Run `python ldraw/preserve.py`, then `python ldraw/check.py` with the affected CAD directories. Review the archive, checksum, credits and redrawn steps together.

LDraw replaces the file at the download address with each release. If the download has changed, existing parts still work offline. A saved complete copy of release 2026-11 can be placed in the cache under the name `ldraw-library.zip`. To adopt a different release, verify its provenance, review the changed files and drawings, then update the release and checksum in [library.py](library.py) and the CAD preparation pins.
